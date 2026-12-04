# The repository

## The model

**The repository is a neutral store, like a data lake.** It holds artefacts and nothing about how they're viewed: no numbering, no sequence, no lifecycle phase, and no mapping to an external framework.

- Numbers imply an order, and make it hard to insert or change directories. Across a design, build, run and retire lifecycle, the groupings and their priorities shift.
- **Context lives in views outside the repository.** Sullivan's arc42 view maps directories to arc42 §1–12 ([views/arc42.yml](https://github.com/brettgullan/sullivan/blob/main/views/arc42.yml)). Soap Dispenser's SOAP view maps them to the sections of a SOAP. Graph tools, summaries and derived pages in Confluence or Notion are views too.
- **Structure that's inherent to the artefact is allowed.** Grouping requirements by category is structural: it's true of the requirement however it's viewed. A plain list of directories with no structure at all would be counter-productive.
- The repository is designed for AI reasoning, and stays readable by people. Most people will reach it through tools: an AI session, VS Code or Obsidian, a graph, or derived pages.

## The rules

1. **An artefact's path can be computed from its own front matter.** Given the artefact's kind and type, the kind's definition and the project file, anyone can say which directory it belongs in. This is the test for whether a grouping is inherent.
2. **A shared class comes before a domain.** An artefact goes in the directory of its class when that class spans domains. A security requirement goes in `requirements/security/`, and a security risk in `risks/security/`. A domain directory such as `security/` holds only kinds that exist only in that domain, such as controls and threats.
3. **At most one sub-type level under a top-level directory.** `requirements/functional/` is fine, but `requirements/functional/approval/` is not.
4. **One kind per directory.** A directory holds artefacts of one kind. A directory shared by several kinds holds only one subdirectory per kind, plus materialisations and data files. In a shared directory, the kind's subdirectory is the one level that rule 3 allows, so a kind there has no type subdirectories.
5. **Directories are named after kinds or classes of artefact**, never numbered, and never named after a function. Names are lower-kebab-case.

### Computing a path

An artefact's path is:

```
<base>/<directory path>/<kind subdirectory>/<type folder>/<ID>-<slug>.md
```

- `<base>` and `<directory path>` come from the project file ([project-file.md](project-file.md)), or from the default register when the project file doesn't give them.
- `<kind subdirectory>` is `.` for a directory that holds one kind, and the kind's subdirectory in a shared directory (`security/controls/`).
- `<type folder>` is the folder for the artefact's type, if its kind has type folders (`requirements/functional/`). The kind's definition declares the mapping from type to folder, and the default register records it for the existing kinds.
- **The kind** is the front matter's `kind` field, which every artefact must have ([identity.md](identity.md#identity-fields)). A reader never works it out from anything else.
- **The type** is read from the field the kind's definition names in `type-field` (for example `type` for requirements and ACDs, and `category` for risks).

Files a person adds that aren't artefacts (notes, images, attachments) may sit beside the artefacts they belong to. Tools ignore them, and Sullivan's coverage report lists them.

### Ownership

- **Ownership is by kind, not by directory.** A directory can hold one kind with one owner (`requirements/`), or several kinds with different owners (`assessments/`).
- A directory with no owner recorded is still a valid directory. Its kinds are written only when an owner exists, and until then requests for them wait in `working/` for a person.

## Local materialisations

A **materialisation** is a derived file that summarises the directory it sits in: an index, a summary, an Obsidian base, or the format an owner publishes. It's a compromise, not a formal artefact, allowed because it's useful to people and gives AI metadata about the domain.

- **Where:** inside the directory it materialises, and nowhere else.
- **Names are reserved and recognisable**, so tools can skip them:
  - `index.md`, `summary.md` and `index.base`
  - anything whose name starts with `_`, such as `_format.md` or the `_index/` directory
  - any further names registered for that directory in the project file (`directories.<name>.materialisations`)
- **Front matter:** where the file has front matter, it carries `derived: true` and has no `id` or `uid`. A file without front matter (`index.base`, a generated image) is recognised by its name alone.
- **References never point at a materialisation.** It can be regenerated or deleted at any time without losing anything.
- **Only the owner of the directory's kinds**, or a view tool working on the owner's behalf, writes a materialisation. Sullivan doesn't write inside a directory it doesn't own.

## Data files

A **data file** is a file the owner of a directory writes that holds data rather than an artefact: an input to the owner's work, or a description of the solution it works from, that belongs to the project and outlives a session. Cerberus's facts file for a solution (`security/<solution>.facts.json`) is one. It isn't a kind: there's no collection of them to grow, and nothing cites them as knowledge about the project.

- **Where:** at the top of a directory whose kinds the owner owns, beside the kind subdirectories. Rule 4 allows them there. Never inside a kind's subdirectory.
- **Registered by name.** The owner registers a pattern for each of its data files: in the default register (`data-files` on the directory), and a project may add more in the project file (`directories.<name>.data-files`). A pattern is a file name with `*` wildcards and no `/`, such as `*.facts.json`.
- **A markdown data file is registered by its exact name**, with no wildcard (`overview.md`), and never has `id` or `uid` in its front matter. So it can't be read as an artefact, and a stray `.md` file is still reported.
- **Not an artefact:** no `id` or `uid`, no ID allocator, and no type folders. It may carry `project-id`. Artefacts may name a data file as their provenance source, but references (`<kind>/<id>`) never point at one.
- **Not a materialisation:** it isn't derived and can't be regenerated, so it's committed with the artefacts, and no tool deletes it. Unlike `working/`, it's part of the repository.
- **Only the owner writes it.** Any plugin may read it. Its format is the owner's, and the owner may describe it in its published formats ([formats.md](formats.md)).

Sullivan's coverage report counts data files separately from artefacts and from unrecognised files.

## Files at the root

Beside the directories, the root holds a few files and folders that aren't artefacts. They're always at the root, never under `base`:

| Name | What it is | Written by |
| -- | -- | -- |
| `.project.yml` | The project file ([project-file.md](project-file.md)) | The first plugin to run, Sullivan, each plugin's own entry, and the architect |
| `.needs.yml`, `.chesterton.yml` and so on | Each plugin's own config: its ID counters and private settings | The plugin |
| `.schemes.yml` | The content of the assessment schemes the project uses, in every version an artefact still records | `sullivan init`, which copies schemes in from a library. Only the owners of kinds with assessments, and the Workbench, read it |
| `working/` | Transient work between sessions and plugins (below) | Requesters, handlers, and each plugin for its own state |

**Tools ignore dot-directories at the root.** A folder such as `.cache/` or `.git/` is never part of the repository's content: no reader treats it as a directory of artefacts, and Sullivan's coverage report doesn't list it. The dot-files above are unaffected.

**An index or a cache is never part of the repository.** It would change on every write, cause merge conflicts and go stale. A tool keeps its cache in the user's cache folder (`~/.cache/ratioworks/…`, or the platform's equivalent), keyed by `project-id` together with the checkout's path, because two checkouts of one project can differ. A tool's settings for a project, such as its views, are kept outside the repository too. A graph of the repository is written to stdout, or to a path the person gives ([graph.md](graph.md)).

## `working/`

`working/` at the repository root is not a directory of artefacts. It holds transient work between sessions and plugins:

- `working/<domain>/`: requests to a domain's owner ([requests.md](requests.md)). `<domain>` is a kind name, singular or plural.
- `working/<plugin>/`: a plugin's private state, such as Chesterton's candidate list. No other plugin reads or writes it.

So a plugin name must never be the same as a kind name. Whether `working/` is committed is the project's choice. No formal artefact depends on it.

## Directories not in the register

A project may hold directories that the register doesn't list. They're allowed, but the family can't see their context until they're registered in the project file. Sullivan's coverage report lists them.

The register ([register.md](../register.md)) doesn't yet commit `continuity-recovery/`, `operations/` and `retirement/`, or any directory owned by Soap Dispenser.
