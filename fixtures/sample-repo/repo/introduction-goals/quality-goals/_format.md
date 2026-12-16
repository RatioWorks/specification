---
derived: true
kind: quality-goal
owner: sullivan
definition: quality-goal@2
---

# Format: Quality goal

A quality goal is one of the top three to five quality goals for the architecture: the qualities that matter most to the major stakeholders, and that drive fundamental design decisions (arc42 §1.2). They're architecture goals, not project goals: "delivered by June" is a goal, and "a new office is onboarded in under a day" is a quality goal. Each is a concrete scenario, never a bare word like "fast" or "secure". The complete quality requirements refine these (related: [quality-goal/QG-0001]). A person confirms the priority and the status.

```yaml
kind: quality-goal
version: 2
owner: sullivan
label: Quality goal
label-plural: Quality goals
description: >-
  A quality goal is one of the top three to five quality goals for the
  architecture: the qualities that matter most to the major stakeholders, and
  that drive fundamental design decisions (arc42 §1.2). They're architecture
  goals, not project goals: "delivered by June" is a goal, and "a new office is
  onboarded in under a day" is a quality goal. Each is a concrete scenario,
  never a bare word like "fast" or "secure". The complete quality requirements
  refine these (related: [quality-goal/QG-0001]). A person confirms the
  priority and the status.

codes: [QG]
summary-fields: [quality, priority, status]

required: [title, status]
expected:
  proposed: [quality, scenario, source]
  active: [priority]
fields:
  title:
    type: string
    title: Title
    description: A short name for the quality goal.
  quality:
    type: string
    title: Quality
    description: The quality characteristic, from ISO/IEC 25010:2023.
    enum: [functional-suitability, performance-efficiency, compatibility, interaction-capability, reliability, security, maintainability, flexibility, safety]
    labels:
      functional-suitability: Functional suitability
      performance-efficiency: Performance efficiency
      compatibility: Compatibility
      interaction-capability: Interaction capability
      reliability: Reliability
      security: Security
      maintainability: Maintainability
      flexibility: Flexibility
      safety: Safety
  priority:
    type: integer
    title: Priority
    description: Its rank among the quality goals, 1 the highest. arc42 asks for the top three, five at most.
    minimum: 1
    maximum: 5
    manual-review: true
  source:
    type: string
    title: Source
    description: Where it came from, such as a workshop, a document, or the conversation it was stated in.
  stakeholders:
    type: array
    title: Stakeholders
    description: The stakeholders it matters to. Roles not yet recorded go in stakeholders-pending.
    items: {type: string}
    uniqueItems: true
  related:
    type: array
    title: Related
    description: Related artefacts of any kind.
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
    enum: [draft, agreed, dropped]
    manual-review: true
  open-questions:
    type: array
    title: Open questions
    items: {type: string}
  scenario:
    type: string
    title: Scenario
    description: A concrete scenario. In a stated situation, the system responds in a way you can measure.
    body: Scenario
  motivation:
    type: string
    title: Motivation
    description: Why it matters, and to whom.
    body: Motivation
  notes:
    type: string
    title: Notes
    description: Anything else worth keeping, in prose.
    body: Notes

links:
  stakeholders:
    targets: [stakeholder]
    placeholders: true
  related:
    targets: any

lifecycle:
  starting-status: draft
  create-statuses: [agreed, dropped]
  categories:
    draft: proposed
    agreed: active
    dropped: retired
```
