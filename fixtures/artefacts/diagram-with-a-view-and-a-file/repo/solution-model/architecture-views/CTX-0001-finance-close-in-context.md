---
provenance:
  plugin: eero v0.1.0
  definition: architecture-view@1
  architect: Jane Citizen
  session: 2026-12-17-1000
  source: architecture review, 17 Dec 2026
id: CTX-0001
uid: d6ad4a9d-ee3c-4aa2-b293-5f7e9c5a9fbc
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: architecture-view
created: '2026-12-17'
title: Finance close in context
type: context
status: accepted
author: Jane Citizen
diagrams:
- view: context
  file: CTX-0001-context.png
scope: element/close
level: 1
related:
- adr/ADR-0001
---

# CTX-0001 — Finance close in context

## Overview

The close platform and the people and systems around it. The financial controller runs the close in the platform, the treasury's bank feed service sends a feed of each account every day, and the general ledger holds the balances each account is reconciled against.

The diagram leaves out the auditors, who receive evidence by export, not through the platform.

## Motivation

The platform runs on a managed VM (adr/ADR-0001), which the context diagram leaves to the deployment view. Bank feeds are the close's only external input (acd/ASM-0001).

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-17 | Created | Jane Citizen |
