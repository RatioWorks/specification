---
derived: true
kind: stakeholder
owner: sullivan
plugin-version: 0.1.0
---

# Format: stakeholder

Published by Sullivan for the stakeholders in this directory. It's generated and refreshed on every write, so don't edit it: it always matches the installed plugin.

A stakeholder is a role with an interest in the project: someone who should know the architecture, must be convinced by it, works with it, or decides about it (arc42 §1.3), and a source of requirements (req42). Record the **role before the person**, because requirements come from roles and people change. Goals, quality goals and requirements can cite a stakeholder (`stakeholders: [stakeholder/STK-0001]`).

**Asking for one.** Sullivan writes stakeholders with `/sullivan:intent`. To ask for one, write a request in `working/stakeholders/` with the fixed header (`raised-for`, `project-id`, `status: open` and the completion fields), and say in plain words what's needed. A draft in the fields below is welcome but optional: the architect confirms it before anything is written. Fields marked `person: true` are always confirmed with a person.

## Fields

Short fields are in the front matter. Prose fields are in the body, each under its own heading. Never supply the `generated` fields: the writer writes them.

```yaml
kind: stakeholder
codes:
  STK: stakeholder
filename: <ID>-<slug>.md
title-field: role
fields:
- name: role
  required: true
  in: front-matter
  description: 'The role, first: requirements come from a role, and the person in it can change.'
- name: person
  required: false
  in: front-matter
  description: Who holds the role now, if known.
  person: true
- name: topic
  required: true
  in: front-matter
  description: What they contribute to, or care about, in the project.
- name: influence
  required: true
  values:
  - high
  - medium
  - low
  in: front-matter
  description: How much they can shape the project or block it.
  person: true
- name: interest
  required: false
  values:
  - high
  - medium
  - low
  in: front-matter
  description: How much the outcome affects them.
  person: true
- name: contact
  required: false
  in: front-matter
  description: How to reach them. Leave it out if it would be hard to keep current.
- name: expectations
  required: true
  in: 'body: ## Expectations'
  description: What they expect of the architecture and its documentation.
- name: source
  required: true
  in: front-matter
  description: 'Where it came from: a workshop, a document, or the conversation it was stated in.'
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
  - active
  - inactive
  in: front-matter
  description: Lifecycle state. New items start as active.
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
- related
statuses:
- active
- inactive
starting-status: active
generated:
- id
- uid
- project-id
- kind
- created
- updated
```
