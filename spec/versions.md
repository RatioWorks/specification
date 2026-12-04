# Versions

Three things carry versions, each for its own reason:

| What | Version | Where it's recorded |
| -- | -- | -- |
| **The specification** | `"MAJOR.MINOR"`, one per release, tagged in this repository (`v1.1`, `v2.0`) | The project file's `version`: the specification version that introduced its keys ([project-file.md](project-file.md#versioning)) |
| **A kind's definition** | An integer, from 1 ([definitions.md](definitions.md#versions)) | Each artefact's `provenance.definition`, and `updated-by.definition` after an update ([provenance.md](provenance.md)) |
| **An assessment scheme** | An integer, from 1 ([assessment-schemes.md](assessment-schemes.md)) | Each artefact's `schemes` |

**A released version never changes,** whichever of the three it is. A change makes a new version.

## The specification's version

- **A minor version** only adds: optional keys, new kinds, new operations. A reader that ignores what it doesn't recognise reads any minor version of its major version.
- **A major version** changes keys or meanings. 2.0 renamed the project file's keys, so a 1.x project file and a 2.x one are read differently.
- **A tool that implements an older version than the project file's** reads the project, but doesn't write the project file, and tells the person to update the tool.
- **A tool that finds an older major version** follows that version's rules. For 1.x, that's [project-file.md](project-file.md#a-1x-project-file).

**Consuming the specification.** TypeScript uses the `@ratioworks/spec` package at a released version. A Python plugin vendors a pinned copy of what it needs, records the tag and each file's hash, and has a test that fails if the copy doesn't match. A citation names the tag: `RatioWorks/specification@v2.0, spec/identity.md`.

## An artefact at another definition version

An artefact's version is `updated-by.definition` if that's present, and otherwise `provenance.definition` ([provenance.md](provenance.md#an-artefacts-version)).

### Newer than the reader knows: read it, don't write it

- **The reader shows the artefact.** Link fields it knows still produce edges, and fields it doesn't recognise are shown as they are. It reports `newer-definition` (warning).
- **It doesn't check the artefact against an older definition,** which would report errors that aren't real, such as a new enum value.
- **It refuses every write** (`unsupported-definition`), and tells the person to update the tool or the specification package.
- **An artefact of a kind the reader has no definition for** is treated the same way.

### Older: valid under its own version

- **Every released version of every definition is kept.** A reader checks an older artefact against its own version, and reports `older-definition` (info).
- **Updating it requires migrating it first, explicitly.** A migration changes fields nobody asked to change, so doing it quietly during an unrelated update would break the rule that an update changes only what's changing ([serialisation.md](serialisation.md#level-2-on-update-change-only-whats-changing)). Every operation but `migrate` and `check` refuses an older artefact (`requires-migration`).
- **The Workbench may offer "migrate, then edit"** as one step that the person confirms, showing the diff.
- **The owner's check script reports older artefacts,** and migrates them with `--fix` where the migration is declared.

### Written before 2.0: version 1, in an older form

A file written before 2.0 records no `provenance.definition`.

- **A reader checks it against version 1 of its kind's definition,** and reports what it finds, as for any artefact: an `undeclared-field` for a 1.x key, a `missing-uid`, and so on. It reports `older-definition` (info) if the newest version it knows is later than 1.
- **Every operation but `check` refuses it** (`requires-migration`). Recording a definition version means changing fields nobody asked to change, as a migration does.
- **Only the owner brings it up to date.** The owner's check script does this with `--fix`. It records `provenance.definition: 1`, corrects the older forms the owner wrote, and adds a row to the change log. It isn't a `migrate`, because each definition starts at version 1 and declares no migration to it (D34). After that, a later version is reached by `migrate`, as for any older artefact.

## Migrations

Each new version of a definition may declare, in `migration`, how to reach it from the version before:

```yaml
# kinds/risk/3.yml
version: 3
migration:                     # from version 2
  rename: {consequence: impact}
  remove: [likelihood-label, consequence-label]
  map: {status: {retired: closed}}
  set:                         # values for new fields, using the operations catalogue
    review-date: {date-offset: {from: updated, interval: P6M}}
  manual-review: [rating]      # fields a person must confirm afterwards
```

| Step | What it does |
| -- | -- |
| `rename` | Renames each field, keeping its value and its place |
| `remove` | Removes each field |
| `map` | Replaces values of a field, from old to new |
| `set` | Gives each field a value from an operation, if the artefact doesn't have one |
| `manual-review` | Lists the fields a person must confirm after the migration |

- **The steps apply in that order:** `rename`, `remove`, `map`, then `set`. The result lists the `manual-review` fields to confirm.
- **A migration runs one version at a time.** Going from 1 to 3 applies 1→2, then 2→3.
- **A version with no `migration`** has no steps: migrating to it only records the new version. That's always so for a version that changes only labels, descriptions, `summary-fields` or field titles.
- **Any conformant writer may apply a declared migration.** A change that can't be declared is marked `owner-only: true` in `migration`, and only the owning plugin migrates across it.
- **Migrations have their own fixtures,** in `migrate/`: an older file, the issues reported, and the bytes after the migration.

Migrating is the `migrate` operation ([writer-operations.md](writer-operations.md#migrate)). It ends by setting `updated-by.definition` to the new version.

## Assessment schemes

Scheme versions follow the same rules, with one difference: **re-rating always needs a person.** A scheme's `migration` maps old values to new ones, but the mappings only suggest values, and every factor is `manual-review`. Until it's migrated, an artefact stays valid under the scheme version it recorded ([assessment-schemes.md](assessment-schemes.md#moving-to-a-new-version-or-another-scheme)).
