---
provenance:
  plugin: needs v0.3.0
  definition: acd@1
  architect: Jane Citizen
  session: 2026-12-02-0930
  source: requirements workshop, 2 Dec 2026
id: ASM-0001
uid: 4690149c-1f36-4a9a-875b-2754faa19fa8
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: acd
created: '2026-12-02'
updated: '2026-12-22'
updated-by:
  plugin: needs
  definition: acd@3
  architect: Jane Citizen
  session: 2026-12-22-1000
title: Bank feeds arrive daily
type: assumption
status: confirmed
author: Jane Citizen
owner: Priya Shah
source: requirements workshop, 2 Dec 2026
impact-severity: high
related:
- requirement/FR-0001
- acd/DEP-0001
validation-status: unvalidated
---

# ASM-0001 — Bank feeds arrive daily

## Description

Each bank sends a statement feed every business day by 6 am.

## Rationale

Treasury receives the feeds today, for cash management.

## Impact if wrong or violated

Reconciliations would run on stale data, and the close would slip.

## Validation

_None._

## Open questions

_None._

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-02 | Created | Jane Citizen |
| 2026-12-03 | Status: draft → confirmed | Jane Citizen |
| 2026-12-18 | Migrated: acd@1 → acd@2 | Jane Citizen |
| 2026-12-22 | Migrated: acd@2 → acd@3 | Jane Citizen |
