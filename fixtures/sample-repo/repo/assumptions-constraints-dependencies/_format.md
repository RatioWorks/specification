---
derived: true
kind: acd
owner: needs
definition: acd@3
---

# Format: Assumption, constraint or dependency

An ACD is an assumption (taken as true without proof), a constraint (a limit the solution must work within) or a dependency (something outside the solution that it relies on), recorded with its impact if it proves wrong. A good ACD covers one item; says what happens if it's wrong, and who can confirm it; and cites the records it comes from. A request for one should give the same. An ACD can be captured with only its title and type: leave out what isn't known yet, rather than guessing. A person confirms the author, owner and validation, whatever a request suggests.

```yaml
kind: acd
version: 3
owner: needs
label: Assumption, constraint or dependency
label-plural: Assumptions, constraints and dependencies
description: >-
  An ACD is an assumption (taken as true without proof), a constraint (a limit
  the solution must work within) or a dependency (something outside the
  solution that it relies on), recorded with its impact if it proves wrong. A
  good ACD covers one item; says what happens if it's wrong, and who can
  confirm it; and cites the records it comes from. A request for one should
  give the same. An ACD can be captured with only its title and type: leave
  out what isn't known yet, rather than guessing. A person confirms the author,
  owner and validation, whatever a request suggests.

types:
  ASM: assumption
  CON: constraint
  DEP: dependency
type-field: type
folders:
  ASM: assumptions
  CON: constraints
  DEP: dependencies
summary-fields: [status, type, impact-severity, owner]
change-log: true

required: [title, type, status, author]
expected:
  proposed: [description, source]
  active: [owner]
fields:
  title:
    type: string
    title: Title
    description: A short noun phrase.
  type:
    type: string
    title: Type
    enum: [assumption, constraint, dependency]
    labels: {assumption: Assumption, constraint: Constraint, dependency: Dependency}
  status:
    type: string
    title: Status
    enum: [draft, confirmed, validated, superseded, resolved]
  author:
    type: string
    title: Author
    description: Who captured it.
    manual-review: true
    default: {person: confirmed-by}
  owner:
    type: string
    title: Owner
    description: Who is accountable for validating or managing it.
    manual-review: true
  stakeholders:
    type: array
    title: Stakeholders
    description: The project's stakeholders with a material interest in it. Roles not yet recorded go in stakeholders-pending.
    items: {type: string}
    uniqueItems: true
  source:
    type: string
    title: Source
    description: Where it came from, such as a session, a requirement, a document, or the records a request was raised for.
  impact-severity:
    type: string
    title: Impact severity
    description: How severe its impact would be if it proved wrong.
    enum: [low, medium, high, critical]
  related:
    type: array
    title: Related
    description: Related artefacts of any kind, such as another ACD, a requirement or a risk.
    items: {type: string}
    uniqueItems: true
  elements:
    type: array
    title: Elements
    description: The parts of the solution model it concerns, elements, deployment nodes or workflow steps, as element/<fqn>, deployment/<fqn> or workflow/<fqn>. A part the model doesn't have yet goes in elements-pending.
    items: {type: string}
    uniqueItems: true
  tags:
    type: array
    title: Tags
    items: {type: string}
    uniqueItems: true
  validation-status:
    type: string
    title: Validation status
    description: Whether it has been confirmed against evidence.
    enum: [unvalidated, in-progress, validated]
    default: unvalidated
    manual-review: true
  validation-owner:
    type: string
    title: Validation owner
    description: Who validates it, or commissions the validation.
    manual-review: true
  description:
    type: string
    title: Description
    description: What is assumed, constrained or depended on, in plain words.
    body: Description
    empty-text: _None._
  rationale:
    type: string
    title: Rationale
    description: Why it holds, or why it matters.
    body: Rationale
    empty-text: _None._
  impact:
    type: string
    title: Impact if wrong or violated
    description: What happens if it proves false, or is breached.
    body: Impact if wrong or violated
    empty-text: _None._
  validation-notes:
    type: string
    title: Validation
    description: Notes on validation so far.
    body: Validation
    empty-text: _None._
  open-questions:
    type: string
    title: Open questions
    description: Questions still to answer, each with its owner.
    body: Open questions
    empty-text: _None._

links:
  stakeholders:
    targets: [stakeholder]
    placeholders: true
  related:
    targets: any
  elements:
    relationship: concerns
    targets: [element, deployment, workflow]
    placeholders: true

lifecycle:
  starting-status: draft
  categories:
    draft: proposed
    confirmed: active
    validated: active
    resolved: done
    superseded: retired
```
