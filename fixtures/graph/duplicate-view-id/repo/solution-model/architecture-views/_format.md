---
derived: true
kind: architecture-view
owner: eero
definition: architecture-view@3
---

# Format: Architecture view

An architecture view explains one diagram of the solution: what it shows, why it's drawn that way, and what a reader should notice. The diagram is a view in the project's solution model, a business workflow among them, or an image attached to the artefact; the model holds the picture and each element's own description, and the artefact holds the explanation. Eero writes architecture views, with arc42's headings for each type as guidance: context (arc42 §3), building block (§5), runtime (§6) and deployment (§7). Robinson writes the runtime views that present workflows. A good one names the part of the model it's scoped to, says what the diagram leaves out, and cites the decisions, risks and requirements that shaped it. A workflow's view is scoped to the nearest element that contains every lane's, and has no scope when none does. A view can be captured with only its title and type: leave out what isn't known yet, rather than guessing. A person confirms the author and the status, whatever a request suggests.

```yaml
kind: architecture-view
version: 3
owner: eero
label: Architecture view
label-plural: Architecture views
description: >-
  An architecture view explains one diagram of the solution: what it shows,
  why it's drawn that way, and what a reader should notice. The diagram is a
  view in the project's solution model, a business workflow among them, or an
  image attached to the artefact; the model holds the picture and each
  element's own description, and the artefact holds the explanation. Eero
  writes architecture views, with arc42's headings for each type as guidance:
  context (arc42 §3), building block (§5), runtime (§6) and deployment (§7).
  Robinson writes the runtime views that present workflows. A good one names
  the part of the model it's scoped to, says what the diagram leaves out, and
  cites the decisions, risks and requirements that shaped it. A workflow's
  view is scoped to the nearest element that contains every lane's, and has
  no scope when none does. A view can be captured with only its title
  and type: leave out what isn't known yet, rather than guessing. A person
  confirms the author and the status, whatever a request suggests.

types:
  CTX: context
  BBV: building-block
  RTV: runtime
  DPV: deployment
type-field: type
summary-fields: [status, type, scope]
change-log: true

required: [title, type, status, author]
expected:
  proposed: [overview]
  active: [diagrams, motivation]
fields:
  title:
    type: string
    title: Title
    description: What the diagram shows, in a few words.
  type:
    type: string
    title: Type
    description: Which kind of architecture view it is.
    enum: [context, building-block, runtime, deployment]
    labels:
      context: Context
      building-block: Building block
      runtime: Runtime
      deployment: Deployment
  status:
    type: string
    title: Status
    enum: [draft, proposed, accepted, superseded]
    manual-review: true
  author:
    type: string
    title: Author
    description: Who wrote it down.
    manual-review: true
    default: {person: confirmed-by}
  diagrams:
    type: array
    title: Diagrams
    description: >-
      The diagram it explains, one for now. Each entry holds exactly one of
      view, the id of a view in the project's solution model, a workflow's
      included, or file, one of the artefact's own attachments, such as an
      exported image.
    maxItems: 1
    items:
      type: object
      properties:
        view: {type: string, minLength: 1}
        file: {type: string, attachment: image}
      additionalProperties: false
  scope:
    type: string
    title: Scope
    description: The part of the solution model the diagram shows, as element/<fqn> or deployment/<fqn>. For a workflow, the nearest element that contains every element its lanes and pools stand for, or none when no element does.
  level:
    type: integer
    title: Level
    description: How deep the scope sits in the model, set by Eero from the scope's depth. The top level is 1.
    minimum: 1
    owner-only: true
  source:
    type: string
    title: Source
    description: Where the view came from, such as a workshop, a review, or the records a request was raised for.
  related:
    type: array
    title: Related
    description: Related artefacts of any kind, such as the decisions, risks, requirements and quality goals that shaped the diagram.
    items: {type: string}
    uniqueItems: true
  supersedes:
    type: array
    title: Supersedes
    description: The architecture views this one replaces.
    items: {type: string}
    uniqueItems: true
  tags:
    type: array
    title: Tags
    items: {type: string}
    uniqueItems: true
  overview:
    type: string
    title: Overview
    description: What the diagram shows and leaves out, and what a reader should notice. The headings arc42 suggests for the type may go here.
    body: Overview
    empty-text: _None._
  motivation:
    type: string
    title: Motivation
    description: Why the solution is shaped this way, citing the decisions, risks and requirements behind it.
    body: Motivation
    empty-text: _None._

links:
  scope:
    relationship: scoped-to
    targets: [element, deployment]
  related:
    targets: any
  supersedes:
    targets: [architecture-view]

lifecycle:
  starting-status: draft
  create-statuses: [proposed, accepted]
  categories:
    draft: proposed
    proposed: proposed
    accepted: active
    superseded: retired
```
