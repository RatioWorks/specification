---
provenance:
  plugin: needs v0.3.0
  definition: requirement@1
  architect: Jane Citizen
  session: 2026-12-02-0930
  source: requirements workshop, 2 Dec 2026
id: FR-0001
uid: f0607721-bdfe-4798-8018-8ec8f97d7c4f
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: requirement
created: '2026-12-02'
updated: '2026-12-22'
updated-by:
  plugin: needs
  definition: requirement@3
  architect: Jane Citizen
  session: 2026-12-22-1000
title: Reconcile bank accounts automatically
type: functional
status: approved
author: Jane Citizen
owner: Priya Shah
stakeholders:
- stakeholder/STK-0002
priority: must
source: requirements workshop, 2 Dec 2026
parents:
- goal/GOAL-0001
related:
- acd/ASM-0001
elements:
- element/close.reconciler
- workflow/daily-reconciliation.Activity_Match
verification-method: test
---

# FR-0001 — Reconcile bank accounts automatically

## Statement

The platform reconciles each bank account against the general ledger every day of the close, and lists every unmatched item.

## Rationale

Manual bank reconciliations take three of the eight days of the close.

## Acceptance criteria

- Every account is reconciled by 9 am on each close day.
- Each unmatched item shows its amount, date and the ledger it's missing from.

## Assumptions and constraints

Bank feeds arrive daily (acd/ASM-0001).

## Open questions

_None._

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-02 | Created | Jane Citizen |
| 2026-12-03 | Status: draft → approved | Sam Lee |
| 2026-12-17 | Updated: elements | Jane Citizen |
| 2026-12-22 | Updated: elements | Jane Citizen |
