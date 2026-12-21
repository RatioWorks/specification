# The solution model

A project's solution design is a **model**, kept as text in the repository: its elements (people, systems, containers, components), its deployment nodes, and the views drawn from them. Artefacts link to the model's elements, and a kind, `architecture-view`, holds the explanation that goes with each diagram. Eero owns the model and the kind (D45).

**Elements aren't artefacts.** A file per element would bury the model, and the model already holds each element's description. An element is a node in the graph, and artefacts point at it by reference.

## Bindings and model nodes

**The spec defines model nodes, not a modelling language.** A **binding** reads a model written in some language and turns it into **model nodes**, in the format below. Readers resolve references and run the checks on this page against the nodes, never against the model's own syntax, so an implementation needs no modelling language to conform.

- **LikeC4 is the first binding,** and Eero implements it. Eero's documentation says which LikeC4 version it reads, how an element's `metadata { uid }` becomes its `uid`, and how the tags `#proposed`, `#current`, `#retiring`, `#retired` and `#option` become `lifecycle` and `option`.
- **How a reader gets the nodes is up to it:** from Eero, through an MCP tool or the CLI, from a library that implements the binding, or from a cache. The fixtures supply them as a file beside the repository ([conformance.md](conformance.md#the-solution-model-in-a-case)).
- **The binding checks its own syntax.** For LikeC4 that's exactly one lifecycle tag on an element, `#option` only with `#proposed`, and a uid on every element an artefact links to. Repairing a reference to an element that moved, by its uid's earlier FQNs, is the binding's job too (Eero's `element-moved`), not the spec's.

### Where the model is

The model lives in `solution-model/`, a shared directory that Eero owns ([register.md](../register.md#directories)). Its entry in the register, or in the project file, has a `model` key:

```yaml
solution-model:
  owner: eero
  model:
    root: .
    binding: likec4
  data-files: ["**/*.c4", "likec4.config.json", "uid-history.yml"]
  kinds:
    architecture-view: architecture-views
```

| Key | Meaning |
| -- | -- |
| `model.root` | The model's root folder, relative to the directory. `.` is the directory itself |
| `model.binding` | The binding that reads the model into nodes, such as `likec4` |

- **The model's sources are data files** ([repository.md](repository.md#data-files)): they sit beside `architecture-views/`, in any folders, and only Eero writes them. LikeC4 keeps its manual layouts in `.likec4/`, a dot-directory, which readers ignore.
- **`uid-history.yml` is a data file too,** in the model's root folder: Eero's record of the references each uid in the model has had, oldest first. The binding repairs a link to an element that moved with it. Only Eero writes it, and it can't be regenerated, so it's committed with the model.
- **A project has one model,** in the one directory whose entry has `model`.
- **A project with no model** has no model nodes, so every model reference in it is broken. A project whose model a reader can't read, because it doesn't implement the binding, is different: the reader says so, and checks no model reference and runs none of the checks on this page, rather than reporting each one broken.

## The model-node format

A JSON document, with its schema in `schemas/model.schema.json`:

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
| `nodes` | Every element and deployment node, sorted by `node`, then `fqn` |
| `views` | Every view, sorted by `id` |

**A node:**

| Key | Meaning |
| -- | -- |
| `uid` | The node's own identity, a lower-case UUID in canonical form, written once and never changed. Absent when the model gives it none |
| `fqn` | Its fully qualified name, the dotted path of its identifiers in the model (`close.reconciler`) |
| `node` | `element` or `deployment`: an element of the model, or a deployment node. A deployment instance of an element isn't a node |
| `parent` | The `fqn` of the node it sits in, of the same `node`. Absent at the top level |
| `c4-kind` | The model's own kind for it, such as `actor`, `system`, `container`, `component` or `environment`, as the model names it |
| `title` | Its title, for people |
| `tags` | The model's other tags on it, sorted. Absent when it has none |
| `lifecycle` | `proposed`, `current`, `retiring` or `retired`. Absent when the model gives none |
| `option` | `true` if it belongs to an option not yet chosen, such as one an ADR weighs. Always present |

- **An FQN is unique within its `node`,** so `element/close` and `deployment/close` can both exist.
- **An FQN is letters, digits, `_` and `-`, in names joined by `.`,** each name starting with a letter or digit, so it fits the ID part of a reference ([identity.md](identity.md#references)).
- **A uid is unique** across the nodes, and never the same as an artefact's. The binding gives each one once.

**A view:**

| Key | Meaning |
| -- | -- |
| `id` | The view's id in the model, unique among its views |
| `title` | Its title, for people |
| `view-kind` | `element`, a static view of elements; `dynamic`, a sequence of steps; or `deployment`, a view of deployment nodes |

Views aren't nodes of the graph. The checks below need them, and an architecture view names one in `diagrams`.

## Model references

A link field points at a model node with a **model reference**, `element/<fqn>` or `deployment/<fqn>` ([identity.md](identity.md#model-references)). `element` and `deployment` are reserved, so no kind may take either name.

- **It resolves** to the node with that `node` and `fqn`. One that resolves to no node is `broken-reference` (warning), as for an artefact.
- **It stays within its project.** One qualified with a project ID is `malformed-reference`.
- **A field allows the model** by naming `element` or `deployment` in its `targets` ([definitions.md](definitions.md#link-fields)). `any` means any kind, and allows neither.
- **In the graph,** each model node a reference resolves to is a node, keyed by its `uid`, or by `element:<fqn>` or `deployment:<fqn>` when it has none ([graph.md](graph.md#model-nodes)).

## Links to the model

Six kinds have an `elements` link field, each with its own relationship:

| Kind | Relationship | Inverse | Targets |
| -- | -- | -- | -- |
| `requirement` | `allocated-to` | `allocated` | `element`, `deployment` |
| `risk` | `materialises-in` | `exposed-to` | `element`, `deployment` |
| `control` | `implemented-by` | `implements` | `element`, `deployment` |
| `adr` | `affects` | `affected-by` | `element`, `deployment` |
| `acd` | `concerns` | `concerned-by` | `element`, `deployment` |
| `stakeholder` | `represented-by` | `represents` | `element` |

```yaml
elements:
- element/close.reconciler
- deployment/prod.vm
elements-pending:
- Evidence archive
```

- **Placeholders are allowed** (`elements-pending`), for a part the model doesn't have yet. Its placeholder node in the graph has no kind ([graph.md](graph.md#other-nodes)). When a model node's `title` matches a placeholder's text, the owner's check script reports it (`resolvable-placeholder`), as for an artefact.
- **The field isn't expected,** for now: an artefact without it raises nothing. Rules for which artefacts should be linked to the model are deferred.
- **Adding it migrated nothing.** It's a new optional field, so each kind's next version only loosens ([versions.md](versions.md#a-version-that-only-loosens)).
- **A link to a retired node** is a warning (`link-to-retired-element`): the field points at a node whose `lifecycle` is `retired`. The link is still read, and still an edge.
- **Rolling links up to parent elements is for views,** not the graph: a link to `close.reconciler` is an edge to that node alone.

## Architecture views

`architecture-view` explains one diagram. It lives in `solution-model/architecture-views/`, with no type folders, because `solution-model/` is a shared directory ([repository.md](repository.md#the-rules)). Its definition is `kinds/architecture-view/<n>.yml`.

| Code | Type | Expected view kind |
| -- | -- | -- |
| `CTX` | `context` | any |
| `BBV` | `building-block` | any |
| `RTV` | `runtime` | `dynamic` |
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
- **The body has two sections,** `Overview` and `Motivation`. The headings arc42 suggests for each type (Business context, Interfaces, Scenario, Notable aspects and so on) are guidance in Eero's skills, written as text or as headings inside the two sections.
- **The model view holds the diagram, the artefact the explanation,** and each element's responsibility stays in its own description. Navigation between views stays in the model.

### Checks

| Code | Level | When | Reported |
| -- | -- | -- | -- |
| `view-not-in-model` | warning | A `view` entry names a view the model doesn't have | On the artefact |
| `view-kind-mismatch` | info | An `RTV` presents a view whose `view-kind` isn't `dynamic`, or a `DPV` one that isn't `deployment` | On the artefact |
| `view-presented-twice` | warning | Two or more architecture views present the same model view, so two explanations of one picture may contradict each other | In the graph's issues, with the `paths` of the artefacts and the `view` |
| `view-without-artefact` | info | A model view no architecture view presents: a working view, which is allowed | In the graph's issues, with the `view` |
| `link-to-retired-element` | warning | A link field points at a node whose `lifecycle` is `retired` | On the artefact |

- **The kind of view is a convention,** so a mismatch is only info: an exported sequence diagram, or a static view of a runtime, is a legitimate choice. A `file` entry is never checked against the type.
- **A superseded architecture view doesn't count** for `view-presented-twice` or `view-without-artefact`: one whose status is in the `retired` category presents nothing, so its replacement can present the same view. Its own entries are still checked.

## Deferred

- **Mermaid.** A Mermaid diagram isn't tied to the model, so links and findings can't be shown on it, and it can drift from the model. A Mermaid block in the body is ordinary prose, which the spec ignores. Adding a `mermaid` entry to `diagrams` later only loosens.
- **Coverage rules,** such as which types of requirement should be allocated to an element. Many requirements are unallocated only because the model has gaps.
- **IcePanel,** as a second binding or a source of the model.
