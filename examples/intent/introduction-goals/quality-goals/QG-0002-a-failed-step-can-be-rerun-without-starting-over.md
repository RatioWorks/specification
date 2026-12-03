---
provenance:
  plugin: sullivan v0.1.0
  session: example
  source: kick-off workshop, 1 Dec 2026
id: QG-0002
uid: effeb64d-1fca-440e-880b-bff6f9f07385
project-id: 7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13
kind: quality-goal
title: A failed step can be rerun without starting over
quality: reliability
priority: 2
source: kick-off workshop, 1 Dec 2026
stakeholders:
- stakeholder/STK-0002
status: draft
created: '2026-12-01'
updated: '2026-12-01'
---

# QG-0002: A failed step can be rerun without starting over

## Scenario

A reconciliation step fails halfway through the close; the controller reruns that step alone and the close continues within 30 minutes.
