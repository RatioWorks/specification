---
provenance:
  plugin: needs v0.3.0
  definition: requirement@1
  architect: Jane Citizen
  session: 2026-12-02-0930
  source: requirements workshop, 2 Dec 2026
id: FR-0002
uid: 5bf430c5-a2e8-4452-b63e-9352f3bc9267
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: requirement
created: '2026-12-02'
updated: '2026-12-17'
updated-by:
  plugin: needs v0.3.0
  definition: requirement@2
  architect: Jane Citizen
  session: 2026-12-17-1000
title: Rerun a failed reconciliation alone
type: functional
status: draft
author: Jane Citizen
owner: Priya Shah
priority: should
source: requirements workshop, 2 Dec 2026
parents:
- requirement/FR-0001
related:
- quality-goal/QG-0002
elements:
- element/close.reconciler
verification-method: demonstration
---

# FR-0002 — Rerun a failed reconciliation alone

## Statement

The controller can rerun one failed reconciliation without rerunning the steps before it.

## Rationale

_None._

## Acceptance criteria

_None._

## Assumptions and constraints

_None._

## Open questions

- Does a rerun need a second person's approval?

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-02 | Created | Jane Citizen |
| 2026-12-17 | Linked: elements element/close.reconciler | Jane Citizen |
