---
derived: true
kind: stakeholder
owner: sullivan
definition: stakeholder@2
---

# Format: Stakeholder

A stakeholder is a role with an interest in the project: someone who should know the architecture, must be convinced by it, works with it, or decides about it (arc42 §1.3), and a source of requirements (req42). Record the role before the person, because requirements come from roles and people change. Goals, quality goals and requirements can cite a stakeholder (stakeholders: [stakeholder/STK-0001]). A person confirms who holds the role, their influence and interest, and the status.

```yaml
kind: stakeholder
version: 2
owner: sullivan
label: Stakeholder
label-plural: Stakeholders
description: >-
  A stakeholder is a role with an interest in the project: someone who should
  know the architecture, must be convinced by it, works with it, or decides
  about it (arc42 §1.3), and a source of requirements (req42). Record the role
  before the person, because requirements come from roles and people change.
  Goals, quality goals and requirements can cite a stakeholder
  (stakeholders: [stakeholder/STK-0001]). A person confirms who holds the role,
  their influence and interest, and the status.

codes: [STK]
title-field: role
summary-fields: [person, influence, interest]

required: [role, status]
expected:
  active: [topic, influence, source, expectations]
fields:
  role:
    type: string
    title: Role
    description: The role, first. Requirements come from a role, and the person in it can change.
  person:
    type: string
    title: Person
    description: Who holds the role now, if known.
    manual-review: true
  topic:
    type: string
    title: Topic
    description: What they contribute to, or care about, in the project.
  influence:
    type: string
    title: Influence
    description: How much they can shape the project, or block it.
    enum: [high, medium, low]
    labels: {high: High, medium: Medium, low: Low}
    manual-review: true
  interest:
    type: string
    title: Interest
    description: How much the outcome affects them.
    enum: [high, medium, low]
    labels: {high: High, medium: Medium, low: Low}
    manual-review: true
  contact:
    type: string
    title: Contact
    description: How to reach them. Leave it out if it would be hard to keep current.
  source:
    type: string
    title: Source
    description: Where it came from, such as a workshop, a document, or the conversation it was stated in.
  related:
    type: array
    title: Related
    description: Related artefacts of any kind.
    items: {type: string}
    uniqueItems: true
  elements:
    type: array
    title: Elements
    description: The actors in the solution model that stand for the stakeholder, as element/<fqn>. An actor the model doesn't have yet goes in elements-pending.
    items: {type: string}
    uniqueItems: true
  tags:
    type: array
    title: Tags
    items: {type: string}
    uniqueItems: true
  status:
    type: string
    title: Status
    enum: [active, inactive]
    manual-review: true
  open-questions:
    type: array
    title: Open questions
    items: {type: string}
  expectations:
    type: string
    title: Expectations
    description: What they expect of the architecture and its documentation.
    body: Expectations
  notes:
    type: string
    title: Notes
    description: Anything else worth keeping, in prose.
    body: Notes

links:
  related:
    targets: any
  elements:
    relationship: represented-by
    targets: [element]
    placeholders: true

lifecycle:
  starting-status: active
  create-statuses: [inactive]
  categories:
    active: active
    inactive: retired
```
