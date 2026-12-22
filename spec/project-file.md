# The project file: `.project.yml`

The project file sits at the root of the project repository and is called `.project.yml`. It's the only home of the project ID, and the only authority for where each directory is. Its schema is [schemas/project-file.schema.json](../schemas/project-file.schema.json), and the [project-files/](../fixtures/project-files/) fixtures hold valid and invalid project files.

It's called **the project file**, never "the profile".

## A gradient, not a switch

The first plugin to run in a project creates the project file, and that file holds only `version` and `project-id`. Every other key is optional. A project with one plugin and a two-line project file is valid, and so is one that `sullivan init` has filled in completely. Plugins work the same way across that range:

```yaml
# The smallest valid project file
version: "2.0"
project-id: 7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13
```

```yaml
# A full one (abridged; see fixtures/project-files/valid-full/.project.yml)
version: "2.0"
project-id: 7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13
project-name: PDS Data Gateway
base: .

directories:
  requirements:
    path: requirements
    owner: needs
    kinds:
      requirement: .
  security:
    path: security
    owner: cerberus
    kinds:
      control: controls
      threat: threats
    data-files: ["*.facts.json", "*.profile.json"]

assessments:
  risk/risk: generic-5x5

plugins:
  needs:
    version: 0.2.0
    kinds:
      requirement: requirements
      acd: assumptions-constraints-dependencies

overrides:
  chesterton:
    architect: Jane Citizen
```

## Keys

| Key | Required | Written by | Meaning |
| -- | -- | -- | -- |
| `version` | **yes** | The first plugin to run, then Sullivan | The project file's version, `"MAJOR.MINOR"`, quoted ([versioning](#versioning)) |
| `project-id` | **yes** | The first plugin to run | The project's UUID, stamped on every artefact as `project-id`. Never changed |
| `project-name` | no | `sullivan init`, or the architect | A name for people |
| `base` | no | `sullivan init`, or the architect | The folder that directory paths are relative to, relative to the root. Default `.` |
| `directories` | no | `sullivan init`, or the architect | The directories, written out in full (below) |
| `assessments` | no | `sullivan init`, or the architect | The assessment scheme each assessment uses (below) |
| `plugins` | no | Each plugin, its own entry only | What each plugin recorded about itself on its first write (below) |
| `overrides` | no | The architect | Settings that override a plugin's own config, by plugin (below) |

**Every key is kebab-case**: in the project file, in artefacts' front matter, in definitions, in the register, in the request header, and in each plugin's own config. snake_case and camelCase keys aren't allowed. Values aren't affected: directory, kind and plugin names are lower-kebab-case already.

### `directories`

One entry per directory, keyed by the directory's name in the register ([register.md](../register.md)). `sullivan init` writes every key out in full, so a reader never has to know the defaults:

| Key | Meaning |
| -- | -- |
| `path` | Where the directory is, relative to `base`. Defaults to the directory's name. An existing project maps old locations here, such as `path: adrs` |
| `owner` | The plugin that owns the directory's kinds, or `null` when undecided or when the kinds have different owners |
| `kinds` | Each kind the directory holds, mapped to its subdirectory: `.` for a directory that holds one kind, otherwise the kind's subdirectory |
| `model` | For a directory that holds part of the solution model: `root`, the model's root folder relative to the directory, and `binding`, the binding that reads it ([solution-model.md](solution-model.md#where-the-model-is)). Each binding names one directory: two entries with the same `binding` are `invalid-project-file`. Defaults to the register's |
| `data-files` | Patterns of the data files the owner keeps in this directory ([repository.md](repository.md#data-files)), relative to it, such as `"*.facts.json"` or `"model/**/*.c4"`. Defaults to the register's |
| `materialisations` | **Deprecated.** Readers ignore it: which files are artefacts no longer depends on reserved names ([repository.md](repository.md#which-files-are-artefacts)). It leaves the schema at the next major version |

The owner declares the layout beneath a kind's directory (its type folders) in its kind's definition. It isn't in the project file.

A project may add directories and kinds that aren't in the register. A directory key the reader doesn't know isn't an error.

### `assessments`

```yaml
assessments:
  risk/risk: generic-5x5
```

Each key is `<kind>/<assessment>`: a kind, and an assessment its definition declares. Each value is the name of the assessment scheme that assessment uses. The scheme's content, in every version an artefact still records, is in `.schemes.yml` at the root, which `sullivan init` copies in from a library ([assessment-schemes.md](assessment-schemes.md#choosing-a-scheme)). Artefacts record the scheme and version they were assessed under, so changing a scheme here re-rates nothing until a person asks.

### `plugins`

Each plugin records itself here on its first write to the project:

```yaml
plugins:
  chesterton:
    version: 0.2.0
    kinds:
      adr: architecture-decisions
```

| Key | Meaning |
| -- | -- |
| `version` | The plugin version that last wrote the entry |
| `kinds` | Each kind the plugin owns, mapped to the path where it writes that kind, relative to `base` |

A plugin updates its own entry when its version or a path changes, and never touches another plugin's entry. The entry records what the plugin did. It isn't an instruction: where `plugins` and `directories` disagree, `directories` wins, and Sullivan's coverage report lists the difference.

Only the owner writes its entry. A writer that isn't the owner (the Workbench, say) records its writes in the artefact's provenance instead, never here.

### `overrides`

```yaml
overrides:
  chesterton:
    architect: Jane Citizen
  cerberus:
    overlay: aurecon
```

Each entry holds keys from that plugin's own config, and they take precedence over the plugin's config. A plugin reads only its own entry and ignores keys it doesn't recognise. `overrides` can't set the project ID, a plugin's ID counters (`id-counters`) or its paths: counters stay in the plugin's config, and paths are set in `directories`.

## Reading the project file

- **The root** is the folder that holds `.project.yml`: the `--root` a script is given, otherwise `$CLAUDE_PROJECT_DIR`, otherwise the current directory.
- **Read `version` first**, and follow [versioning](#versioning) when it isn't a version you implement.
- **Ignore keys you don't recognise**, at every level. A newer minor version may add them.
- **Precedence:** the project file, then the plugin's own config, then built-in defaults.
- **`project-id`** must be a canonical UUID. A value that's present but malformed is an error (`invalid-project-file`), as is a file that doesn't match its schema. Never replace it, because that would orphan every artefact already stamped with it. Return it lower-cased.

### Where a kind lives

To find the directory of any kind, your own or a peer's:

1. The `directories` entry whose `kinds` includes the kind: `<base>/<path>/<subdirectory>`.
2. Otherwise, the owner's entry under `plugins`: `<base>/<path>`.
3. Otherwise, the default register gives the kind's directory and subdirectory: `<base>/<path>/<subdirectory>`, where `<path>` is that directory's `path` if the project file has an entry for it, and otherwise the directory's name.

Then apply the kind's type folders, if it has them ([repository.md](repository.md#computing-a-path)). A plugin needs only general knowledge of its peers' default directories for step 3. It must not read peers' configs to find them.

`working/`, `.project.yml` and `.schemes.yml` are always at the root, never under `base`.

## Creating the project file

A plugin that's about to write and finds no project file:

1. **Checks its own config for a project ID.** A config from before the project file existed may still hold one, under its older key `project_id`. If it does, the plugin **stops** (`project-id-in-config`). It reports the ID and asks the architect to create the project file by hand ([migration](#migrating-an-existing-project)), or to run `sullivan init`. It never generates a new ID in that case. It never reads another plugin's config, and never adopts an ID from one. Sullivan is the one exception: it checks every older plugin config ([below](#only-sullivan-reads-older-plugin-configs)).
2. Otherwise, it **creates the project file holding only `version` and `project-id`**: the version of the specification it implements, and a new UUID v4. It takes the project lock, then creates the file exclusively (`O_CREAT | O_EXCL`, Python's `"x"` mode). If the file already exists, another plugin won the race: the plugin reads that file and uses its `project-id`.
3. Records itself under `plugins` (below).

A plugin that only reads, such as a check run with `--check`, never creates the project file. A writer that isn't a plugin (the Workbench) never creates it either: it refuses to write, and points the person to `sullivan init`.

### Only Sullivan reads older plugin configs

The project file is the only way a plugin learns anything about its peers. A plugin reads its own config and the project file, and nothing else of its peers'. This keeps each plugin decoupled: none of them needs to know the names or keys of another plugin's config. The one exception is the ID counters: a writer that isn't the owner allocates IDs against the owner's `id-counters` ([identity.md](identity.md#allocating-an-id)).

Only Sullivan reads the older plugin configs, to help migrate a project: `sullivan init`, and Sullivan's writers before they create a project file. It reads `.needs.yml`, `.chesterton.yml`, `.cerberus.yml` and `.risks.yml`, and uses them for two things only: to report every `project_id` it finds (and stop, as in step 1, with `project-id-in-config`), and, in `sullivan init` only, to map existing output folders to `directories.<name>.path` overrides. It never adopts an ID from them, and never changes them. The list is closed: no new names are added to it.

**The trade-off.** In a project with no project file, where only a peer's config holds a `project_id`, a plugin that runs first doesn't see that ID. It creates a project file with a new ID, and the project then has two. To avoid this, create the project file before running any other plugin on an existing project: migrate by hand, or run `sullivan init`, which stops and reports every ID it finds. Sullivan's writers stop the same way, so Sullivan running first never gives a project a second ID. The [drift fixtures](../fixtures/drift/) show what each plugin does.

## Editing the project file

- **Under the project lock.** Every change to the project file takes an exclusive lock on the root folder itself, the same lock used for ID allocation ([identity.md](identity.md#allocating-an-id)). No lock file is left behind. Windows has no lock, so don't run two writers at once there.
- **Atomic save.** Write the new content to a uniquely named temporary file in the root, then rename it over `.project.yml`.
- **Targeted text edits, never a re-dump.** Change only the lines you own, as text, so that comments, key order, blank lines and line endings that people or other plugins wrote survive. Never load the file and write the whole YAML back.
- **Edit only what you own:**

| Who | May write |
| -- | -- |
| The first plugin to run | The whole file, once, holding only `version` and `project-id` |
| Any plugin | Its own entry under `plugins`, created on its first write and updated when its version or paths change |
| Sullivan (`sullivan init`) | `version`, `project-name`, `base`, `directories` and `assessments`, and only lines it added itself or that are missing. It never overwrites a value it didn't write, except when it moves the file to a new major version |
| The architect | Anything. Changing `project-id` by hand orphans every artefact stamped with the old value |

## Versioning

- **The specification is versioned `"MAJOR.MINOR"`, one version per release.** The project file's `version` is the version of the specification that introduced its keys: `"2.0"` for this one. Each kind's definition has a version of its own, an integer, which artefacts record in their provenance.
- **A minor version** only adds optional keys. A reader that ignores keys it doesn't recognise reads any `2.x` file.
- **A tool that implements an older version than the project file's** reads the project, but doesn't write the project file. It tells the person to update the tool (`newer-project-file`).
- **A major version** changes keys or meanings, so it's never read as another major version.

### A 1.x project file

Version 1.x used snake_case keys (`project_id`, `project_name`, `data_files`), and a file without `version` is version 1.0. Version 1.1 is defined at the `v1.1` tag of this repository.

- **A 2.0 plugin that finds a 1.x project file reads it under the 1.1 rules**, so it finds the project ID under `project_id`. It may write artefacts, stamped with that ID. It doesn't write the project file, its own `plugins` entry included, and it tells the person to run `sullivan init` to move the project to 2.0 (`older-project-file`).
- **Moving a project file from 1.x to 2.0 is Sullivan's job alone.** Under the project lock, with targeted edits, `sullivan init`:
  1. renames each snake_case key to kebab-case (`project_id` to `project-id`, `project_name` to `project-name`, `data_files` to `data-files`), keeping each value and every comment;
  2. sets `version: "2.0"`.
- **A 1.1 plugin can't read a 2.0 project file.** 1.1 promised that every major version keeps `project_id`, and 2.0 renames it. So before it moves a project, Sullivan lists the plugins recorded under `plugins`, warns that any still on 1.1 will no longer find the project ID, and moves the file only when the architect confirms.

## Plugin configs

A plugin's own config (`.needs.yml`, `.chesterton.yml` and so on) keeps its ID counters and its private settings. It never holds the project ID or paths: those come only from the project file.

- **Its keys are kebab-case**, like every other key.
- **The counters are always `id-counters`,** one integer per ID code. It's the one key the specification fixes in a plugin's config, because a writer that isn't the owner allocates against it.
- **Older keys are the plugin's to update.** A plugin that finds snake_case keys in its own config, from before 2.0, renames them, as it would bring any older file up to date.

## Migrating an existing project

Existing projects are migrated by hand. No plugin, and not `sullivan init`, moves a project ID or a file automatically. Migrate before any plugin writes, so that none of them creates a project file with a new ID ([the trade-off](#only-sullivan-reads-older-plugin-configs)). `sullivan init` collects the IDs for step 1 and makes the path overrides for step 3.

1. Collect the `project_id` values in the existing configs. If they differ (the [drift case](../fixtures/drift/)), choose the one that most artefacts carry, and treat artefacts with the other value as foreign copies to be adopted with the owner's derive or check script.
2. Create `.project.yml` with `version: "2.0"` and that ID as `project-id`.
3. Map existing output with `directories.<name>.path` overrides rather than moving files: `path: acds`, `path: adrs`, `path: cerberus` ([the overrides fixture](../fixtures/project-files/valid-overrides/)).
4. Remove `project_id` and `output_dir` (and Needs Must's `acd_output_dir`) from the plugin configs, and rename the keys left to kebab-case (`id_counters` to `id-counters`).

If a plugin finds both a project file and a `project_id` in its own config, and they're the same, it carries on and suggests removing the old key (`stale-config-key`). If they differ, it stops and reports both (`project-id-mismatch`).
