---
provenance:
  plugin: chesterton v0.3.0
  definition: adr@1
  architect: Jane Citizen
  session: 2026-12-03-1100
  source: design review, 3 Dec 2026
id: ADR-0002
uid: 3e2d34fb-c802-49c9-9213-58294f7b8e5b
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: adr
created: '2026-12-03'
updated: '2026-12-22'
updated-by:
  plugin: chesterton
  definition: adr@3
  architect: Jane Citizen
  session: 2026-12-22-1000
title: Use a managed SaaS close platform
status: accepted
supersedes:
- adr/ADR-0001
author: Jane Citizen
owner: Sam Lee
decision-makers:
- Sam Lee
consulted:
- Priya Shah
- Head of IT security
source: design review, 3 Dec 2026
related:
- requirement/FR-0002
- goal/GOAL-0002
---

# ADR-0002 — Use a managed SaaS close platform

## Context and Problem Statement

ADR-0001 chose a managed VM. A failed VM would stop the close, and the team can't rerun a step on its own (QG-0002).

## Decision Drivers

- A failed step can be rerun without starting over.
- No servers for the finance team to look after.

## Considered Options

- Managed VM
- Managed SaaS service

## Decision Outcome

Chosen option: managed SaaS service, because it reruns failed steps and needs no servers.

### Consequences

- Good: the provider runs and patches the platform.
- Bad: the close depends on the provider's availability.

## Pros and Cons of the Options

_None._

## More Information

_None._

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-03 | Created | Sam Lee |
| 2026-12-18 | Migrated: adr@1 → adr@2 | Jane Citizen |
| 2026-12-22 | Migrated: adr@2 → adr@3 | Jane Citizen |
