# Examples

Sample projects and request files for testing a plugin against the family
specification ([spec/](../spec/)). Copy what you need into your own test
fixtures; there's no shared test suite.

| Example | What it shows |
| -- | -- |
| [minimal/](minimal/) | The project file a plugin creates on its first run: `version` and `project-id` only. Everything else comes from the plugin's defaults |
| [full/](full/) | A project file `sullivan init` has filled in, with every directory written out, four plugins recorded and some overrides. `working/` holds an open, a completed and a declined request |
| [overrides/](overrides/) | An existing project migrated by hand: `base: docs`, old folders mapped by `path`, peer configs without `project-id` or `output-dir`, and an unregistered directory. See its README |
| [intent/](intent/) | A written statement of intent: the overview, stakeholders, goals and quality goals in `introduction-goals/`, as `/sullivan:intent` writes them. See its README |
| [drift/](drift/) | The `PEER_CONFIGS` drift: four plugin configs, two project IDs, no project file. What each plugin does when it checks only its own config, and what `sullivan init` reports. See its README and `expected.yml` |
| [invalid/project-files/](invalid/project-files/) | Project files that must fail the schema, each with a comment saying why |
| [invalid/requests/](invalid/requests/) | Request files whose front matter must fail the schema |

The project files are dotfiles (`.project.yml`), so list them with `ls -a`.

Every valid example is checked against the JSON Schemas by this repository's
tests (`tests/test_examples.py`).
