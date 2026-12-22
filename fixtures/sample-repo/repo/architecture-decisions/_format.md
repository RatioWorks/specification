---
derived: true
kind: adr
owner: chesterton
definition: adr@3
---

# Format: Architecture decision

An ADR records one architecture decision: the problem, the options considered, the option chosen and why, and what follows from it. Chesterton writes ADRs in MADR 4 form. A person decides, and an accepted ADR is never edited: a newer ADR supersedes it. A good request for one gives the problem, not just a preferred answer; the options you know of, at least two if you can; the drivers behind it (requirements, constraints, risks or controls, cited as references); and who decides. A proposed ADR can be captured with only its title: leave out what isn't known yet, rather than guessing. A person confirms the chosen option, the author, the owner and the status, whatever a request suggests.

```yaml
kind: adr
version: 3
owner: chesterton
label: Architecture decision
label-plural: Architecture decisions
description: >-
  An ADR records one architecture decision: the problem, the options
  considered, the option chosen and why, and what follows from it. Chesterton
  writes ADRs in MADR 4 form. A person decides, and an accepted ADR is never
  edited: a newer ADR supersedes it. A good request for one gives the problem,
  not just a preferred answer; the options you know of, at least two if you
  can; the drivers behind it (requirements, constraints, risks or controls,
  cited as references); and who decides. A proposed ADR can be captured with
  only its title: leave out what isn't known yet, rather than guessing. A
  person confirms the chosen option, the author, the owner and the status,
  whatever a request suggests.

codes: [ADR]
summary-fields: [status, owner, decision-makers]
change-log: true

required: [title, status, author]
expected:
  proposed: [context, options, source]
  active: [outcome, owner, decision-makers]
fields:
  title:
    type: string
    title: Title
    description: A short title that names the problem and the choice.
  status:
    type: string
    title: Status
    enum: [proposed, accepted, rejected, deprecated, superseded]
    manual-review: true
  supersedes:
    type: array
    title: Supersedes
    description: The ADRs this one replaces. Each is accepted when this one is written.
    items: {type: string}
    uniqueItems: true
  author:
    type: string
    title: Author
    description: Who captured the ADR.
    manual-review: true
    default: {person: confirmed-by}
  owner:
    type: string
    title: Owner
    description: Who is accountable for it.
    manual-review: true
  decision-makers:
    type: array
    title: Decision makers
    description: Everyone involved in making the decision.
    items: {type: string}
  consulted:
    type: array
    title: Consulted
    description: Whose opinions were sought.
    items: {type: string}
  informed:
    type: array
    title: Informed
    description: Who is kept up to date.
    items: {type: string}
  source:
    type: string
    title: Source
    description: Where the decision came from, such as a workshop, a document, or the records a request was raised for.
  related:
    type: array
    title: Related
    description: Related artefacts of any kind.
    items: {type: string}
    uniqueItems: true
  elements:
    type: array
    title: Elements
    description: The elements, deployment nodes and workflow steps the decision affects, an option's included, as element/<fqn>, deployment/<fqn> or workflow/<fqn>. A part the model doesn't have yet goes in elements-pending.
    items: {type: string}
    uniqueItems: true
  tags:
    type: array
    title: Tags
    items: {type: string}
    uniqueItems: true
  context:
    type: string
    title: Context and problem statement
    body: Context and Problem Statement
    empty-text: _None._
  drivers:
    type: string
    title: Decision drivers
    body: Decision Drivers
    empty-text: _None._
  options:
    type: string
    title: Considered options
    description: The options considered, at least two.
    body: Considered Options
    empty-text: _None._
  outcome:
    type: string
    title: Decision outcome
    description: >-
      The chosen option and why, as 'Chosen option: "<option>", because
      <rationale>', with its Consequences and Confirmation as level-3
      subsections. A rejected ADR still names the option that was proposed.
    body: Decision Outcome
    empty-text: _None._
  pros-and-cons:
    type: string
    title: Pros and cons of the options
    body: Pros and Cons of the Options
    empty-text: _None._
  more-information:
    type: string
    title: More information
    body: More Information
    empty-text: _None._

links:
  supersedes:
    targets: [adr]
  related:
    targets: any
  elements:
    relationship: affects
    targets: [element, deployment, workflow]
    placeholders: true

lifecycle:
  starting-status: proposed
  create-statuses: [accepted, rejected]
  categories:
    proposed: proposed
    accepted: active
    rejected: retired
    deprecated: retired
    superseded: retired
  transitions:
    proposed:
    - to: accepted
    - to: rejected
    accepted:
    - to: deprecated
    - to: superseded
    superseded:
    - to: accepted
      owner-only: true
```
