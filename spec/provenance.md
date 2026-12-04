# Provenance

Every artefact records who created it, with what, and under which version of its kind's definition. It also records the last write. Git holds the full history.

## The provenance block

```yaml
provenance:
  plugin: sullivan v0.1.0     # the owning plugin; for a write by another writer, its name only
  writer: workbench 0.1.0     # only when a writer other than the owning plugin wrote the file
  definition: goal@1          # the kind's definition version the write was checked against
  architect: Brett Gullan
  session: 2026-12-03-1415
  source: kick-off workshop
  agent: claude-opus-5-5      # optional: a model drafted the content
```

| Key | Required | Meaning |
| -- | -- | -- |
| `plugin` | **yes** | The plugin that owns the kind, as one string: its name, a space, and its version (`needs v0.2.0`). When a writer other than the owner wrote the file, the owner's name alone (`needs`) |
| `writer` | only for another writer | The writer that wrote the file, when it isn't the owning plugin: its name and version (`workbench 0.1.0`) |
| `definition` | **yes** | The kind's definition and version the write was checked against: `<kind>@<n>` (`requirement@1`) |
| `architect` | should | The architect the work was done with |
| `session` | should | The session the work was done in |
| `source` | should | Where the content came from: a workshop, a document, a conversation, or `derived from <project-id>/<kind>/<id>` for a copy |
| `agent` | may | The model that drafted the content, when one did |

- **No `writer` means the owning plugin wrote the file.** Every file written before `writer` existed keeps its meaning.
- **`architect`, `session` and `source` are common keys,** with the same meaning in every kind. An owner may add keys of its own, such as Cerberus's `skill`. Readers ignore keys they don't recognise.
- **Provenance records creation, and never changes.** No operation edits it after `create`, and `copy` makes a fresh one.
- **Provenance doesn't record a specification version.** The definition version is enough: it says which rules the artefact was written under.

## `updated` and `updated-by`

Every write after the first records itself beside the provenance:

```yaml
updated: '2026-12-05'
updated-by:
  plugin: needs
  writer: workbench 0.1.0
  definition: requirement@1
  architect: Jane Citizen
  session: 2026-12-05-0930
```

- **`updated`** is the date of the last write, as a quoted ISO date. **`created`** is the date of the first.
- **`updated-by`** has the same keys as `provenance`, with the same meanings, and records the last write only. Each write overwrites it.
- **It's absent until the first update.** If it's missing, the creating write was the last one.
- **`updated-by.definition`** records the definition version that write was checked against. Every update must write it.

## An artefact's version

**An artefact's version is `updated-by.definition` if that's present, and otherwise `provenance.definition`.** It's the version of its kind's definition that the artefact was last checked against, and the one a reader checks it against now.

A reader compares it with the newest version of the definition it knows:

| The artefact's version is | The reader | Issue |
| -- | -- | -- |
| The newest it knows | Checks it, and may write it | — |
| Older | Checks it against its own, older version, which stays valid. Writes to it only after `migrate` | `older-definition` (info) |
| Newer, or a kind it has no definition for | Shows it, but doesn't check it or write it | `newer-definition` (warning) |

Versions, and how an artefact moves from one to the next, are on [versions.md](versions.md).
