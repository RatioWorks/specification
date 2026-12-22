---
provenance:
  plugin: chesterton v0.3.0
  definition: adr@1
  architect: Jane Citizen
  session: 2026-12-04-1500
  source: audit planning, 4 Dec 2026
id: ADR-0003
uid: c525651f-20f3-465b-bc2c-2fcd9c91a018
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: adr
created: '2026-12-04'
updated: '2026-12-22'
updated-by:
  plugin: chesterton
  definition: adr@3
  architect: Jane Citizen
  session: 2026-12-22-1000
title: Keep close evidence for seven years
status: proposed
author: Jane Citizen
owner: Sam Lee
source: audit planning, 4 Dec 2026
related:
- requirement/SEC-0001
- goal/GOAL-0003
elements:
- deployment/prod.evidence
---

# ADR-0003 — Keep close evidence for seven years

## Context and Problem Statement

Auditors ask for close evidence from earlier years. How long should the platform keep it?

## Decision Drivers

_None._

## Considered Options

- Keep it for seven years
- Keep it for the current and previous year

## Decision Outcome

Proposed: keep it for seven years, the statutory period for financial records.

## Pros and Cons of the Options

_None._

## More Information

_None._

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-04 | Created | Jane Citizen |
| 2026-12-17 | Updated: elements | Jane Citizen |
| 2026-12-22 | Migrated: adr@2 → adr@3 | Jane Citizen |
