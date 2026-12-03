---
derived: true
kind: quality-goal
owner: sullivan
plugin-version: 0.1.0
---

# Format: quality-goal

Published by Sullivan for the quality goals in this directory. It's generated and refreshed on every write, so don't edit it: it always matches the installed plugin.

A quality goal is one of the top three to five quality goals for the architecture: the qualities that matter most to the major stakeholders, and that drive fundamental design decisions (arc42 §1.2). They're architecture goals, not project goals: "delivered by June" is a goal, "a new office is onboarded in under a day" is a quality goal. Each is a concrete scenario, never a bare word like "fast" or "secure". The complete quality requirements belong in §10, and refine these (`related: [quality-goal/QG-0001]`).

**Asking for one.** Sullivan writes quality goals with `/sullivan:intent`. To ask for one, write a request in `working/quality-goals/` with the fixed header (`raised-for`, `project-id`, `status: open` and the completion fields), and say in plain words what's needed. A draft in the fields below is welcome but optional: the architect confirms it before anything is written. Fields marked `person: true` are always confirmed with a person.

## Fields

Short fields are in the front matter. Prose fields are in the body, each under its own heading. Never supply the `generated` fields: the writer writes them.

```yaml
kind: quality-goal
codes:
  QG: quality-goal
filename: <ID>-<slug>.md
title-field: title
fields:
- name: title
  required: true
  in: front-matter
  description: A short name for the quality goal.
- name: quality
  required: true
  values:
  - functional-suitability
  - performance-efficiency
  - compatibility
  - interaction-capability
  - reliability
  - security
  - maintainability
  - flexibility
  - safety
  in: front-matter
  description: The quality characteristic (ISO/IEC 25010:2023).
- name: priority
  required: true
  in: front-matter
  description: Rank among the quality goals, 1 the highest. arc42 asks for the top three, five at most.
  person: true
- name: scenario
  required: true
  in: 'body: ## Scenario'
  description: 'A concrete scenario: in a stated situation, the system responds in a way you can measure.'
- name: motivation
  required: false
  in: 'body: ## Motivation'
  description: Why it matters, and to whom.
- name: source
  required: true
  in: front-matter
  description: 'Where it came from: a workshop, a document, or the conversation it was stated in.'
- name: stakeholders
  required: false
  in: front-matter
  description: References to the stakeholders it matters to (stakeholder/STK-0001).
- name: related
  required: false
  in: front-matter
  description: References to related artefacts, qualified across kinds (requirement/FR-0003, adr/ADR-0002).
- name: tags
  required: false
  in: front-matter
  description: A list of free tags.
- name: status
  required: false
  values:
  - draft
  - agreed
  - dropped
  in: front-matter
  description: Lifecycle state. New items start as draft.
  person: true
- name: open_questions
  required: false
  in: front-matter
  description: A list of questions still to answer.
- name: notes
  required: false
  in: 'body: ## Notes'
  description: Anything else worth keeping, in prose.
link-fields:
- stakeholders
- related
statuses:
- draft
- agreed
- dropped
starting-status: draft
generated:
- id
- uid
- project-id
- kind
- created
- updated
```
