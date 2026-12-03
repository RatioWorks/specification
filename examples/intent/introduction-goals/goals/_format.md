---
derived: true
kind: goal
owner: sullivan
plugin-version: 0.1.0
---

# Format: goal

Published by Sullivan for the goals in this directory. It's generated and refreshed on every write, so don't edit it: it always matches the installed plugin.

A goal states why the project exists: a business objective, short enough that every stakeholder can understand it. Sullivan writes goals as PAM (req42): the **purpose**, the **advantage** it brings, and the **metric** that shows it's achieved. Keep to the few that matter, typically three to five. Requirements and design decisions can cite a goal as their reason (`parents: [goal/GOAL-0001]`).

**Asking for one.** Sullivan writes goals with `/sullivan:intent`. To ask for one, write a request in `working/goals/` with the fixed header (`raised-for`, `project-id`, `status: open` and the completion fields), and say in plain words what's needed. A draft in the fields below is welcome but optional: the architect confirms it before anything is written. Fields marked `person: true` are always confirmed with a person.

## Fields

Short fields are in the front matter. Prose fields are in the body, each under its own heading. Never supply the `generated` fields: the writer writes them.

```yaml
kind: goal
codes:
  GOAL: goal
filename: <ID>-<slug>.md
title-field: title
fields:
- name: title
  required: true
  in: front-matter
  description: A short name for the goal.
- name: purpose
  required: true
  in: 'body: ## Purpose'
  description: What the project sets out to achieve, in a sentence or two.
- name: advantage
  required: true
  in: 'body: ## Advantage'
  description: 'Who benefits, and how: the value the goal delivers.'
- name: metric
  required: true
  in: 'body: ## Metric'
  description: 'How you''ll know it''s achieved: measurable, with a target and, where possible, a date.'
- name: priority
  required: false
  in: front-matter
  description: Rank among the goals, 1 the highest.
  person: true
- name: owner
  required: false
  in: front-matter
  description: Who is accountable for the goal.
  person: true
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
  - achieved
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
- achieved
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
