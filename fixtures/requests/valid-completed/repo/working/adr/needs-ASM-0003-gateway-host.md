---
raised-for:
  - acd/ASM-0003
  - requirement/RR-0002
project-id: 7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13
status: completed
completed-artefact: adr/ADR-0004
declined-by: null
declined-reason: null
title: Where the data gateway is hosted
requested-by: needs v0.2.0
created: '2026-11-28'
---

ASM-0003 assumes the gateway runs on a managed VM, but RR-0002 needs it to
survive a host failure. Which hosting option is chosen, and why?

```yaml
# An optional draft in Chesterton's shape, from architecture-decisions/_format.md
title: Data gateway host
options: [Managed VM, Personal workstation, Container instance]
```

A completed request: the handler set `status` and `completed-artefact`, and
ADR-0004 cites both records in `raised-for`. The requester deletes the file.
