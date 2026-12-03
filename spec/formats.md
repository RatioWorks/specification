# Published formats: `_format.md`

Each owner publishes the format of each kind it owns, so that a requester, a person or an AI session can ask "what do you need?" the way one person would ask another, without that knowledge being copied into every plugin.

## The convention

- **One `_format.md` per kind**, in that kind's directory: `requirements/_format.md`, `architecture-decisions/_format.md`, `security/controls/_format.md`, `security/threats/_format.md`. In a shared directory each kind has its own subdirectory, so each kind's format sits in its own subdirectory.
- **It's a local materialisation** ([repository.md](repository.md#local-materialisations)): `derived: true`, no `id` or `uid`, and references never point at it.
- **The owner writes it** when it creates the kind's directory, and **refreshes it on every write** to that kind, so it always matches the installed plugin.
- An owner skill that exposes the format is optional. The file is the contract.
- **The owner's format is the only one.** Sullivan publishes no schema for any kind. Its schemas ([schemas/](../schemas/)) cover only the family core: the project file and the request header. An owner that keeps a machine schema for its kinds keeps it in its own plugin, and may name it in the machine-readable block.

## Contents

An illustration (the values are examples, not Whiskey Tango's real format):

````markdown
---
derived: true
kind: risk
owner: whiskey-tango
plugin-version: 0.4.0
---

# Format: risk

Guidance for people and AI: what a risk is in this project, what makes a good
one, how to phrase its statement, and what a request for one should include.

```yaml
kind: risk
codes: {TECH: technical, INTG: integration, SEC: security, …}
type-field: category
folders: {TECH: technical, …}
filename: "<ID>-<slug>.md"
fields:
  - {name: title, required: true, description: …}
  - {name: category, required: true, values: [TECH, INTG, SEC, COMP, VND, OPS, DEL]}
  - {name: likelihood, required: true, values: [1, 2, 3, 4, 5]}
  - …
link-fields: [related, requirements]
statuses: [open, mitigating, accepted, closed]
starting-status: open
```
````

| Part | What it holds |
| -- | -- |
| Front matter | `derived: true`, `kind`, `owner` (the plugin name) and `plugin-version` |
| Guidance | Prose for people and AI: what the kind is, what makes a good one, and what a request should give |
| The machine-readable block | One fenced `yaml` block, holding at least `kind`, `codes`, `type-field` and `folders` (if the kind has type folders), `filename` and `fields` (each with `name`, `required`, and `values` or `description`). It may also give `link-fields`, `statuses` and `starting-status`, and anything else the owner finds useful. Readers ignore keys they don't recognise |

The machine-readable block is how a tool applies the path rule to a peer's kind ([repository.md](repository.md#computing-a-path)) and how a requester shapes an optional draft.

## Reading a format

- A requester **may** read the owner's `_format.md` to shape a draft. It never has to: a request needs only the fixed header ([requests.md](requests.md)).
- A tool that reads peer artefacts deterministically (Soap Dispenser, Sullivan's coverage) relies on the published format, and ignores fields it doesn't recognise.
- A missing `_format.md` means the owner hasn't written to the project yet, or doesn't follow this convention yet. Sullivan's coverage report lists it.
