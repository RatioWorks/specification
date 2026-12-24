# The solution model

A project's solution design is a **model**, kept as text in the repository: its elements (people, systems, containers, components), its deployment nodes, its business workflows and their steps, and the views drawn from them. Artefacts link to the model's elements and steps, and a kind, `architecture-view`, holds the explanation that goes with each diagram. Eero owns the C4 model and the kind (D45). Robinson owns the workflows (D47).

**Elements aren't artefacts.** A file per element would bury the model, and the model already holds each element's description. An element is a node in the graph, and artefacts point at it by reference. So is a workflow, and each of its steps.

## Bindings and model nodes

**The spec defines model nodes, not a modelling language.** A **binding** reads a model written in some language and turns it into **model nodes**, in the format below. Readers resolve references and run the checks on this page against the nodes, never against the model's own syntax, so an implementation needs no modelling language to conform.

- **LikeC4 is the binding for the C4 model,** and Eero implements it. Eero's documentation says which LikeC4 version it reads, how an element's `metadata { uid }` becomes its `uid`, and how the tags `#proposed`, `#current`, `#retiring`, `#retired` and `#option` become `lifecycle` and `option`.
- **BPMN 2.0 is the binding for business workflows,** and Robinson implements it. LikeC4 dynamic views stay the notation for technical interactions. Both are runtime views, arc42 §6 ([workflows](#workflows)).
- **How a reader gets the nodes is up to it:** from the binding's owner, through an MCP tool or the CLI, from a library that implements the binding, or from a cache. The fixtures supply them as files beside the repository ([conformance.md](conformance.md#the-solution-model-in-a-case)).
- **The binding checks its own syntax.** For LikeC4 that's exactly one lifecycle tag on an element, `#option` only with `#proposed`, and a uid on every element an artefact links to. Repairing a reference to an element that moved, by its uid's earlier FQNs, is the binding's job too (Eero's `element-moved`), not the spec's. For BPMN it's Robinson's: the file is valid BPMN 2.0 and passes bpmnlint's recommended rules; its ids are usable (no `.`, which would read as another level, no leading `_`, which a name in a reference can't have, and ASCII letters, digits, `_` and `-` only, as an FQN requires); no two files' `definitions` share an id; and a file holds one process diagram.

### Where the model is

The model is read from **every directory whose entry has a `model` key**, in the register or the project file, each with its own binding. In the register there are two ([register.md](../register.md#directories)): `solution-model/`, a shared directory that Eero owns, and `workflows/`, which Robinson owns.

```yaml
solution-model:
  owner: eero
  model:
    root: .
    binding: likec4
  data-files: ["**/*.c4", "likec4.config.json", "uid-history.yml"]
  kinds:
    architecture-view: architecture-views
workflows:
  owner: robinson
  model:
    root: .
    binding: bpmn
  data-files: ["**/*.bpmn"]
```

| Key | Meaning |
| -- | -- |
| `model.root` | The model's root folder, relative to the directory. `.` is the directory itself |
| `model.binding` | The binding that reads the model into nodes, such as `likec4` or `bpmn` |

- **The model's sources are data files** ([repository.md](repository.md#data-files)), and only their directory's owner, or a writer that keeps its published rules, writes them: Eero's for the C4 model ([writing the C4 model](#writing-the-c4-model)) and Robinson's for workflows ([writing a workflow](#writing-a-workflow)). In `solution-model/` they sit beside `architecture-views/`, in any folders. LikeC4 keeps its manual layouts in `.likec4/`, a dot-directory, which readers ignore.
- **`uid-history.yml` is a data file too,** in the C4 model's root folder: Eero's record of the references each uid in the model has had, oldest first. The binding repairs a link to an element that moved with it. Only Eero writes it, and it can't be regenerated, so it's committed with the model.
- **The project has one model,** read from several directories. Each binding gives its own model-node document, and a reader combines them ([combining the bindings](#combining-the-bindings)).
- **A binding names one directory.** Two directories whose entries have the same `model.binding` are an error in the project file (`invalid-project-file`).
- **A binding no directory declares** gives no nodes, so every reference to its nodes is broken. A project with no model at all has none, and every model reference in it is broken.
- **A binding a reader can't read** is different, because the reader doesn't implement it. The reader says so, and resolves and checks only the references to the nodes it can read. References to that binding's nodes are left unchecked, not reported broken, and the checks on this page that need its nodes don't run. A reader that can read none of the project's bindings checks no model reference and runs none of the checks.

## The model-node format

A JSON document, with its schema in `schemas/model.schema.json`. Each binding gives one:

```json
{
  "spec-version": "2.2",
  "binding": "likec4",
  "nodes": [
    {
      "uid": "0f6b1c2d-3e4a-4b5c-8d6e-7f8a9b0c1d2e",
      "fqn": "close",
      "node": "element",
      "c4-kind": "system",
      "title": "Close platform",
      "lifecycle": "current",
      "option": false
    },
    {
      "uid": "2a3b4c5d-6e7f-4a8b-9c0d-1e2f3a4b5c6d",
      "fqn": "close.reconciler",
      "node": "element",
      "parent": "close",
      "c4-kind": "container",
      "title": "Reconciliation engine",
      "tags": ["finance"],
      "lifecycle": "proposed",
      "option": false
    }
  ],
  "views": [
    { "id": "context", "title": "Finance close in context", "view-kind": "element" }
  ]
}
```

| Key | Meaning |
| -- | -- |
| `spec-version` | The version of the specification the document follows |
| `binding` | The binding that produced it |
| `nodes` | Every node the binding read, sorted by `node`, then `fqn` |
| `views` | Every view, sorted by `id` |

**A node:**

| Key | Meaning |
| -- | -- |
| `uid` | The node's own identity, a lower-case UUID in canonical form, written once and never changed. Absent when the model gives it none, and always for a workflow node |
| `fqn` | Its fully qualified name, the dotted path of its identifiers in the model (`close.reconciler`) |
| `node` | `element`, an element of the model; `deployment`, a deployment node; or `workflow`, a workflow or one of its steps. A deployment instance of an element isn't a node |
| `parent` | The `fqn` of the node it sits in, of the same `node`. Absent at the top level |
| `c4-kind` | For an element or a deployment node: the model's own kind for it, such as `actor`, `system`, `container`, `component` or `environment`, as the model names it. Required for them, and absent for a workflow node |
| `workflow-kind` | For a workflow node: the binding's name for what it is, such as `process`, `task`, `user-task`, `sub-process`, `event` or `gateway`. Required for it, and absent for the others |
| `elements` | For a workflow step: the C4 elements of the lanes and pools it sits in, outermost first, as model references (`element/<fqn>`). Absent when there are none |
| `title` | Its title, for people |
| `tags` | The model's other tags on it, sorted. Absent when it has none |
| `lifecycle` | `proposed`, `current`, `retiring` or `retired`. Absent when the model gives none, and always for a workflow node |
| `option` | `true` if it belongs to an option not yet chosen, such as one an ADR weighs. Always present, and always `false` for a workflow node |

- **An FQN is unique within its `node`,** so `element/close` and `deployment/close` can both exist.
- **An FQN is letters, digits, `_` and `-`, in names joined by `.`,** each name starting with a letter or digit, so it fits the ID part of a reference ([identity.md](identity.md#references)).
- **A uid is unique** across the nodes, and never the same as an artefact's. The binding gives each one once.

**A view:**

| Key | Meaning |
| -- | -- |
| `id` | The view's id in the model, unique among all the model's views, whichever binding gives them |
| `title` | Its title, for people |
| `view-kind` | `element`, a static view of elements; `dynamic`, a sequence of steps; `deployment`, a view of deployment nodes; or `workflow`, the diagram of a business workflow |

Views aren't nodes of the graph. The checks below need them, and an architecture view names one in `diagrams`.

### Combining the bindings

A reader reads the document of each binding it can read, and combines them into one model:

- **Nodes are combined as they are.** No two bindings give nodes of the same `node`, so an FQN stays unique within its `node`. The combined nodes are sorted by `node`, then `fqn`, as in one document.
- **Views are combined too,** and their ids must stay unique. Two views with the same `id` from different bindings, such as a workflow and a LikeC4 view, are `duplicate-view-id`. Only a reader that combines the bindings can see it. Until it's fixed, a `view` entry naming that id presents each of them.
- **A workflow step's `elements`** are resolved against the C4 model's nodes. One that resolves to no element is `workflow-element-not-in-model`, a warning. A reader that can't read the C4 model's binding doesn't check them.

## Writing the C4 model

**Eero writes the C4 model's sources,** and a writer that keeps Eero's published rules may write them too ([repository.md](repository.md#data-files)). The rules are Eero's, as the LikeC4 binding is. They're set out here so that every writer keeps the same ones, and the writer fixtures test a writer against them ([conformance.md](conformance.md#writer-fixtures)). This is how the Workbench edits the C4 model directly.

A change is checked as the model's directory before it and after it, and the files that differ are what it wrote. A **node** here is an element or a deployment node.

- **Every uid is kept.** A node that has a uid keeps it, unchanged, and no other node is given it. A node that's removed takes its uid with it: that's a removal, not a lost uid.
- **A node with a uid keeps its reference.** Changing a node's id, or moving it to another parent, changes its FQN and the FQNs of everything inside it. Links to the old name can be repaired only once `uid-history.yml` records it, and only Eero writes that file, so only Eero renames a node with a uid. A node without a uid that's renamed reads as removed, and links to its old name break.
- **A node gets a uid when an artefact first links to it,** through the uid edit below, and never by hand. A check of the model's files can't see the links, so this rule has no code: the writer keeps it.
- **Every node the change adds or changes has exactly one lifecycle tag,** and `#option` only with `#proposed`. A warning the model already had, on a node the change doesn't touch, doesn't stop the change.
- **A writer writes only the model's `.c4` files:** those under the model's root, outside `.likec4/`. Never `likec4.config.json`, `uid-history.yml`, LikeC4's manual layouts or any other file in the directory.
- **The model reads after the change,** with no error from the binding that it didn't have before.
- **What a change removes is reported:** the nodes and views that are gone, for the writer to match against the artefacts that link to them and the architecture views that present them before it asks the person. A node whose uid is at another reference has moved, and isn't reported as removed.
- **An edit changes only the text it's about,** at the places LikeC4's parse tree gives, so the comments, formatting and everything else in the files are kept, and the diff is the change.

**The uid edit (`ensure-uid`)** gives each node it names a uid, `metadata { uid '<uuid>' }`. It goes into the node's `metadata` block if it has one, otherwise as a new block after the node's tags, otherwise as a new body for a node with none, each one level deeper than the node. The uids are given in the order the nodes are named. A node that has a uid keeps it, and nothing changes. A reference to a node the model doesn't have is `not-found`. Every writer that links artefacts to the model needs this edit, so the fixtures check its output byte for byte.

**The codes are Eero's,** as the binding's are, so they aren't in `issues.yml`. A change with an error isn't saved.

| Code | Level | Meaning |
| -- | -- | -- |
| `uid-lost` | error | A node that had a uid is still there, without it |
| `uid-changed` | error | A node has another uid than it had |
| `uid-copied` | error | Two nodes have a uid that only one had |
| `fqn-changed` | error | A node with a uid is at another reference. For Eero, only when `uid-history.yml` doesn't record the old one |
| `lifecycle-tag` | error | A node the change adds or changes has no lifecycle tag, or more than one. The binding reports it as a warning when it reads the model |
| `option-not-proposed` | error | A node the change adds or changes has `#option` and isn't `#proposed`. A warning when the binding reads the model |
| `invalid-uid` | error | The change brings a uid that isn't a lower-case canonical UUID |
| `invalid-fqn` | error | The change brings an id that a model reference can't hold |
| `not-a-model-file` | error | A writer changed a file that isn't one of the model's `.c4` files |
| `model-invalid` | error | LikeC4 can't read the model after the change |
| `not-found` | error | The uid edit names a node the model doesn't have |
| `elements-removed` | warning | The nodes the change removes, by reference |
| `views-removed` | warning | The views the change removes, by id |

## Workflows

A **business workflow** is a BPMN 2.0 file in `workflows/`, Robinson's directory. The BPMN files are its data files, and the directory has no kinds, as `principles-concepts/` has none yet. A workflow is a runtime view (arc42 §6), explained by an ordinary `RTV` [architecture view](#architecture-views) in `solution-model/architecture-views/`.

```
workflows/
  opportunity.bpmn
solution-model/
  architecture-views/
    RTV-0003-opportunity.md
```

**Robinson's BPMN binding** reads each file into nodes:

- **The workflow itself is a node,** with the id of the file's `definitions` element as its `fqn`, and `workflow-kind` `process`. Renaming or moving the file changes nothing.
- **A step is a node** with `fqn` `<workflow id>.<step id>`. BPMN ids are unique within a file, so sub-processes add no levels, and moving a step into a sub-process or another lane keeps its reference. Its `parent` is the workflow.
- **Named activities, events and gateways are steps.** A business rule often belongs to a decision, such as "Linked to an Opportunity?". One with no name isn't a node, because a node needs a `title`.
- **Pools, lanes and message flows aren't nodes.** They stand for things the C4 model already holds.
- **No `uid`.** The BPMN id does that job, and the graph keys a workflow node by `workflow:<fqn>` ([graph.md](graph.md#model-nodes)). A writer must therefore keep every existing id when it changes or regenerates a workflow.
- **No `lifecycle`, and `option` is always `false`,** for now ([deferred](#deferred)).
- **A file holds one workflow and one diagram,** so a workflow is also a view: its `view-kind` is `workflow`, and its `id` is the workflow's.

```json
{
  "spec-version": "2.2",
  "binding": "bpmn",
  "nodes": [
    {
      "fqn": "opportunity",
      "node": "workflow",
      "workflow-kind": "process",
      "title": "Opportunity",
      "option": false
    },
    {
      "fqn": "opportunity.Activity_Approve",
      "node": "workflow",
      "parent": "opportunity",
      "workflow-kind": "user-task",
      "elements": ["element/dynamics", "element/delegate"],
      "title": "Approve request",
      "option": false
    }
  ],
  "views": [
    { "id": "opportunity", "title": "Opportunity", "view-kind": "workflow" }
  ]
}
```

### Lanes point at the C4 model

A lane or pool names the C4 element it stands for in one attribute in Ratio's namespace, `ratio:element`, which Robinson's format names:

```xml
<bpmn:lane id="Lane_Pro" name="Procore" ratio:element="element/procore">
```

- **BPMN allows it.** A file may carry attributes from another namespace, and tools that don't know them ignore them.
- **The outer lane is the system, an inner lane the performer.** "Approve request" carries `element/dynamics` and `element/delegate`. A lane with no attribute adds nothing.
- **It's a property of the step, not an edge,** like `parent`: the step's `elements`. Which workflows involve a system is a query over the steps' `elements`.
- **A BPMN file never names an artefact.** Artefacts hold the links to steps.

### Writing a workflow

**Robinson writes the workflows,** and a writer that keeps Robinson's published rules may write them too ([repository.md](repository.md#data-files)). The rules are Robinson's, as the BPMN binding is. They're set out here so that every writer keeps the same ones, and the writer fixtures test a writer against them ([conformance.md](conformance.md#writer-fixtures)). This is how the Workbench edits workflows.

A change is checked as the file before it and after it. A new workflow has no file before.

- **Every existing id is kept.** A step that's gone while a step of the same name, under a new id, is where it was (its shape overlapping the old one's, or sharing one of its flows) has lost its id, and links to it would break. The workflow's own id, the `definitions` element's, names it and its steps in every reference, so it never changes.
- **A new id is usable:** one a reference can hold, of ASCII letters, digits, `_` and `-`, starting with a letter or digit.
- **Each lane's `ratio:element` is kept,** unless the person chose another for that lane or pool, or none. The writer says which lanes and pools the person chose. One that keeps its id and loses or changes its element otherwise is refused.
- **The file passes the binding's checks after the change,** and bpmnlint's recommended rules (its `bpmnlint:recommended` configuration), each finding at its rule's level.
- **A problem the file already had doesn't stop a change.** Only the binding's issues and the lint findings that the file before didn't have count, so a file another tool wrote can still be edited. With no file before, everything in the file counts.
- **What a change removes is reported:** the steps that are gone, by reference, for the writer to match against the artefacts that link to them before it asks the person.

**The codes are Robinson's,** as the binding's are, so they aren't in `issues.yml`. A change with an error isn't saved.

| Code | Level | Meaning |
| -- | -- | -- |
| `id-lost` | error | A step is under a new id where it was, or the workflow's own id changed |
| `unusable-id` | error | The change brings an id that a reference can't hold |
| `lane-element-dropped` | error | A lane or pool kept its id but lost or changed its `ratio:element`, and the person didn't choose it |
| `lint` | error or warning | A finding of bpmnlint's recommended rules that the file before didn't have, at its rule's level, with the rule's name |
| `workflow-invalid` | error | The file isn't BPMN 2.0 XML, or its `definitions` element has no id |
| `one-diagram` | error | The file has no process diagram, or more than one |
| `steps-removed` | warning | The steps the change removes, by reference |

**Robinson reads Eero's files and never writes them:** the C4 elements its lanes point at, and `uid-history.yml` to repair a lane whose element moved.

## Model references

A link field points at a model node with a **model reference**, `element/<fqn>`, `deployment/<fqn>` or `workflow/<fqn>` ([identity.md](identity.md#model-references)). `element`, `deployment` and `workflow` are reserved, so no kind may take any of them.

- **It resolves** to the node with that `node` and `fqn`. One that resolves to no node is `broken-reference` (warning), as for an artefact.
- **A workflow reference** names the workflow as `workflow/<definitions id>`, and a step as `workflow/<workflow id>.<step id>`: `workflow/opportunity.Activity_Approve`.
- **It stays within its project.** One qualified with a project ID is `malformed-reference`.
- **A field allows the model** by naming `element`, `deployment` or `workflow` in its `targets` ([definitions.md](definitions.md#link-fields)). `any` means any kind, and allows none of them.
- **In the graph,** each model node a reference resolves to is a node, keyed by its `uid`, or by `element:<fqn>`, `deployment:<fqn>` or `workflow:<fqn>` when it has none ([graph.md](graph.md#model-nodes)).

## Links to the model

Six kinds have an `elements` link field, each with its own relationship:

| Kind | Relationship | Inverse | Targets |
| -- | -- | -- | -- |
| `requirement` | `allocated-to` | `allocated` | `element`, `deployment`, `workflow` |
| `risk` | `materialises-in` | `exposed-to` | `element`, `deployment`, `workflow` |
| `control` | `implemented-by` | `implements` | `element`, `deployment`, `workflow` |
| `adr` | `affects` | `affected-by` | `element`, `deployment`, `workflow` |
| `acd` | `concerns` | `concerned-by` | `element`, `deployment`, `workflow` |
| `stakeholder` | `represented-by` | `represents` | `element` |

```yaml
elements:
- element/close.reconciler
- deployment/prod.vm
- workflow/opportunity.Activity_Approve
elements-pending:
- Evidence archive
```

- **The relationships read correctly for a step:** a requirement is `allocated-to` it, a risk `materialises-in` it, a control is `implemented-by` it, an ADR `affects` it, and an ACD `concerns` it. One field keeps the five kinds simple, though a step isn't strictly an element. `stakeholder` doesn't link to steps: a stakeholder is represented by an actor.
- **Placeholders are allowed** (`elements-pending`), for a part the model doesn't have yet. Its placeholder node in the graph has no kind ([graph.md](graph.md#other-nodes)). When a model node's `title` matches a placeholder's text, the owner's check script reports it (`resolvable-placeholder`), as for an artefact.
- **The field isn't expected,** for now: an artefact without it raises nothing. Rules for which artefacts should be linked to the model are deferred.
- **Adding it, and adding `workflow` to its targets, migrated nothing.** Each only loosens, so each kind's next version only loosens ([versions.md](versions.md#a-version-that-only-loosens)): version 2 of each kind added the field, and version 3 of `requirement`, `risk`, `adr` and `acd`, and version 4 of `control`, add `workflow`.
- **A link to a retired node** is a warning (`link-to-retired-element`): the field points at a node whose `lifecycle` is `retired`. The link is still read, and still an edge. It can't fire for a step, which has no `lifecycle`.
- **Rolling links up to parent elements is for views,** not the graph: a link to `close.reconciler` is an edge to that node alone, and a link to a step an edge to the step alone.

## Architecture views

`architecture-view` explains one diagram. It lives in `solution-model/architecture-views/`, with no type folders, because `solution-model/` is a shared directory ([repository.md](repository.md#the-rules)). Its definition is `kinds/architecture-view/<n>.yml`.

| Code | Type | Expected view kind |
| -- | -- | -- |
| `CTX` | `context` | any |
| `BBV` | `building-block` | any |
| `RTV` | `runtime` | `dynamic` or `workflow` |
| `DPV` | `deployment` | `deployment` |

```yaml
type: building-block
status: accepted
diagrams:
- view: close-platform
scope: element/close
level: 1
related:
- adr/ADR-0001
```

- **`diagrams`** is a list of at most one entry, for now. An entry holds exactly one of `view`, the `id` of a view in the project's model, or `file`, one of the artefact's own attachments ([definitions.md](definitions.md#attachment-fields)). An entry with both, or neither, is `invalid-field`. Allowing more diagrams later raises `maxItems`, which only loosens.
- **`scope`** is a model reference to the part of the model the diagram shows (`scoped-to`, inverse `scope-of`).
- **`level`** is how deep the scope sits in the model, the top level being 1. It's `owner-only`: Eero sets it from the scope.
- **`source`** says where the view came from, as for other kinds. A view written for a request cites the request's `raised-for` records there ([requests.md](requests.md)), so a writer can create it and complete the request in one step. It's optional, and new in version 2 of the definition.
- **The body has two sections,** `Overview` and `Motivation`. The headings arc42 suggests for each type (Business context, Interfaces, Scenario, Notable aspects and so on) are guidance in the owner's skills, written as text or as headings inside the two sections.
- **The model view holds the diagram, the artefact the explanation,** and each element's responsibility stays in its own description. Navigation between views stays in the model.

### Views of workflows

**Eero owns every architecture view,** whichever diagram it presents. Robinson writes the views that present workflows, as a writer that isn't the kind's owner, which provenance records (`writer`, [provenance.md](provenance.md)). It leaves `level`, which is `owner-only`, to Eero.

**A workflow view's `scope` is derived, not chosen:** the nearest element that contains every element the workflow's lanes and pools point at. When there's none, as for a workflow that crosses two systems, the view has no scope: choosing where the workflow starts would put a false claim in the graph.

- **`scope` isn't expected,** from version 3 of the definition. A definition can't expect a field of some views and not others, so Eero's check script asks for a scope on views of the C4 model instead. It only loosens, so no view is migrated.
- **Robinson keeps the scope right.** It sets it when it writes the view, and its check script reports a scope that no longer matches the lanes, fixing it with `--fix`. A writer that changes a workflow's lanes updates its view's scope too. `level` follows when Eero next runs.

### Checks

| Code | Level | When | Reported |
| -- | -- | -- | -- |
| `view-not-in-model` | warning | A `view` entry names a view the model doesn't have | On the artefact |
| `view-kind-mismatch` | info | An `RTV` presents a view whose `view-kind` is neither `dynamic` nor `workflow`, or a `DPV` one that isn't `deployment` | On the artefact |
| `view-presented-twice` | warning | Two or more architecture views present the same model view, so two explanations of one picture may contradict each other | In the graph's issues, with the `paths` of the artefacts and the `view` |
| `view-without-artefact` | info | A model view no architecture view presents: a working view, which is allowed | In the graph's issues, with the `view` |
| `duplicate-view-id` | error | Two views in the combined model have the same `id`, such as a workflow and a LikeC4 view ([combining the bindings](#combining-the-bindings)) | In the graph's issues, with the `view` |
| `workflow-element-not-in-model` | warning | A lane or pool points at an element the C4 model doesn't have, so a step's `elements` names it | In the graph's issues, with the workflow's `fqn` and the `reference` |
| `link-to-retired-element` | warning | A link field points at a node whose `lifecycle` is `retired` | On the artefact |

- **The kind of view is a convention,** so a mismatch is only info: an exported sequence diagram, or a static view of a runtime, is a legitimate choice. A `file` entry is never checked against the type.
- **A superseded architecture view doesn't count** for `view-presented-twice` or `view-without-artefact`: one whose status is in the `retired` category presents nothing, so its replacement can present the same view. Its own entries are still checked.
- **`workflow-element-not-in-model` is reported once per workflow and reference,** however many of its steps carry the reference.

## Deferred

- **Mermaid.** A Mermaid diagram isn't tied to the model, so links and findings can't be shown on it, and it can drift from the model. A Mermaid block in the body is ordinary prose, which the spec ignores. Adding a `mermaid` entry to `diagrams` later only loosens.
- **Coverage rules,** such as which types of requirement should be allocated to an element. Many requirements are unallocated only because the model has gaps.
- **IcePanel,** as a second binding or a source of the model.
- **Lifecycle for workflows,** such as current and target versions of one workflow, or one an ADR weighs as an option.
- **Navigation between workflows,** through BPMN's call activities.
- **Executable workflows,** such as CNCF Serverless Workflow. Where a system runs one, its definition is the source of truth and could be a further binding with the same `workflow/` references.
- **Data models,** such as LinkML: a cross-cutting concept (arc42 §8), whose classes and slots artefacts might link to through another binding. It should reuse this page's rules for combining bindings.
