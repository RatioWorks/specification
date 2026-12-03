# Example: a statement of intent

A project with only its statement of intent written: what `/sullivan:intent`
produces in `introduction-goals/` (RAT-222). Peers can copy it into their tests
to read goals, quality goals and stakeholders, and to resolve references to
them (`goal/GOAL-0001`, `stakeholder/STK-0002`).

| Path | What it is |
| -- | -- |
| `introduction-goals/overview.md` | The data file: the project's purpose and context. No `id` or `uid` |
| `introduction-goals/stakeholders/` | Three `stakeholder` artefacts, role before person |
| `introduction-goals/goals/` | Three `goal` artefacts, as purpose, advantage and metric. They cite stakeholders |
| `introduction-goals/quality-goals/` | Three `quality-goal` artefacts, as concrete scenarios, ranked 1 to 3 |
| `*/_format.md` | The format Sullivan publishes for each kind |
| `.sullivan.yml` | Sullivan's ID counters |
| `.project.yml` | Written by `init`, with Sullivan's entry recording the paths of its kinds |

Every file was written by Sullivan's scripts, not by hand. When the fields of
a kind change, regenerate the example the same way, in a scratch directory
outside the plugin, and copy it back: tests check the `_format.md` files
against `scripts/intent.py`.

Coverage reports §1 of the arc42 view as covered, with no broken references.
