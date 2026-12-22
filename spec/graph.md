# The graph

A repository's artefacts and their links form a graph. This page defines the graph's format, so that every implementation produces the same graph from the same repository, and exporters (Jira, ServiceNow, Backstage) have a format that no single product release can change under them. Its schema is `schemas/graph.schema.json`, versioned with the specification, and the `graph/` fixtures fix its exact shape ([conformance.md](conformance.md)).

## Where a graph goes

**A graph is never part of the repository.** A tool writes it to stdout, or to a path the person gives (`--out`), and keeps any cache in the user's cache folder ([repository.md](repository.md#files-at-the-root)). There's no default file in the repository.

## The document

```json
{
  "spec-version": "2.2",
  "project-id": "7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13",
  "nodes": [ … ],
  "edges": [ … ],
  "issues": [ … ]
}
```

| Key | Meaning |
| -- | -- |
| `spec-version` | The version of the specification the graph follows |
| `project-id` | The project the repository belongs to |
| `nodes` | Every node, sorted by `key` |
| `edges` | Every edge, sorted by `from`, then `relationship`, then `to` |
| `issues` | Issues that belong to the repository as a whole, not to one node, such as a duplicate `uid`. Each is `{code, level, paths, view, fqn, reference}`, where `paths` lists the files it concerns, sorted; `view`, for a check on the solution model, names the model view it concerns; and `fqn` and `reference`, for `workflow-element-not-in-model`, name the workflow and the reference that resolves to nothing ([solution-model.md](solution-model.md#checks)). Each has whichever of them applies |

**The graph leaves out** the definitions, which consumers read from the specification package or their vendored copy, and any timestamp, so the same repository always gives the same graph.

**Keys are kebab-case**, like every key the specification defines.

## Nodes

Every node has a `key`, unique in the graph, and a `node` saying what it is.

### Artefacts

One node for each file readers recognise as an artefact ([repository.md](repository.md#which-files-are-artefacts)). Files they ignore aren't in the graph.

**Attachments aren't nodes,** because nothing links to an attachment except its owner. Each is listed in its owner's `attachments`, worked out from its name. One whose ID matches no artefact is an issue of the repository's (`orphaned-attachment`), with its path.

```json
{
  "key": "3f0e9a54-6c1d-4b7e-8a25-91d4c7e0b362",
  "node": "artefact",
  "uid": "3f0e9a54-6c1d-4b7e-8a25-91d4c7e0b362",
  "kind": "requirement",
  "id": "FR-0042",
  "project-id": "7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13",
  "path": "requirements/functional/FR-0042-approve-purchase-requisition.md",
  "front-matter": { … },
  "body": { "description": "A buyer submits a purchase requisition…" },
  "derived": { "child-count": 2 },
  "category": "active",
  "attachments": ["requirements/functional/FR-0042-approval-screen.png"],
  "issues": [ ]
}
```

| Key | Meaning |
| -- | -- |
| `key` | The artefact's `uid`, or `path:<path>` when it has none that's usable ([below](#an-artefact-without-a-usable-uid)) |
| `uid`, `kind`, `id`, `project-id` | From its front matter, each where it's present and well formed |
| `path` | Its path, relative to the root, with `/` separators |
| `front-matter` | The front matter as written, with its flat keys. Values keep their types. Dates are strings |
| `body` | Its body fields, by field name |
| `derived` | Every derived value, the ones never stored included, by field name |
| `category` | Its lifecycle category, if its kind declares categories |
| `attachments` | The paths of its attachments, relative to the root, sorted, if it has any ([repository.md](repository.md#attachments)) |
| `issues` | Issues found when checking it, each `{code, level}` |

### An artefact without a usable `uid`

An artefact is keyed `path:<path>`, by its path relative to the root, when its `uid` is:

- **missing**, as in a file written before 2.0 (`missing-uid`);
- **malformed** (`malformed-identity`);
- **shared with another file**, which happens only when someone copies a file by hand and leaves its `uid` as it was (`duplicate-uid`). Every file that shares it is keyed by its path, so no file wins by accident.

The node still has every other key, and its issues say why. A missing or malformed `uid` is an issue on the node. A shared one is an issue of the repository's, whose `paths` lists the files that share it. Everything that points at the artefact, an edge from a reference included, uses its path key.

### Model nodes

One node for each element, deployment node, workflow and workflow step of the project's solution model ([solution-model.md](solution-model.md)), as the bindings give them, whether or not anything links to it. A project with no model has none, and a binding the reader can't read gives none.

```json
{
  "key": "2a3b4c5d-6e7f-4a8b-9c0d-1e2f3a4b5c6d",
  "node": "element",
  "uid": "2a3b4c5d-6e7f-4a8b-9c0d-1e2f3a4b5c6d",
  "fqn": "close.reconciler",
  "parent": "close",
  "c4-kind": "container",
  "title": "Reconciliation engine",
  "lifecycle": "proposed",
  "option": false
}
```

A workflow step has no `uid`, so it's keyed by its FQN:

```json
{
  "key": "workflow:opportunity.Activity_Approve",
  "node": "workflow",
  "fqn": "opportunity.Activity_Approve",
  "parent": "opportunity",
  "workflow-kind": "user-task",
  "elements": ["element/dynamics", "element/delegate"],
  "title": "Approve request",
  "option": false
}
```

| Key | Meaning |
| -- | -- |
| `key` | The node's `uid`, or `element:<fqn>`, `deployment:<fqn>` or `workflow:<fqn>` when it has none, as an artefact without a uid is keyed by its path. A workflow node never has one |
| `node` | `element`, `deployment` or `workflow` |
| `uid`, `fqn`, `parent`, `c4-kind`, `workflow-kind`, `elements`, `title`, `tags`, `lifecycle`, `option` | As in the model-node format ([solution-model.md](solution-model.md#the-model-node-format)), each where it's present |

- **A reference to a model node** is an edge to its key, with the link field's relationship, and its inverse is derived, as for an artefact.
- **`parent` is a property, not an edge,** and so is a step's `elements`. Rolling links up to parent elements is for views, not the graph, and which workflows involve a system is a query over the steps' `elements`.
- **Views aren't nodes.** Their checks are issues of the repository's, or of the artefact that presents them.

### Other nodes

| `node` | `key` | What it is |
| -- | -- | -- |
| `placeholder` | `pending:<holder key>/<field>/<text>` | An artefact that should exist but doesn't yet ([definitions.md](definitions.md#placeholders)). It has `kind` (the link field's target kind) and `label` (its text). A placeholder for a part of the solution model has `model: true` in place of `kind` |
| `external` | `external:<project-id>/<kind>/<id>`, or `external:<uid>` | An artefact outside the graph: one named by a reference across projects, with `project-id`, `kind` and `id`; or the source of a copy that isn't in this repository, with `uid` only |
| `missing` | `missing:<kind>/<id>` | The target of a reference that resolves to nothing in this project. It has `kind` and `id`. For a broken model reference, `kind` is `element`, `deployment` or `workflow` and `id` the FQN (`missing:element/close.archive`, `missing:workflow/opportunity.Activity_Gone`). |
| `request` | `request:<path>` | A request in `working/`, keyed by its path ([requests.md](requests.md#requests-in-a-graph)). It has `path` and `status` |

## Edges

```json
{ "from": "3f0e…", "to": "9d2e…", "relationship": "parents", "origin": "declared", "layer": "artefact" }
```

| Key | Meaning |
| -- | -- |
| `from`, `to` | Node keys |
| `relationship` | The relationship's name from the vocabulary, the inverse's name for a derived edge, `derived-from` for lineage, and `raised-for` or `completed-artefact` for a request |
| `origin` | `declared`: written in a link field. `derived`: the inverse of a declared edge |
| `layer` | `artefact`, `lineage` (`derived-from`) or `request` (transient) |

- **Every declared edge has its inverse** as a derived edge, from the target back to the source, named by the vocabulary's `inverse`. A symmetric relationship's inverse has the same name.
- **A reference to a placeholder, an external artefact, a model node or a missing target** is an edge to that node, in the `artefact` layer.
- **An ambiguous reference**, to an ID that two artefacts share, has no edge: the graph doesn't guess which one is meant. The artefact that holds it has the issue (`ambiguous-reference`).
- **`derived-from`** is an edge in the `lineage` layer, to the node whose key is the source's `uid` if there is one, and otherwise to the `external` node `external:<uid>`.

## Comparing graphs

**Graphs are compared as parsed JSON, in this order:** nodes sorted by `key`, edges by `from`, then `relationship`, then `to`. A repository always gives the same graph content in the same order. It needn't give the same bytes: implementations format JSON their own way.

## A tool's own format

A tool's own index, such as the Workbench's, may be a superset of this format. Its extras go under one key named for the tool, starting `x-` (`"x-workbench": {…}`), at the top level or on a node. A tool may record a timestamp there. A consumer ignores `x-` keys it doesn't know.
