# The graph

A repository's artefacts and their links form a graph. This page defines the graph's format, so that every implementation produces the same graph from the same repository, and exporters (Jira, ServiceNow, Backstage) have a format that no single product release can change under them. Its schema is `schemas/graph.schema.json`, versioned with the specification, and the `graph/` fixtures fix its exact shape ([conformance.md](conformance.md)).

## Where a graph goes

**A graph is never part of the repository.** A tool writes it to stdout, or to a path the person gives (`--out`), and keeps any cache in the user's cache folder ([repository.md](repository.md#files-at-the-root)). There's no default file in the repository.

## The document

```json
{
  "spec-version": "2.0",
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
| `issues` | Issues that belong to the repository as a whole, not to one node, such as a duplicate `uid` |

**The graph leaves out** the definitions, which consumers read from the specification package or their vendored copy, and any timestamp, so the same repository always gives the same graph.

**Keys are kebab-case**, like every key the specification defines.

## Nodes

Every node has a `key`, unique in the graph, and a `node` saying what it is.

### Artefacts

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
  "issues": [ ]
}
```

| Key | Meaning |
| -- | -- |
| `key` | The artefact's `uid` |
| `uid`, `kind`, `id`, `project-id` | From its front matter |
| `path` | Its path, relative to the root, with `/` separators |
| `front-matter` | The front matter as written, with its flat keys. Values keep their types. Dates are strings |
| `body` | Its body fields, by field name |
| `derived` | Every derived value, the ones never stored included, by field name |
| `category` | Its lifecycle category, if its kind declares categories |
| `issues` | Issues found when checking it, each `{code, level}` |

### Other nodes

| `node` | `key` | What it is |
| -- | -- | -- |
| `placeholder` | `pending:<holder uid>/<field>/<text>` | An artefact that should exist but doesn't yet ([definitions.md](definitions.md#placeholders)). It has `kind` (the link field's target kind) and `label` (its text) |
| `external` | `external:<project-id>/<kind>/<id>`, or `external:<uid>` | An artefact outside the graph: one named by a reference across projects, with `project-id`, `kind` and `id`; or the source of a copy that isn't in this repository, with `uid` only |
| `missing` | `missing:<kind>/<id>` | The target of a reference that resolves to nothing in this project. It has `kind` and `id` |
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
- **A reference to a placeholder, an external artefact or a missing target** is an edge to that node.
- **`derived-from`** is an edge in the `lineage` layer, to the source's node if it's in the graph, and otherwise to the `external` node `external:<uid>`.

## Comparing graphs

**Graphs are compared as parsed JSON, in this order:** nodes sorted by `key`, edges by `from`, then `relationship`, then `to`. A repository always gives the same graph content in the same order. It needn't give the same bytes: implementations format JSON their own way.

## A tool's own format

A tool's own index, such as the Workbench's, may be a superset of this format. Its extras go under one key named for the tool, starting `x-` (`"x-workbench": {…}`), at the top level or on a node. A tool may record a timestamp there. A consumer ignores `x-` keys it doesn't know.
