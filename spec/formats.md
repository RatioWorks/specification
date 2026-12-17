# Published formats: `_format.md`

Each kind's format is published in the project itself, so that a requester, a person or an AI session can ask "what do you need?" the way one person would ask another, without opening this repository. The file is `_format.md`, and it's **generated from the kind's definition alone** ([definitions.md](definitions.md)), so every writer produces the same bytes.

## The convention

- **One `_format.md` per kind**, in that kind's directory: `requirements/_format.md`, `architecture-decisions/_format.md`, `security/controls/_format.md`, `security/threats/_format.md`. In a shared directory each kind has its own subdirectory, so each kind's format sits in its own subdirectory.
- **It's a file the owner publishes,** generated to a form the spec defines, because other plugins read it. Like any generated file ([repository.md](repository.md#files-that-tools-generate)), it has `derived: true` and no `id` or `uid`, and references never point at it. Its name isn't an ID, so it's never read as an artefact.
- **Any writer may write it**, owner or not. The `create` and `copy` operations refresh it whenever they write an artefact of the kind.
- **It never goes backwards.** A writer refreshes it only when its definition version is the same as or newer than the one the file records. A writer that knows only an older version leaves it alone.
- **The file is the contract.** An owner skill that shows the format is optional.

## Contents

The file has three parts, in this order, and nothing else:

````markdown
---
derived: true
kind: risk
owner: whiskey-tango
definition: risk@1
---

# Format: Risk

Something that may happen and would affect the project's objectives.
A good risk names a cause, an event and a consequence.

```yaml
kind: risk
version: 1
owner: whiskey-tango
label: Risk
…
```
````

| Part | What it holds |
| -- | -- |
| Front matter | `derived: true`, then `kind`, `owner` and `definition` (`<kind>@<n>`), from the definition, in that order |
| Heading and guidance | `# Format: <label>`, a blank line, then the definition's `description`, as it is |
| The definition | One fenced `yaml` block holding the definition file's bytes, exactly as they are in `kinds/<kind>/<n>.yml` |

- **No plugin version is recorded.** The file depends only on the definition, so writers of different versions produce identical bytes.
- **Guidance for people and AI** (what the kind is, what makes a good one, what a request should give) belongs in the definition's `description`, so it reaches every project.
- **Layout:** the canonical form for the front matter ([serialisation.md](serialisation.md#level-3-on-create-the-canonical-form)), one blank line between the parts, LF line endings and a trailing newline. The `serialise/` fixtures include a `_format.md` for each kind.

## Reading a format

- A requester **may** read `_format.md` to shape a draft in the owner's fields. It never has to: a request needs only the fixed header ([requests.md](requests.md)). The owner treats any draft as a suggestion.
- A tool that reads peer artefacts deterministically (Soap Dispenser, Sullivan's coverage) may read the definition from `_format.md` when it has no copy of its own.
- A missing `_format.md` means no writer has written an artefact of the kind to the project yet. Sullivan's coverage report lists it.
