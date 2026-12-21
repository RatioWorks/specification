# Requests between plugins

A plugin that needs an artefact in another domain doesn't write it. It writes a **request** to `working/`, and the domain's owner turns the request into an artefact, with a person confirming. This applies to every plugin in the family, and to people and other AI sessions too.

## The exchange directory

- `working/` at the root (`$CLAUDE_PROJECT_DIR`) is where the family exchanges informal and draft input. It's like a Unix `tmp`, but less disposable: a file can carry work across sessions until it's done.
- **Requests** go in `working/<domain>/`, where `<domain>` is the kind name, singular or plural: `working/risks/`, `working/adr/`, `working/technical-debt/`. A handler accepts both forms.
- **Private state** goes in `working/<plugin>/`. No other plugin reads or writes it. Plugin names never clash with kind names ([register.md](../register.md#plugin-names)).
- Whether `working/` is committed is the project's choice.

## A request file

**A request is free content plus a fixed header.** The requester needs only general knowledge of the domain. It doesn't need to know the owner's format, or which skill, if any, handles the domain.

```markdown
---
raised-for:
  - control/CTL-0031
project-id: 7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13
status: open
completed-artefact: null
declined-by: null
declined-reason: null
title: Data held in Sweden during failover
requested-by: cerberus v0.3.0
created: 2026-11-30
---

The failover region for the reporting database is Sweden Central. Control
CTL-0031 (data residency) requires Australian residency, so this is a gap.
Please record a risk for it…
```

### The fixed header

The header is the request's location plus these front-matter fields. Its schema is [schemas/request-header.schema.json](../schemas/request-header.schema.json), and a header that doesn't match it is reported (`invalid-request`).

| Field | Required | Meaning |
| -- | -- | -- |
| *(location)* | **yes** | `working/<domain>/`. The location says which domain the request is for |
| `raised-for` | **yes** | The formal artefacts that led to the request, as qualified references (`control/CTL-0031`). It may be an empty list when a person raises a request with no artefact behind it, but then the request can't be closed by query |
| `project-id` | **yes** | The project's ID, from `.project.yml` |
| `status` | **yes** | `open`, `completed` or `declined` |
| `completed-artefact` | **yes**, `null` until set | The artefact the handler created, as a qualified reference. Set with `completed` |
| `declined-by` | **yes**, `null` until set | Who declined the request. Set with `declined` |
| `declined-reason` | **yes**, `null` until set | Why. Set with `declined` |

Anything else is free: a `title`, `requested-by`, `created`, a `request` field naming the domain, and any body the requester likes. Readers ignore front-matter fields they don't recognise.

- **The body** says why the request was raised and what's wanted, in plain words. A **draft in the owner's shape** is optional, for example a YAML block in the owner's writer fields, taken from its published `_format.md` ([formats.md](formats.md)). The owner treats any draft as a suggestion, not an instruction.
- **The file name** is the requester's choice, and should say who raised it and why: Cerberus uses `cerberus-<CTL-id>-<slug>.md`. A request has no ID of its own, and no `uid`.
- **One request per file.** One request may ask for more than one artefact, if the owner can tell them apart.

## Ownership of a request

- The **requester** writes the file, and may edit it while it's `open` and delete it at any time.
- The **handler** changes only the completion fields: `status`, `completed-artefact`, `declined-by` and `declined-reason`. It never deletes a request.
- **Only the requester deletes a request.** A person can, of course.

## Lifecycle

```
open ──► completed   the handler created the artefact, which cites the raised-for records
    └──► declined    with declined-by and declined-reason
              └──► the requester closes the request and deletes the file
```

1. The requester writes the request, `open`.
2. The handler finds it when it starts (each owner checks `working/` for its own domain), treats it as a draft, and **a person confirms** before anything is written.
3. The handler creates the artefact. **The artefact cites the `raised-for` records, never the request,** in its `source`, which every kind declares ([definitions.md](definitions.md#common-fields)). The handler sets `completed` and `completed-artefact`, or `declined` with who and why.
4. The requester closes it and deletes the file. A requester should close a `completed` request only when the named artefact exists and cites every `raised-for` record, and a `declined` one only when `declined-by` and `declined-reason` are set.

If a handler created the artefact without marking the request, the requester can still find it, because it cites the originating records. At the end, nothing refers to the request: the formal artefacts cite each other directly.

### Back-links

Links are one-way: the new artefact cites its origin, and the inverse is always derived ([definitions.md](definitions.md#link-fields)). A requester doesn't write a back-link into its own artefact when it closes the request: the graph already shows the inverse. It may record, in its own artefact, that a request was declined, by whom and why, so the decision outlives the request file.

## Requests in a graph

A request isn't an artefact, and `raised-for` and `completed-artefact` aren't relationships between artefacts. Requests are transient, and nothing references them.

- **They aren't in the relationship vocabulary,** and they never produce edges between artefacts.
- **A graph may show them as a separate layer** of transient edges: from the request to each `raised-for` artefact, and to its `completed-artefact`. A request has no `uid`, so it's keyed by its file path, relative to the root (`working/risks/cerberus-CTL-0031-data-held-in-sweden.md`).
- **A request in the graph changes nothing about the lifecycle below.** When the file is deleted, its edges go with it.

## Requests for placeholders

A link field may record an artefact that should exist but doesn't yet, as a placeholder: a stakeholder named in a workshop, say, before anyone has written one up ([definitions.md](definitions.md#placeholders)). The owner of the artefact that holds the placeholder may raise a request for it, to the owner of the target kind, with `raised-for` set to the artefact holding the placeholder. When the handler creates the artefact, the owner's check script finds the placeholder that matches its title, and resolves it into a reference.

## How a request reaches its handler

Nothing invokes skills formally. The guarantee is that **each owner checks `working/` for its own domain when it starts**. If no owner is installed, the request waits for a person.

As conveniences only:

- The script that writes a request reports it ("risk request written to `working/risks/…`"). The requesting skill may offer, once, to run a skill whose description covers that domain. It names the domain, never a skill.
- A plugin may ship a start-of-session hook that reports open requests in its own domain.

So each skill's description should name its domain plainly.

## Requests for upstream artefacts

Requirements are upstream of most plugins, so the rule is stricter. A plugin proposes the requirement to the architect in the session, checks the existing requirements for conflicts first, and writes the request only if the architect accepts. It leaves the fields a person owns (author, owner, priority) as `TBC`. `TBC` stays in the draft: the requirement written from it leaves out any that a person hasn't decided yet ([definitions.md](definitions.md#common-fields)). Amending an existing requirement is out of scope: report the conflict, and let the architect handle it.
