---
provenance:
  plugin: cerberus v0.4.0
  definition: control@1
  architect: Jane Citizen
  session: 2026-12-03-1500
  source: solution facts, 3 Dec 2026
id: CTL-0001
uid: 7fbd4904-09f4-43d5-97bb-105e40312502
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: control
created: '2026-12-03'
updated: '2026-12-22'
updated-by:
  plugin: cerberus
  definition: control@4
  architect: Jane Citizen
  session: 2026-12-22-1000
title: AUT-1 Single sign-on
domain: Authentication
catalogue:
  control: aut-1
  version: '2026.1'
applicability: applies
applies-because:
- The platform has interactive users
status: confirmed
implementation-status: implemented
responsibility: provider
met-by: The SaaS provider's sign-on, federated with the corporate identity provider (adr/ADR-0002)
confidence: stated
addressed-by:
- adr/ADR-0002
- risk/SEC-0001
---

# CTL-0001 — AUT-1 Single sign-on

## Requirement

Users sign in through the organisation's identity provider, with multi-factor authentication.

## Response

The platform federates with the corporate identity provider, which enforces multi-factor authentication.

## Evidence

The provider's SSO configuration guide, and the identity team's federation record.

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-03 | Created | Jane Citizen |
| 2026-12-04 | Updated: implementation-status, responsibility, met-by, confidence, addressed-by | Jane Citizen |
| 2026-12-04 | Status: draft → confirmed | Jane Citizen |
| 2026-12-18 | Migrated: control@1 → control@2 | Jane Citizen |
| 2026-12-22 | Migrated: control@2 → control@3 | Jane Citizen |
| 2026-12-22 | Migrated: control@3 → control@4 | Jane Citizen |
