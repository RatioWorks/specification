---
provenance:
  plugin: eero
  writer: robinson 0.1.0
  definition: architecture-view@3
  architect: Jane Citizen
  session: 2026-12-22-1100
  source: close process walkthrough, 22 Dec 2026
id: RTV-0001
uid: 3b8c2f6e-5d1a-4e7b-9c40-2a6f1e8d7b53
project-id: b3a91c4e-6f2d-4e8a-9c57-0d1e4f7a2b68
kind: architecture-view
created: '2026-12-22'
title: Daily bank reconciliation
type: runtime
status: proposed
author: Jane Citizen
diagrams:
- view: daily-reconciliation
---

# RTV-0001 — Daily bank reconciliation

## Overview

Each bank account's reconciliation on a close day, from the bank feed arriving to the account being reconciled. The reconciliation engine matches the feed's transactions to the ledger, and the financial controller reviews whatever it can't match.

The workflow crosses the close platform and the controller, so no one element contains it, and the view has no scope.

## Motivation

Matching runs unattended so that the close no longer waits on manual reconciliations (requirement/FR-0001). Only unmatched items reach a person.

## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-22 | Created | Jane Citizen |
