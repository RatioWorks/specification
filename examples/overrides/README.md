# Example: an existing project with path overrides

A project that Needs Must, Chesterton, Whiskey Tango and Cerberus wrote to
before the project file existed, migrated by hand
([spec/project-file.md](../../spec/project-file.md#migrating-an-existing-project)).

- `base: docs`, so every directory path is relative to `docs/`.
- ACDs, ADRs and Cerberus output stay in their old folders (`acds`, `adrs`,
  `cerberus`), mapped by `path`. No files are moved.
- The plugin configs keep their counters (`id-counters`) and private
  settings, and have no `project-id` or `output-dir`.
- `overrides.cerberus.overlay` (`aurecon`) wins over `.cerberus.yml`
  (`default`).
- `interface-specifications` is a directory the register doesn't have. It's
  valid, and a reader that doesn't know it ignores it.

What a plugin should do here:

| Plugin | Writes a new artefact of its kind to |
| -- | -- |
| Needs Must | `docs/requirements/<type folder>/`, and ACDs to `docs/acds/<type folder>/` |
| Chesterton | `docs/adrs/` |
| Whiskey Tango | `docs/risks/<type folder>/` |
| Cerberus | `docs/cerberus/controls/` |

The project ID stamped on each is `017cf7e6-145c-4e05-9607-14c55073a8b7`.
