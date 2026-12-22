---
derived: true
kind: requirement
owner: needs
definition: requirement@3
---

# Format: Requirement

A requirement says what the solution must do, or how well, as one testable shall-statement: "<subject> shall <verb> <object> <qualifier>". Needs Must writes requirements following ISO/IEC/IEEE 29148 and the INCOSE rules, classified with FURPS+. A good requirement states the need, not the design; says who needs it, and how you'd know it's met; and cites the records it comes from. A request for one should give the same, and say if it conflicts with an existing requirement. A requirement can be captured with only its title and type: leave out what isn't known yet, rather than guessing, and add it as it's settled. A person confirms the author, owner, priority and status, whatever a request suggests.

```yaml
kind: requirement
version: 3
owner: needs
label: Requirement
label-plural: Requirements
description: >-
  A requirement says what the solution must do, or how well, as one testable
  shall-statement: "<subject> shall <verb> <object> <qualifier>". Needs Must
  writes requirements following ISO/IEC/IEEE 29148 and the INCOSE rules,
  classified with FURPS+. A good requirement states the need, not the design;
  says who needs it, and how you'd know it's met; and cites the records it
  comes from. A request for one should give the same, and say if it conflicts
  with an existing requirement. A requirement can be captured with only its
  title and type: leave out what isn't known yet, rather than guessing, and add
  it as it's settled. A person confirms the author, owner, priority and status,
  whatever a request suggests.

types:
  FR: functional
  UR: usability
  RR: reliability
  PR: performance
  SR: supportability
  SEC: security
  DR: data
  IR: interface
  CR: constraint
  BR: business-rule
type-field: type
folders:
  FR: functional
  UR: usability
  RR: reliability
  PR: performance
  SR: supportability
  SEC: security
  DR: data
  IR: interface
  CR: constraint
  BR: business-rule
summary-fields: [status, priority, type, owner]
change-log: true

required: [title, type, status, author]
expected:
  proposed: [statement, source]
  active: [owner, priority, verification-method]
fields:
  title:
    type: string
    title: Title
    description: A short imperative noun phrase.
  type:
    type: string
    title: Type
    description: The FURPS+ category.
    enum: [functional, usability, reliability, performance, supportability, security, data, interface, constraint, business-rule]
    labels:
      functional: Functional
      usability: Usability
      reliability: Reliability
      performance: Performance
      supportability: Supportability
      security: Security
      data: Data
      interface: Interface
      constraint: Constraint
      business-rule: Business rule
  subtype:
    type: string
    title: Subtype
    description: A finer category within the type, such as workflow or audit.
  status:
    type: string
    title: Status
    enum: [draft, proposed, approved, implemented, verified, deferred, rejected, obsolete]
    manual-review: true
  author:
    type: string
    title: Author
    description: Who wrote it down.
    manual-review: true
    default: {person: confirmed-by}
  owner:
    type: string
    title: Owner
    description: Who is accountable for it being right and current.
    manual-review: true
  stakeholders:
    type: array
    title: Stakeholders
    description: The project's stakeholders who care about it. Roles not yet recorded go in stakeholders-pending.
    items: {type: string}
    uniqueItems: true
  priority:
    type: string
    title: Priority
    description: MoSCoW priority.
    enum: [must, should, could, wont]
    labels: {must: Must, should: Should, could: Could, wont: "Won't"}
    manual-review: true
  criticality:
    type: string
    title: Criticality
    description: The business impact if it isn't delivered.
    enum: [high, medium, low]
  risk:
    type: string
    title: Implementation risk
    enum: [high, medium, low]
  source:
    type: string
    title: Source
    description: Where it came from, such as a workshop, a document, or the records a request was raised for.
  parents:
    type: array
    title: Parents
    description: What it refines or serves, upstream. Requirements it refines, and the project's goals.
    items: {type: string}
    uniqueItems: true
  related:
    type: array
    title: Related
    description: Related artefacts of any kind, such as an ACD, a control, or the quality goal a quality requirement refines.
    items: {type: string}
    uniqueItems: true
  elements:
    type: array
    title: Elements
    description: The parts of the solution model it's allocated to, the elements, deployment nodes or workflow steps that are to meet it, as element/<fqn>, deployment/<fqn> or workflow/<fqn>. A part the model doesn't have yet goes in elements-pending.
    items: {type: string}
    uniqueItems: true
  satisfies:
    type: array
    title: Satisfies
    description: The design elements it drives, in free text.
    items: {type: string}
  verified-by:
    type: array
    title: Verified by
    description: The tests or checks that verify it, in free text, until they have a kind of their own.
    items: {type: string}
  verification-method:
    type: string
    title: Verification method
    enum: [inspection, analysis, demonstration, test]
  verification-status:
    type: string
    title: Verification status
    enum: [not-started, in-progress, passed, failed]
    default: not-started
  acceptance-criteria-ref:
    type: string
    title: Acceptance criteria
    description: Where the acceptance criteria are. body means in the Acceptance criteria section.
    default: body
  release:
    type: string
    title: Release
    description: The release or iteration it's planned for.
  component:
    type: string
    title: Component
    description: The component that implements it, if known.
  tags:
    type: array
    title: Tags
    items: {type: string}
    uniqueItems: true
  compliance:
    type: array
    title: Compliance
    description: The standards or regulations it supports, each a framework and a control.
    items:
      type: object
      properties:
        framework: {type: string}
        control: {type: string}
      required: [framework, control]
      additionalProperties: false
  statement:
    type: string
    title: Statement
    description: One shall-statement, testable and unambiguous.
    body: Statement
    empty-text: _None._
  rationale:
    type: string
    title: Rationale
    description: Why the requirement exists.
    body: Rationale
    empty-text: _None._
  acceptance-criteria:
    type: string
    title: Acceptance criteria
    description: Testable conditions, as a checklist.
    body: Acceptance criteria
    empty-text: _None._
  assumptions:
    type: string
    title: Assumptions and constraints
    description: The assumptions it rests on, in prose. Record ACDs separately.
    body: Assumptions and constraints
    empty-text: _None._
  open-questions:
    type: string
    title: Open questions
    description: Questions still to answer, each with its owner and status.
    body: Open questions
    empty-text: _None._

links:
  stakeholders:
    targets: [stakeholder]
    placeholders: true
  parents:
    targets: [requirement, goal]
  related:
    targets: any
  elements:
    relationship: allocated-to
    targets: [element, deployment, workflow]
    placeholders: true

lifecycle:
  starting-status: draft
  create-statuses: [proposed, approved, implemented, verified, deferred, rejected, obsolete]
  categories:
    draft: proposed
    proposed: proposed
    deferred: proposed
    approved: active
    implemented: active
    verified: done
    rejected: retired
    obsolete: retired
```
