---
provenance:
  plugin: sullivan v0.2.0
  definition: quality-goal@1
  architect: Jane Citizen
  session: 2026-12-01-1000
  source: kick-off workshop, 1 Dec 2026
id: QG-0002
uid: c1ad9eb1-682a-40ee-8ff2-bb968887b5b2
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: quality-goal
created: '2026-12-01'
updated: '2026-12-03'
updated-by:
  plugin: sullivan
  definition: quality-goal@1
  architect: Jane Citizen
  session: 2026-12-03-1400
title: A failed step can be rerun without starting over
quality: reliability
priority: 2
source: kick-off workshop, 1 Dec 2026
stakeholders:
- stakeholder/STK-0002
status: agreed
---

# QG-0002 — A failed step can be rerun without starting over

## Scenario

A reconciliation step fails halfway through the close. The controller reruns that step alone, and the close continues within 30 minutes.
