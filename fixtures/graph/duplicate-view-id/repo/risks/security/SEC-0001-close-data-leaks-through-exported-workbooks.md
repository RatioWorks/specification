---
provenance:
  plugin: whiskey-tango v0.3.0
  definition: risk@1
  architect: Jane Citizen
  session: 2026-12-04-1000
  source: request from Cerberus, for control/CTL-0001
id: SEC-0001
uid: 1716206e-f20b-43fd-be11-52079bcd63e5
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
title: Close data leaks through exported workbooks
category: SEC
status: mitigated
author: Jane Citizen
owner: Sam Lee
source: request from Cerberus, for control/CTL-0001
treatment: reduce
review-date: '2027-03-04'
requirements:
- requirement/SEC-0001
related:
- control/CTL-0001
likelihood: 2
impact: 5
confidence: high
rating: high
tier: 4
---

# SEC-0001 — Close data leaks through exported workbooks

## Description

Users export reconciliations to spreadsheets and share them outside the finance team.

## Treatment plan

Turn off export for users outside the finance group, and watermark every export.

## Residual risk

_None._

## Triggers and indicators

_None._

## Assumptions

_None._

## Open questions

_None._

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-04 | Created | Jane Citizen |
| 2026-12-04 | Status: open → mitigated | Sam Lee |
| 2026-12-18 | Migrated: risk@1 → risk@2 | Jane Citizen |
| 2026-12-22 | Migrated: risk@2 → risk@3 | Jane Citizen |
