---
provenance:
  plugin: chesterton v0.3.0
  definition: adr@1
  architect: Jane Citizen
  session: 2026-12-02-0930
  source: requirements workshop, 2 Dec 2026
id: ADR-0001
uid: e13112e6-87e8-408d-a0ca-2d43f9053dd0
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: adr
created: '2026-12-02'
updated: '2026-12-22'
updated-by:
  plugin: chesterton
  definition: adr@3
  architect: Jane Citizen
  session: 2026-12-22-1000
title: Host the close platform on a managed VM
status: superseded
author: Jane Citizen
owner: Sam Lee
decision-makers:
- Sam Lee
source: requirements workshop, 2 Dec 2026
---

# ADR-0001 — Host the close platform on a managed VM

## Context and Problem Statement

The close platform needs somewhere to run. IT already runs managed VMs.

## Decision Drivers

_None._

## Considered Options

- Managed VM
- Managed SaaS service

## Decision Outcome

Chosen option: managed VM, because IT already supports it.

## Pros and Cons of the Options

_None._

## More Information

_None._

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-02 | Created | Sam Lee |
| 2026-12-03 | Status: accepted → superseded | Sam Lee |
| 2026-12-18 | Migrated: adr@1 → adr@2 | Jane Citizen |
| 2026-12-22 | Migrated: adr@2 → adr@3 | Jane Citizen |
