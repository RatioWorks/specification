---
derived: true
kind: risk
owner: whiskey-tango
definition: risk@3
---

# Format: Risk

A risk is an uncertain event that would affect the solution's objectives if it happened. Whiskey Tango records each one as a statement with a cause, an event and a consequence ("Because <cause>, <event> may occur, leading to <consequence>"), rated under the project's assessment scheme. The rating is derived from the likelihood and the impact, never supplied. A good request for one gives the cause (a fact or condition that exists now), the event (what might happen), the consequence (the effect on the solution or the business), and the records it comes from, one risk per item. A risk can be recorded before it's assessed: leave out what isn't known yet, rather than guessing. A person settles the likelihood, impact, treatment, residual ratings, owner and author, and only a person accepts a risk.

```yaml
kind: risk
version: 3
owner: whiskey-tango
label: Risk
label-plural: Risks
description: >-
  A risk is an uncertain event that would affect the solution's objectives if
  it happened. Whiskey Tango records each one as a statement with a cause, an
  event and a consequence ("Because <cause>, <event> may occur, leading to
  <consequence>"), rated under the project's assessment scheme. The rating is
  derived from the likelihood and the impact, never supplied. A good request
  for one gives the cause (a fact or condition that exists now), the event
  (what might happen), the consequence (the effect on the solution or the
  business), and the records it comes from, one risk per item. A risk can be
  recorded before it's assessed: leave out what isn't known yet, rather than
  guessing. A person settles the likelihood, impact, treatment, residual
  ratings, owner and author, and only a person accepts a risk.

types:
  TECH: technical
  INTG: integration
  SEC: security
  COMP: compliance
  VND: vendor
  OPS: operational
  DEL: delivery
type-field: category
folders:
  TECH: technical
  INTG: integration
  SEC: security
  COMP: compliance
  VND: vendor
  OPS: operational
  DEL: delivery
summary-fields: [rating, status, category, owner]
change-log: true

required: [title, category, status, author]
expected:
  active: [source, owner, likelihood, impact, treatment]
fields:
  title:
    type: string
    title: Title
    description: A short noun phrase naming the risk, without a "risk of" prefix.
  category:
    type: string
    title: Category
    enum: [TECH, INTG, SEC, COMP, VND, OPS, DEL]
    labels:
      TECH: Technical
      INTG: Integration
      SEC: Security
      COMP: Compliance
      VND: Vendor
      OPS: Operational
      DEL: Delivery
  status:
    type: string
    title: Status
    enum: [open, mitigated, accepted, closed, retired]
    manual-review: true
  author:
    type: string
    title: Author
    description: Who documented the risk.
    manual-review: true
    default: {person: confirmed-by}
  owner:
    type: string
    title: Owner
    description: Who is accountable for managing and monitoring the risk.
    manual-review: true
  source:
    type: string
    title: Source
    description: Where it was identified, such as a workshop, a document, or the records a request was raised for.
  treatment:
    type: string
    title: Treatment
    description: The ISO 31000 treatment strategy.
    enum: [avoid, reduce, transfer, accept]
    labels: {avoid: Avoid, reduce: Reduce, transfer: Transfer, accept: Accept}
    manual-review: true
  review-date:
    type: string
    title: Review date
    description: When the risk is next reviewed. The default comes from the rating, through the scheme's review intervals.
    format: date
    default:
      date-offset:
        from: today
        interval: {lookup: {keys: [rating], scheme-table: {assessment: risk, table: review-interval}}}
  requirements:
    type: array
    title: Requirements threatened
    description: The requirements the risk threatens.
    items: {type: string}
    uniqueItems: true
  related:
    type: array
    title: Related
    description: Related artefacts of any kind, such as another risk, an ACD, a control or an ADR.
    items: {type: string}
    uniqueItems: true
  elements:
    type: array
    title: Elements
    description: The parts of the solution model it would materialise in, elements, deployment nodes or workflow steps, as element/<fqn>, deployment/<fqn> or workflow/<fqn>. A part the model doesn't have yet goes in elements-pending.
    items: {type: string}
    uniqueItems: true
  component:
    type: string
    title: Component
    description: The component or integration most exposed to the risk.
  release:
    type: string
    title: Release
    description: The phase or release it matters to.
  tags:
    type: array
    title: Tags
    items: {type: string}
    uniqueItems: true
  compliance:
    type: array
    title: Compliance
    description: The frameworks and controls it relates to, each a framework and a control.
    items:
      type: object
      properties:
        framework: {type: string}
        control: {type: string}
      required: [framework, control]
      additionalProperties: false
  description:
    type: string
    title: Description
    description: The risk statement, with its cause, event and consequence, in plain words.
    body: Description
    empty-text: _None._
  treatment-plan:
    type: string
    title: Treatment plan
    description: What will be done, by whom and by when.
    body: Treatment plan
    empty-text: _None._
  residual-risk:
    type: string
    title: Residual risk
    description: What remains after treatment, in prose.
    body: Residual risk
    empty-text: _None._
  triggers:
    type: string
    title: Triggers and indicators
    description: Early warning signs that the risk is happening.
    body: Triggers and indicators
    empty-text: _None._
  assumptions:
    type: string
    title: Assumptions
    description: The assumptions the assessment rests on.
    body: Assumptions
    empty-text: _None._
  open-questions:
    type: string
    title: Open questions
    description: Questions still to answer, each with its owner and status.
    body: Open questions
    empty-text: _None._

links:
  requirements:
    relationship: threatens
    targets: [requirement]
  related:
    targets: any
  elements:
    relationship: materialises-in
    targets: [element, deployment, workflow]
    placeholders: true

lifecycle:
  starting-status: open
  categories:
    open: active
    mitigated: active
    accepted: active
    closed: done
    retired: retired

assessments:
  risk:
    requires:
      factors: [likelihood, impact]
      output: rating
      first-stage: inherent
```
