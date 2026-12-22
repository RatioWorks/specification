---
provenance:
  plugin: whiskey-tango v0.3.0
  definition: risk@1
  architect: Jane Citizen
  session: 2026-12-04-1000
  source: risk workshop, 4 Dec 2026
id: TECH-0001
uid: fcf2aa99-bdd5-4aba-b9a3-39b0608dd058
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: risk
created: '2026-12-04'
updated: '2026-12-22'
updated-by:
  plugin: whiskey-tango
  definition: risk@3
  architect: Jane Citizen
  session: 2026-12-22-1000
schemes:
  risk: generic-5x5@1
title: A bank feed outage delays the close
category: TECH
status: open
author: Jane Citizen
owner: Priya Shah
source: risk workshop, 4 Dec 2026
treatment: reduce
review-date: '2027-03-04'
requirements:
- requirement/FR-0001
related:
- acd/ASM-0001
- acd/DEP-0001
likelihood: 3
impact: 4
confidence: medium
rating: high
tier: 4
residual-likelihood: 2
residual-control-effectiveness: 3
residual-rating: medium
residual-tier: 2
---

# TECH-0001 — A bank feed outage delays the close

## Description

If Treasury's feed service is down on a close day, bank reconciliations can't run, and the close slips by a day or more.

## Treatment plan

Agree a fallback with Treasury: statements uploaded by hand when the feed is late.

## Residual risk

With the fallback, a late feed costs hours, not days.

## Triggers and indicators

No feed by 6 am on a close day.

## Assumptions

_None._

## Open questions

_None._

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-04 | Created | Priya Shah |
| 2026-12-18 | Migrated: risk@1 → risk@2 | Jane Citizen |
| 2026-12-22 | Migrated: risk@2 → risk@3 | Jane Citizen |
