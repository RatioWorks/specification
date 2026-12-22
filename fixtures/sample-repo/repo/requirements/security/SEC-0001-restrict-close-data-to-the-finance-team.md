---
provenance:
  plugin: needs v0.3.0
  definition: requirement@1
  architect: Jane Citizen
  session: 2026-12-02-0930
  source: requirements workshop, 2 Dec 2026
id: SEC-0001
uid: 8eb61581-be3c-46f3-8360-c2a1697914c6
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: requirement
created: '2026-12-02'
updated: '2026-12-22'
updated-by:
  plugin: needs
  definition: requirement@3
  architect: Jane Citizen
  session: 2026-12-22-1000
title: Restrict close data to the finance team
type: security
status: verified
author: Jane Citizen
owner: Sam Lee
stakeholders:
- stakeholder/STK-0003
stakeholders-pending:
- Internal audit manager
priority: must
source: requirements workshop, 2 Dec 2026
parents:
- goal/GOAL-0003
related:
- quality-goal/QG-0001
- 4d2f6b1e-8a3c-4f5e-9b7d-1c0e2a3f4b5d/requirement/SEC-0004
verification-method: test
verification-status: passed
---

# SEC-0001 — Restrict close data to the finance team

## Statement

Only members of the finance team can see reconciliations, journals and close reports.

## Rationale

The close handles unreleased financial results. The group security baseline requires it of every financial system.

## Acceptance criteria

A user outside the finance group is refused, and the attempt is logged.

## Assumptions and constraints

_None._

## Open questions

_None._

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-02 | Created | Jane Citizen |
| 2026-12-03 | Status: draft → approved | Sam Lee |
| 2026-12-04 | Status: approved → verified | Sam Lee |
| 2026-12-18 | Migrated: requirement@1 → requirement@2 | Jane Citizen |
| 2026-12-22 | Migrated: requirement@2 → requirement@3 | Jane Citizen |
