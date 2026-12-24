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
4. **One kind per directory.** A directory holds artefacts of one kind. A directory shared by several kinds holds only one subdirectory per kind, plus data files and any other files. In a shared directory, the kind's subdirectory is the one level that rule 3 allows, so a kind there has no type subdirectories.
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

### Ownership

- **Ownership is by kind, not by directory.** A directory can hold one kind with one owner (`requirements/`), or several kinds with different owners (`assessments/`).
- A directory with no owner recorded is still a valid directory. Its kinds are written only when an owner exists, and until then requests for them wait in `working/` for a person.

## Which files are artefacts

**The repository is open to anything a person or another tool puts in it:** notes, images, Obsidian bases and canvases, a tool's config or state files. None of them needs permission, and none of them breaks a check. Readers find artefacts by the rule below, know an artefact's [attachments](#attachments) by their names, and ignore everything else.

### Candidates

A **candidate** is a file that:

1. **is in a kind's location:** a folder that [computing a path](#computing-a-path) gives for the kind. That's one of its type folders, if it has them, and otherwise its directory, or its subdirectory in a shared directory. Files in subfolders of a location aren't in it;
2. **ends in `.md`;**
3. **isn't under a dot-directory**, at any level ([below](#dot-directories)).

### Two signals

A candidate is classified by two signals:

- **The name:** does it match `<ID>-<slug>.md`, or `<ID>.md` for a title with an empty slug ([identity.md](identity.md#slugs)), with the ID in its full form, `<CODE>-<NNNN>` ([identity.md](identity.md#human-ids)), for a code that belongs to that location? A code belongs to a location when the kind whose location it is has that code, and, in a type folder, when the code's type has that folder.
- **The identity:** does its front matter have `id` or `uid`?

| Name matches | Front matter has `id` or `uid` | Result |
| -- | -- | -- |
| yes | yes | An artefact, checked as usual |
| yes | no | An artefact, with `missing-id`, `missing-uid` and so on ([identity.md](identity.md#identity-fields)) |
| no | yes | An artefact, with `misnamed-artefact` (warning) |
| no | no | Ignored, with no issue |

- **A misnamed artefact is still read,** so its links aren't lost. A file named `FR-12-foo.md`, or one whose slug an agent got wrong, is reported, not dropped from the graph.
- **The signal is `id` or `uid`, never `kind`.** `_format.md` carries `kind` ([formats.md](formats.md)), and a person's own notes may carry a `kind` property too. Nothing outside the family writes a `uid`.
- **ID allocation is unchanged.** It scans file names only ([identity.md](identity.md#allocating-an-id)), so a note named like an ID only makes the allocator skip a number.

### Everything else is ignored

Readers ignore, and never report:

- files that aren't candidates: other file types, apart from [attachments](#attachments), and `.md` files outside the kind locations;
- candidates that are neither named as an artefact nor carry an identity, such as a person's notes or their own `index.md`;
- subfolders the spec doesn't know, beneath a kind's location or anywhere else, and everything in them.

**An artefact moved out of its kind's location is ignored.** Readers don't search the rest of the repository for files with an identity. A moved artefact shows up anyway: references to it become `broken-reference`.

Sullivan's coverage report counts the ignored files, but doesn't list them unless asked.

## Attachments

An **attachment** is a file that belongs to one artefact, such as a diagram, a mockup, a screenshot or a PDF. It sits beside its artefact, in the same folder, and its name starts with the artefact's ID:

```
requirements/functional/FR-0002-rerun-a-failed-reconciliation-alone.md
requirements/functional/FR-0002-error-screen-mockup.png
```

A file is an attachment when it:

1. **is in a kind's location,** as a [candidate](#candidates) is, and not under a dot-directory;
2. **doesn't end in `.md`,** so it's never a candidate;
3. **is named `<ID>-<name>.<ext>`,** with the ID in its full form, for a code that belongs to that location.

- **Its owner is the artefact with that ID in the same folder,** whoever else links to it. An artefact's attachments are found with one directory listing, and their paths can be worked out from the artefact's, as [rule 1](#the-rules) asks.
- **An attachment whose ID matches no artefact in its folder** is reported (`orphaned-attachment`, info): one left behind after its artefact was deleted, say. Sullivan's coverage report lists them.
- **Any file may be an attachment.** Readers don't look inside one, and don't check its type, except where a field names it ([definitions.md](definitions.md#attachment-fields)).
- **ID allocation counts its name** as the ID it repeats, which is already taken, so it never changes the next ID ([identity.md](identity.md#allocating-an-id)).
- **Artefacts never move,** so a link from an artefact to a file beside it stays valid. No writer operation moves or renames a file, and a change of title rewrites only the top heading.

Writers add and remove attachments with `attach` and `detach` ([writer-operations.md](writer-operations.md#attach)). A person may add one by hand, under the same name.

### Referring to an attachment

- **In the body, an image is standard Markdown with a path relative to the artefact:** `![Error screen](FR-0002-error-screen-mockup.png)`. A link to a file in the same folder works unchanged in GitHub, Obsidian, VS Code and the Workbench. Writers never write Obsidian's `![[…]]` form, which GitHub and the Workbench don't read. A person using Obsidian turns wikilinks off, and has new links written as a path relative to the file.
- **The spec doesn't check links in the body,** for now. A link to a missing file isn't reported.
- **In a field, a file entry names one of the artefact's own attachments,** as a bare file name ([definitions.md](definitions.md#attachment-fields)). A bare name can't break when a project relocates a directory, because the file moves with its folder.

### An image that several artefacts use

**It should be an artefact itself.** A diagram that a view shows, an ADR cites and a risk refers to is knowledge, with a status, a change log and an explanation. It's attached to that artefact, and the others refer to the artefact, not to the image.

- **Linking to another artefact's attachment from the body is allowed,** as a plain relative path (`../../requirements/functional/FR-0002-error-screen-mockup.png`). It isn't checked, and it breaks if a project relocates a directory. A field can't name one: a file entry names only the artefact's own.
- **A folder of shared files with no owner,** such as `assets/` for logos, is allowed, like any other folder the spec doesn't know ([everything else is ignored](#everything-else-is-ignored)). It's outside the spec's model.
- **A copy of the file beside each artefact** works, but the copies drift. Nothing stops it, and nothing recommends it.

### Showing an attachment

A reader that displays an artefact, such as the Workbench, must at least:

- **PNG, JPEG, SVG and WebP:** show the image. **An SVG is shown only as an image,** in an `<img>` element, never inline in the page, so any script in it can't run.
- **PDF:** show it, or offer it to open or download. A link is enough. When it's shown, it's in the browser's own sandboxed viewer.

Other files may be offered as a link, or not shown at all.

## Files that tools generate

A plugin may write generated files for people and tools to read: an index, a summary, an Obsidian base, a register of risks, links between a model and its elements. Which files it writes, what it calls them and where it puts them are the plugin's business, and it may describe them in its own documentation. The spec sets two rules:

- **A tool never overwrites or deletes a file it didn't write.** How a tool knows a file is its own is up to the tool. This is what protects people's own files, whatever they're called.
- **A generated Markdown file carries `derived: true` in its front matter, and never `id` or `uid`.** So it's never read as an artefact, unless its name looks like one: a tool doesn't give a generated file a name of the form `<ID>-<slug>.md`.

References never point at a generated file. One file is generated to a form the spec defines, because it's a contract between plugins: each kind's `_format.md` ([formats.md](formats.md)).

## Data files

A **data file** is a file the owner of a directory writes that holds data rather than an artefact: an input to the owner's work, or a description of the solution it works from, that belongs to the project and outlives a session. Cerberus's facts file for a solution (`security/<solution>.facts.json`) is one, and the solution model's sources, in `solution-model/` and `workflows/`, are others ([solution-model.md](solution-model.md#where-the-model-is)). It isn't a kind: there's no collection of them to grow, and nothing cites them as knowledge about the project.

- **Where:** in a directory the owner owns, beside the kind subdirectories or in folders of their own. Rule 4 allows them there. Never inside a kind's subdirectory.
- **The owner may own no kind there.** A directory with an owner and no kinds may hold that owner's data files: Robinson's `workflows/` holds only BPMN files (D47).
- **Registering one states what it means, not permission to have it.** Any file may sit in a directory ([which files are artefacts](#which-files-are-artefacts)). The owner registers a pattern for each of its data files, so other plugins know what they are and that no tool deletes them: in the default register (`data-files` on the directory), and a project may add more in the project file (`directories.<name>.data-files`).
- **A pattern is a path relative to the directory.** `*` matches within one name, and `**` matches any number of folders: `*.facts.json`, `overview.md`, `model/**/*.c4`.
- **Not an artefact:** no `id` or `uid`, no ID allocator, and no type folders. It may carry `project-id`. A Markdown data file has no `id` or `uid`, and its name isn't an ID, so it's never read as an artefact. Artefacts may name a data file as their provenance source, but references (`<kind>/<id>`) never point at one.
- **Not generated:** it isn't derived and can't be regenerated, so it's committed with the artefacts, and no tool deletes it. Unlike `working/`, it's part of the repository.
- **The owner writes it, and so may a writer that keeps the owner's published rules for it,** as a writer that isn't a kind's owner may write its artefacts ([writer-operations.md](writer-operations.md)). A data file has such rules only where its owner publishes them, with fixtures that test a writer against them: Eero does for the C4 model's sources and Robinson for workflows, which is how the Workbench edits them ([writing the C4 model](solution-model.md#writing-the-c4-model), [writing a workflow](solution-model.md#writing-a-workflow)). Where the owner publishes none, only the owner writes it.
- **Any plugin may read it.** Its format is the owner's, and the owner may describe it in its published formats ([formats.md](formats.md)).

Sullivan's coverage report counts data files separately from artefacts and from ignored files.

## Files at the root

Beside the directories, the root holds a few files and folders that aren't artefacts. They're always at the root, never under `base`:

| Name | What it is | Written by |
| -- | -- | -- |
| `.project.yml` | The project file ([project-file.md](project-file.md)) | The first plugin to run, Sullivan, each plugin's own entry, and the architect |
| `.needs.yml`, `.chesterton.yml` and so on | Each plugin's own config: its ID counters and private settings | The plugin |
| `.schemes.yml` | The content of the assessment schemes the project uses, in every version an artefact still records | `sullivan init`, which copies schemes in from a library. Only the owners of kinds with assessments, and the Workbench, read it |
| `working/` | Transient work between sessions and plugins (below) | Requesters, handlers, and each plugin for its own state |

### Dot-directories

**Tools ignore dot-directories at every level.** A folder whose name starts with `.`, such as `.git/` or `.obsidian/` at the root, or `.likec4/` inside a directory, is never part of the repository's content: no reader treats it as a directory of artefacts or looks inside it, and Sullivan's coverage report doesn't count it. The dot-files above are unaffected.

**An index or a cache is never part of the repository.** It would change on every write, cause merge conflicts and go stale. A tool keeps its cache in the user's cache folder (`~/.cache/ratioworks/…`, or the platform's equivalent), keyed by `project-id` together with the checkout's path, because two checkouts of one project can differ. A tool's settings for a project, such as its views, are kept outside the repository too. A graph of the repository is written to stdout, or to a path the person gives ([graph.md](graph.md)).

## `working/`

`working/` at the repository root is not a directory of artefacts. It holds transient work between sessions and plugins:

- `working/<domain>/`: requests to a domain's owner ([requests.md](requests.md)). `<domain>` is a kind name, singular or plural.
- `working/<plugin>/`: a plugin's private state, such as Chesterton's candidate list. No other plugin reads or writes it.

So a plugin name must never be the same as a kind name. Whether `working/` is committed is the project's choice. No formal artefact depends on it.

## Directories not in the register

A project may hold directories that the register doesn't list. They're allowed, but the family can't see their context until they're registered in the project file. Sullivan's coverage report lists them.

That includes directories the register once listed. `context-scope/`, `building-block-view/`, `runtime-view/` and `deployment-view/` left it in 2.1, replaced by `solution-model/` ([solution-model.md](solution-model.md)), and a project that has them keeps them.

The register ([register.md](../register.md)) doesn't yet commit `continuity-recovery/`, `operations/` and `retirement/`, or any directory owned by Soap Dispenser.
