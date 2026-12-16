---
derived: true
kind: goal
owner: sullivan
definition: goal@2
---

# Format: Goal

A goal states why the project exists: a business objective, short enough that every stakeholder can understand it. Sullivan writes goals as PAM (req42): the purpose, the advantage it brings, and the metric that shows it's achieved. Keep to the few that matter, typically three to five. Requirements and design decisions can cite a goal as their reason (parents: [goal/GOAL-0001]). A person confirms the priority, the owner and the status.

```yaml
kind: goal
version: 2
owner: sullivan
label: Goal
label-plural: Goals
description: >-
  A goal states why the project exists: a business objective, short enough
  that every stakeholder can understand it. Sullivan writes goals as PAM
  (req42): the purpose, the advantage it brings, and the metric that shows it's
  achieved. Keep to the few that matter, typically three to five. Requirements
  and design decisions can cite a goal as their reason
  (parents: [goal/GOAL-0001]). A person confirms the priority, the owner and
  the status.

codes: [GOAL]
summary-fields: [status, priority, owner]

required: [title, status]
expected:
  proposed: [purpose, source]
  active: [advantage, metric]
fields:
  title:
    type: string
    title: Title
    description: A short name for the goal.
  priority:
    type: integer
    title: Priority
    description: Its rank among the goals, 1 the highest.
    minimum: 1
    manual-review: true
  owner:
    type: string
    title: Owner
    description: Who is accountable for the goal.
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
    enum: [draft, agreed, achieved, dropped]
    manual-review: true
  open-questions:
    type: array
    title: Open questions
    items: {type: string}
  purpose:
    type: string
    title: Purpose
    description: What the project sets out to achieve, in a sentence or two.
    body: Purpose
  advantage:
    type: string
    title: Advantage
    description: Who benefits, and how. The value the goal delivers.
    body: Advantage
  metric:
    type: string
    title: Metric
    description: How you'll know it's achieved. Measurable, with a target and, where possible, a date.
    body: Metric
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
  create-statuses: [agreed, achieved, dropped]
  categories:
    draft: proposed
    agreed: active
    achieved: done
    dropped: retired
```
