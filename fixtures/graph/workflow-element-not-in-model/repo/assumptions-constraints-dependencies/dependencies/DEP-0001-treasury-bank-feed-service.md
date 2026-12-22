---
provenance:
  plugin: needs v0.3.0
  definition: acd@1
  architect: Jane Citizen
  session: 2026-12-02-0930
  source: requirements workshop, 2 Dec 2026
id: DEP-0001
uid: f6880776-46cb-4dfd-a141-1964abd082fc
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: acd
created: '2026-12-02'
updated: '2026-12-22'
updated-by:
  plugin: needs
  definition: acd@3
  architect: Jane Citizen
  session: 2026-12-22-1000
title: Treasury's bank feed service
type: dependency
status: draft
author: Jane Citizen
owner: Priya Shah
stakeholders:
- stakeholder/STK-0002
source: requirements workshop, 2 Dec 2026
impact-severity: high
---

# DEP-0001 — Treasury's bank feed service

## Description

The platform takes its bank statements from Treasury's feed service, not from the banks directly.

## Rationale

_None._

## Impact if wrong or violated

Without the service, every bank would need a feed of its own.

## Validation

_None._

## Open questions

- Does Treasury support a second consumer of the feeds?

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-02 | Created | Jane Citizen |
| 2026-12-18 | Migrated: acd@1 → acd@2 | Jane Citizen |
| 2026-12-22 | Migrated: acd@2 → acd@3 | Jane Citizen |
