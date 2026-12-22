# Writer operations

Every writer, Python or TypeScript, owner or not, changes artefacts through the same operations, with the same results: `create`, `update`, `transition`, `link` and `unlink`, `migrate`, `copy`, `attach` and `detach`, and `check`, which writes nothing. The `writer/` fixtures pin them down ([conformance.md](conformance.md)).

A writer that isn't the kind's owner, such as the Workbench, counts as the owner's writer when it conforms to the kind's definition and passes these fixtures.

## The contract every operation shares

1. **Check everything before touching anything.** An operation that fails uses no ID, saves no counter, creates no project file and writes nothing ([identity.md](identity.md#checking-before-using-anything-up)).
2. **One operation changes one artefact file,** with an atomic save, and creates a new file exclusively. An action that touches two artefacts is a sequence of operations, and isn't atomic across them. Chesterton's supersede, for example, is a `link` on the new ADR, then a `transition` on the old one. `attach` and `detach` also change one of the artefact's attachments ([below](#attach)).
3. **A guard against changes made in between.** Every operation on an existing file takes the SHA-256 hash of the bytes it's based on, in lower-case hex, and refuses with `conflict` if the file has changed since.
4. **Every operation has a dry run.** It returns the bytes it would write, its side effects and any issues, and changes nothing.
5. **Inputs that would otherwise vary are passed in:** the clock (`today`), the source of new `uid`s, and the provenance values, including the writer's name and version. A writer must accept them, or no file it writes could be compared with a fixture.
6. **Issues come back as codes** from `issues.yml`, each with its level. Each implementation words its messages its own way.
7. **`manual-review` fields need a confirmation.** An operation that sets one must carry `confirmed-by`, naming the person, and is refused without it (`unconfirmed-field`). In the Workbench, the person editing is the confirmer, and a model's proposal is confirmed when someone accepts it. A plugin asks the architect. A value a default takes from `confirmed-by` (the `person` operation) is confirmed by definition.
8. **Expected fields are reported, never refused.** An operation that writes returns `expected-field` and `overdue-field` for the artefact as it would be written, dry run or not ([definitions.md](definitions.md#expected-fields)). A refused operation returns only its other issues. An agent leaves out what it doesn't know, rather than writing a guess for someone to confirm.

**An operation on an existing artefact** refuses a file that doesn't exist, or that readers don't recognise as an artefact ([repository.md](repository.md#which-files-are-artefacts)) (`missing-artefact`).

**An artefact at an older definition version** is refused by every operation but `migrate` and `check` (`requires-migration`), unless every newer version the writer knows only loosens: then any operation that writes it reaches the newest one ([versions.md](versions.md#a-version-that-only-loosens)). One written before 2.0, with no recorded version, is refused by every operation but `check` (`requires-migration`). One at a newer version, or of a kind the writer has no definition for, is refused by every operation but `check` (`unsupported-definition`) ([versions.md](versions.md)).

## The operations

### `create`

Writes a new artefact of a kind.

- **Checks:** the payload against the definition. The required fields, after defaults are applied (`missing-field`). The starting status, or one in `create-statuses`: any other is refused as a move from nothing (`disallowed-transition`). The gate of the status it's created at (`unmet-gate`). Qualified references, and the kinds each link field allows. Confirmations for `manual-review` fields.
- **Writes:** the envelope, with `writer` in the provenance when the writer isn't the owner ([provenance.md](provenance.md)). Defaults, `author` from `confirmed-by` among them where the definition says so, and stored derived values. Body fields under their headings, and the top heading. The canonical form ([serialisation.md](serialisation.md#level-3-on-create-the-canonical-form)), created exclusively. The first change-log row, if the kind keeps one.
- **Side effects:** the ID counter ([identity.md](identity.md#allocating-an-id)). `_format.md` refreshed ([formats.md](formats.md)). The `plugins` entry in the project file, for the owner only.

### `update`

Changes fields of an existing artefact. Body fields are fields, so `update` covers them too.

- **Checks:** the artefact is at the current definition version, or reaches it by only loosening. No change to identity, `kind`, derived values or the lifecycle field (`immutable-field`). **Only what it changes:** each field it sets is valid (`invalid-field`), and it removes no required field (`missing-field`). It doesn't check the fields it leaves alone, so an incomplete artefact can be repaired one field at a time.
- **Writes:** targeted edits only ([serialisation.md](serialisation.md#level-2-on-update-change-only-whats-changing)). A field set to `null` is removed. Stored derived values are recomputed when their inputs change. The top heading is rewritten when the title changes, if it still matches the form it was generated in. `updated` and `updated-by`. A change-log row.
- A kind with no declared body fields has one implicit body field, holding the whole body except the top heading and the change log. Free text between declared sections isn't editable by any operation.

### `transition`

Moves an artefact's lifecycle field to another status. It's the only operation that changes the lifecycle field ([definitions.md](definitions.md#the-lifecycle)).

- **Checks:** the target status is declared (`undeclared-status`), and the move is allowed from the current one (`disallowed-transition`). The fields the transition requires are [present](definitions.md#what-present-means) (`missing-transition-field`). The fields the target status's gate names are present (`unmet-gate`). The move isn't owner-only, unless the writer is the owner (`owner-only`).
- **Writes:** the lifecycle field, the fields the move needs if it carries them, `updated` and `updated-by`, and a change-log row.

### `link` and `unlink`

Add a reference to a link field, or take one away. A placeholder is added to, or taken from, the field's `-pending` list.

- **Checks:** it's a link field, the reference is qualified, and the target's kind is allowed: for a model reference, that the field names its node, `element`, `deployment` or `workflow` ([solution-model.md](solution-model.md#links-to-the-model)). A missing target is a warning (`broken-reference`), not a refusal. A writer that can't read the binding a model reference's node comes from, because it doesn't implement it, links the reference without looking it up, and says so. A loop in an `acyclic` relationship is refused (`cycle`). A placeholder is accepted only where the field allows them.
- **Writes:** the reference, or the `-pending` entry. `link` may resolve a placeholder: given a reference and the placeholder's text, it takes the text out of `-pending` and adds the reference. An emptied list's key is removed. `updated` and `updated-by`, and a change-log row. **The target's file is never touched.**

### `migrate`

Moves an artefact to a newer definition version, or to a new assessment scheme version ([versions.md](versions.md#migrations)).

- **Checks:** the declared migration steps exist for every version in between. No step is owner-only, unless the writer is the owner (`owner-only`).
- **Writes:** each step in turn, then `updated-by.definition` (or the entry in `schemes`) set to the new version. `updated`, and a change-log row. The result lists the `manual-review` fields to confirm.

### `copy`

Makes a new artefact from an existing one, in this project or another ([the copy rule](identity.md#the-copy-rule)).

- **Checks:** the source has a valid `uid`.
- **Writes:** a new `id` and `uid`, the destination's `project-id`, `derived-from`, and fresh provenance. The starting status. Fields marked `reset-on-copy` left out, and link fields dropped, each reported (`link-dropped`), links to the solution model included: another project's model isn't this one's. Fields holding a file entry left out, each reported (`attachment-dropped`): the copy has a new ID, so the source's attachments aren't its own ([definitions.md](definitions.md#attachment-fields)). A fresh change log, starting with the copy's row.
- **The source's attachments aren't copied,** and links to them in the body are kept as they are.
- **Side effects:** the ID counter, and `_format.md`.

### `attach`

Writes a file beside an artefact, as one of its attachments ([repository.md](repository.md#attachments)).

- **Takes:** the artefact, its guard, the file's bytes, the `name` to give it, and `replace`, which is `false` unless given.
- **Names the file** `<ID>-<slug>.<ext>`. The name is split at its last `.`: `<ext>` is what follows, lower-cased, and the slug is made from what comes before ([identity.md](identity.md#slugs)). A slug that already starts with the artefact's ID and `-`, lower-cased, has it taken off, so the ID isn't written twice: `Error screen mockup.PNG` and `FR-0002-error-screen-mockup.png` both give `FR-0002-error-screen-mockup.png`.
- **Checks:** the artefact exists (`missing-artefact`). The name has an extension, of letters and digits only, that isn't `md`, and its slug isn't empty (`invalid-attachment-name`). The file doesn't exist, unless `replace` is `true` (`file-exists`). It doesn't check the file's type or content: any file may be an attachment.
- **Writes:** the attachment, created exclusively, or saved atomically over the old one with `replace`: that's how a diagram gets a new version. Then the artefact: `updated` and `updated-by`, and a change-log row. Nothing else in the artefact changes. Naming the file in a field is a separate `update`, so uploading a diagram is `attach`, then `update`.

### `detach`

Deletes one of an artefact's attachments.

- **Takes:** the artefact, its guard, and the attachment's file name.
- **Checks:** the artefact exists (`missing-artefact`). The file is one of its own attachments: it exists, in the artefact's folder, named with its ID (`not-an-attachment`). No field of the artefact names it (`attachment-in-use`): an `update` takes it out first. Links to it in the body aren't checked, and are left as they are.
- **Writes:** deletes the attachment. Then the artefact: `updated` and `updated-by`, and a change-log row.

**Two files, in order.** `attach` and `detach` each change an attachment as well as the artefact. Each checks everything first, the artefact's guard included. Then it writes or deletes the attachment, then it updates the artefact. If the second step fails, the attachment still names its owner, so nothing is lost: only the change-log row is missing. A dry run returns the artefact's bytes, and the attachment's path as a side effect.

**A tool never overwrites or deletes a file it didn't write** ([repository.md](repository.md#files-that-tools-generate)). `replace` and `detach` are explicit requests, from a person or a skill that asks one.

### `check`

Read-only: checks one file against its definition ([definitions.md](definitions.md#checking-an-artefact)).

- **Writes:** nothing. It returns issues.
- The index uses it, and so do the owners' check scripts, whose `--fix` applies the operations above.

## What isn't an operation

- **Deleting an artefact.** Retiring an artefact is a transition. Deleting an artefact's file is a person's act, in git. `detach` deletes only an attachment.
- **Completing a request.** That stays as [requests.md](requests.md) defines it.
- **Validating a payload on its own.** Every operation's dry run, and `check`, cover it.

## Writers that aren't the owner

- **`_format.md` is generated from the definition alone,** so any writer may refresh it ([formats.md](formats.md)).
- **The `plugins` entry in the project file** records what a plugin did. Only the owner writes it. A write by another writer is recorded in the artefact's provenance, as `writer`.
- **ID counters.** Every writer allocates against the owner's `id-counters` ([identity.md](identity.md#allocating-an-id)).
- **A repository with no project file.** A writer that isn't a plugin refuses to write, and points the person to `sullivan init` (`no-project-file`). Creating the project file on a first run stays with the plugins ([project-file.md](project-file.md#creating-the-project-file)).

## The change log

A kind whose definition sets `change-log: true` keeps a change log in each artefact: a table under `## Change log`, at the end of the body.

```markdown
## Change log

| Date | Change | By |
| -- | -- | -- |
| 2026-12-03 | Created | Jane Citizen |
| 2026-12-05 | Updated: title, owner | Jane Citizen |
| 2026-12-05 | Status: draft → approved | Jane Citizen |
| 2026-12-06 | Linked: parents requirement/FR-0003 | Sam Lee |
```

- **Every operation that changes the file appends one row,** after the last row. `check` and dry runs add none.
- **Date** is the date of the operation, from the clock passed in, as `YYYY-MM-DD`.
- **By** is the person the write was done with: `confirmed-by` if the operation carries one, otherwise the provenance's `architect`, otherwise the writer's name.
- **The table has no version column.** A kind's own `version` field, if it has one, is the owner's, and other writers don't change it.
- **If the section is missing,** the first operation that changes the file adds it at the end of the body, with its header.
- **Change** is worded exactly as below, so fixtures can check it:

| Operation | Change |
| -- | -- |
| `create` | `Created` |
| `copy` | `Copied from <reference>`: the source, qualified with its project ID when it's in another project |
| `update` | `Updated: <field>, <field>`: the fields changed, in the definition's order |
| `transition` | `Status: <from> → <to>`, whatever the lifecycle field is called |
| `link` | `Linked: <field> <reference>`, or `Linked: <field> pending <text>` for a placeholder |
| `link`, resolving a placeholder | `Resolved: <field> <text> → <reference>` |
| `unlink` | `Unlinked: <field> <reference>`, or `Unlinked: <field> pending <text>` |
| `migrate` | `Migrated: <kind>@<n> → <kind>@<m>`, or `Migrated: <scheme>@<n> → <scheme>@<m>` |
| `attach` | `Attached: <file>`, or `Replaced: <file>` when it overwrote one. `<file>` is the attachment's file name |
| `detach` | `Detached: <file>` |

Stored derived values that an operation recomputes aren't listed: they follow from the fields that changed.
