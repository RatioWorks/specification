# The `PEER_CONFIGS` drift

Before the project file, each plugin adopted a project ID from a different list
of peer configs:

| Plugin | Adopted project_id from |
| -- | -- |
| Needs Must | `.cerberus.yml`, `.risks.yml` |
| Cerberus | `.needs.yml`, `.risks.yml` |
| Chesterton | `.needs.yml`, `.cerberus.yml`, `.risks.yml` |
| Whiskey Tango | `.needs.yml`, `.cerberus.yml`, `.chesterton.yml` |

So the order the plugins first ran in decided whether a project ended up with
one ID or two. Here Chesterton ran first and generated
`ce0c6039-…`. Needs Must didn't read `.chesterton.yml`, so it generated
`c9f5f281-…`. Whiskey Tango and Cerberus then adopted that from `.needs.yml`.
The ADRs and every other artefact now carry different project IDs, as if they
came from different projects.

## What each plugin does now

There's no `.project.yml`. Under the specification, a plugin checks **only its
own config** for a `project_id`, never another plugin's
([spec/project-file.md](../../spec/project-file.md#creating-the-project-file)).
The cases here state it as fixtures: each plugin that finds an ID in its own
config is refused (`project-id-in-config`), and so is Sullivan, which checks
every older config, and a writer that isn't a plugin is
refused (`no-project-file`). Two more cases show a project file beside an older
config that still holds an ID: the same ID (`stale-config-key`), and a
different one (`project-id-mismatch`).

| Plugin | Checks | Finds | When it's about to write |
| -- | -- | -- | -- |
| Needs Must | `.needs.yml` | `c9f5f281-…` | Stops, reports the ID, and asks the architect to create the project file |
| Chesterton | `.chesterton.yml` | `ce0c6039-…` | Stops, the same way |
| Whiskey Tango | `.risks.yml` | `c9f5f281-…` | Stops, the same way |
| Cerberus | `.cerberus.yml` | `c9f5f281-…` | Stops, the same way |
| Any other plugin (Ludgate, Armageddon, Soap Dispenser) | its own config, which holds no ID | nothing | Creates `.project.yml` with a **new** project ID |
| Sullivan (`sullivan init`) | all four older configs | both IDs | Stops (exit 3), reports every ID, and writes nothing |
| Sullivan's writers | all four older configs | both IDs | Stops (`project-id-in-config`), reports every ID, and writes nothing |

A plugin that stops never adopts the ID it found and never generates a new one.
Each one sees only its own ID, so none of them can tell the project has two:
only `sullivan init` reports both.

The last plugin row is the trade-off the specification accepts in return for
keeping plugins decoupled. If a plugin with no config of its own writes first,
the project gets a third ID. So migrate first.

## Fixing it

Run `sullivan init` to see every ID, or read the configs. Choose the ID most
artefacts carry (`c9f5f281-…`), create `.project.yml` with it, and adopt the
ADRs with Chesterton's check and derive scripts.
