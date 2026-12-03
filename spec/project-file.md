# The project file: `.project.yml`

The project file sits at the root of the project repository and is called `.project.yml`. It's the only home of the project ID, and the only authority for where each directory is. Its schema is [schemas/project-file.schema.json](../schemas/project-file.schema.json), and [examples/](../examples/) has four sample projects.

It's called **the project file**, never "the profile".

## A gradient, not a switch

The first plugin to run in a project creates the project file, and that file holds only `project_id`. Every other key is optional. A project with one plugin and a one-line project file is valid, and so is one that `sullivan init` has filled in completely. Plugins work the same way across that range:

```yaml
# The smallest valid project file
project_id: 7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13
```

```yaml
# A full one (abridged; see examples/full/.project.yml)
version: "1.1"
project_id: 7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13
project_name: PDS Data Gateway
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
    data_files: ["*.facts.json", "*.profile.json"]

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
| `project_id` | **yes** | The first plugin to run | The project's UUID, stamped on every artefact as `project-id`. Never changed |
| `version` | no | `sullivan init`, or the architect | The project file's version, `"MAJOR.MINOR"`. Absent means `"1.0"`. A 1.0 file is read the same way as a 1.1 file |
| `project_name` | no | `sullivan init`, or the architect | A name for people |
| `base` | no | `sullivan init`, or the architect | The folder that directory paths are relative to, relative to the root. Default `.` |
| `directories` | no | `sullivan init`, or the architect | The directories, written out in full (below) |
| `plugins` | no | Each plugin, its own entry only | What each plugin recorded about itself on its first write (below) |
| `overrides` | no | The architect | Settings that override a plugin's own config, by plugin (below) |

Keys use `snake_case`, like the plugins' own configs. Directory, kind and plugin names are lower-kebab-case. Front matter in artefacts uses kebab-case (`project-id`), as before.

### `directories`

One entry per directory, keyed by the directory's name in the register ([register.md](../register.md)). `sullivan init` writes every key out in full, so a reader never has to know the defaults:

| Key | Meaning |
| -- | -- |
| `path` | Where the directory is, relative to `base`. Defaults to the directory's name. An existing project maps old locations here, such as `path: adrs` |
| `owner` | The plugin that owns the directory's kinds, or `null` when undecided or when the kinds have different owners |
| `kinds` | Each kind the directory holds, mapped to its subdirectory: `.` for a directory that holds one kind, otherwise the kind's subdirectory |
| `materialisations` | Names registered as materialisations in this directory, in addition to the reserved ones ([repository.md](repository.md#local-materialisations)) |
| `data_files` | Name patterns of the data files the owner keeps at the top of this directory ([repository.md](repository.md#data-files)), such as `"*.facts.json"`. Added in 1.1. Defaults to the register's |

The owner declares the layout beneath a kind's directory (its type folders) in its published format. It isn't in the project file.

A project may add directories and kinds that aren't in the register. A directory key the reader doesn't know isn't an error.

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

### `overrides`

```yaml
overrides:
  chesterton:
    architect: Jane Citizen
  cerberus:
    overlay: aurecon
```

Each entry holds keys from that plugin's own config, and they take precedence over the plugin's config. A plugin reads only its own entry and ignores keys it doesn't recognise. `overrides` can't set a plugin's ID counters or its paths: counters stay in the plugin's config, and paths are set in `directories`.

## Reading the project file

- **The root** is the folder that holds `.project.yml`: the `--root` a script is given, otherwise `$CLAUDE_PROJECT_DIR`, otherwise the current directory.
- **Ignore keys you don't recognise**, at every level. A newer minor version may add them.
- **Precedence:** the project file, then the plugin's own config, then built-in defaults.
- **`project_id`** must be a canonical UUID. A value that's present but malformed is an error. Never replace it, because that would orphan every artefact already stamped with it. Return it lower-cased.

### Where a kind lives

To find the directory of any kind, your own or a peer's:

1. The `directories` entry whose `kinds` includes the kind: `<base>/<path>/<subdirectory>`.
2. Otherwise, the owner's entry under `plugins`: `<base>/<path>`.
3. Otherwise, the default register gives the kind's directory and subdirectory: `<base>/<path>/<subdirectory>`, where `<path>` is that directory's `path` if the project file has an entry for it, and otherwise the directory's name.

Then apply the owner's type folders, if the kind has them ([repository.md](repository.md#computing-a-path)). A plugin needs only general knowledge of its peers' default directories for step 3. It must not read peers' configs to find them.

`working/` and `.project.yml` are always at the root, never under `base`.

## Creating the project file

A plugin that's about to write and finds no project file:

1. **Checks its own config for a project ID.** If its own config holds a `project_id`, it **stops**. It reports the ID and asks the architect to create the project file by hand ([migration](#migrating-an-existing-project)), or to run `sullivan init`. It never generates a new ID in that case. It never reads another plugin's config, and never adopts an ID from one.
2. Otherwise, it **creates the project file holding only `project_id`**, a new UUID v4. It takes the project lock, then creates the file exclusively (`O_CREAT | O_EXCL`, Python's `"x"` mode). If the file already exists, another plugin won the race: the plugin reads that file and uses its `project_id`.
3. Records itself under `plugins` (below).

A plugin that only reads, such as a check run with `--check`, never creates the project file.

### Only Sullivan reads older plugin configs

The project file is the only way a plugin learns anything about its peers. A plugin reads its own config and the project file, and nothing else of its peers'. This keeps each plugin decoupled: none of them needs to know the names or keys of another plugin's config.

Only Sullivan (`sullivan init`) reads the older plugin configs, to help migrate a project. It reads `.needs.yml`, `.chesterton.yml`, `.cerberus.yml` and `.risks.yml`, and uses them for two things only: to report every `project_id` it finds (and stop, as in step 1), and to map existing output folders to `directories.<name>.path` overrides. It never adopts an ID from them, and never changes them. The list is closed: no new names are added to it.

**The trade-off.** In a project with no project file, where only a peer's config holds a `project_id`, a plugin that runs first doesn't see that ID. It creates a project file with a new ID, and the project then has two. To avoid this, create the project file before running any other plugin on an existing project: migrate by hand, or run `sullivan init`, which stops and reports every ID it finds. The [drift example](../examples/drift/) shows what each plugin does.

## Editing the project file

- **Under the project lock.** Every change to the project file takes an exclusive lock on the root folder itself, the same lock used for ID allocation ([identity.md](identity.md#allocating-an-id)). No lock file is left behind. Windows has no lock, so don't run two writers at once there.
- **Atomic save.** Write the new content to a uniquely named temporary file in the root, then rename it over `.project.yml`.
- **Targeted text edits, never a re-dump.** Change only the lines you own, as text, so that comments, key order, blank lines and line endings that people or other plugins wrote survive. Never load the file and write the whole YAML back.
- **Edit only what you own:**

| Who | May write |
| -- | -- |
| The first plugin to run | The whole file, once, holding only `project_id` |
| Any plugin | Its own entry under `plugins`, created on its first write and updated when its version or paths change |
| Sullivan (`sullivan init`) | `version`, `project_name`, `base` and `directories`, and only lines it added itself or that are missing. It never overwrites a value it didn't write |
| The architect | Anything. Changing `project_id` by hand orphans every artefact stamped with the old value |

## Versioning

- Only the project file is versioned. The version is `"MAJOR.MINOR"`, and this specification is version 1.1. There's no family version, and provenance blocks don't record a specification version.
- **A minor version** only adds optional keys. A reader that ignores keys it doesn't recognise reads any `1.x` file.
- **A major version** may change meanings. A plugin that finds a major version it doesn't know warns once, still reads `project_id` (which every version keeps, with the same meaning), and uses its own defaults for everything else. It doesn't refuse to run.

## Plugin configs

A plugin's own config (`.needs.yml`, `.chesterton.yml` and so on) keeps its ID counters and its private settings. It loses `project_id` and `output_dir` (and Needs Must's `acd_output_dir`). The project ID and paths come only from the project file.

## Migrating an existing project

Existing projects are migrated by hand. No plugin, and not `sullivan init`, moves a project ID or a file automatically. Migrate before any plugin writes, so that none of them creates a project file with a new ID ([the trade-off](#only-sullivan-reads-older-plugin-configs)). `sullivan init` collects the IDs for step 1 and makes the path overrides for step 3.

1. Collect the `project_id` values in the existing configs. If they differ (the [drift case](../examples/drift/)), choose the one that most artefacts carry, and treat artefacts with the other value as foreign copies to be adopted with the owner's derive or check script.
2. Create `.project.yml` with that `project_id`.
3. Map existing output with `directories.<name>.path` overrides rather than moving files: `path: acds`, `path: adrs`, `path: cerberus` ([the overrides example](../examples/overrides/)).
4. Remove `project_id` and `output_dir` from the plugin configs.

If a plugin finds both a project file and a `project_id` in its own config, and they're the same, it carries on and suggests removing the old key. If they differ, it stops and reports both.
