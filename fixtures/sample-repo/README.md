# The sample repository

A small, realistic project at version 2.0: the monthly close of a finance team,
moving from spreadsheets to a managed platform ([conformance.md](../../spec/conformance.md#the-sample-repository)).
It's the input to the main graph fixture (`case.yml` here, pending until the
reference implementation produces the graph), and the project the Workbench
develops and demonstrates against.

**It has no errors.** Each error case is a small repository of its own, in the
other fixtures. The checks in `tests/test_sample_repo.py` keep it that way.

| Path | What it holds |
| -- | -- |
| `repo/.project.yml` | Every directory written out, five plugins recorded, and `risk/risk` assessed under `generic-5x5` |
| `repo/.schemes.yml` | `generic-5x5@1`, copied from the library |
| `repo/.<plugin>.yml` | Each plugin's ID counters |
| `introduction-goals/` | The overview (a data file), three stakeholders, three goals and three quality goals |
| `requirements/` | Two functional requirements and one security requirement |
| `assumptions-constraints-dependencies/` | An assumption and a dependency |
| `architecture-decisions/` | Three ADRs: one superseded by another, and one proposed |
| `risks/` | Two risks, rated under the scheme, one with a residual stage |
| `security/controls/` | One control, addressed by an ADR and a risk |
| `working/` | An open, a completed and a declined request |
| `*/_format.md` | Each kind's format, generated from its definition |

**What it covers:**

- **Every core relationship:** `parents` (to a goal, and from a sub-requirement to its parent), `related`, `supersedes` and `stakeholders`. And the plugins' own: `threatens` (risk to requirement) and `addressed-by` (control to ADR and risk).
- **A placeholder:** "Internal audit manager" in `stakeholders-pending` on GOAL-0003 and SEC-0001, and an open request to record the role.
- **Every lifecycle category:** proposed (draft), active (agreed, approved, accepted, open, mitigated, confirmed), done (a verified requirement) and retired (a dropped quality goal, a superseded ADR).
- **Stored derived values:** each risk's `rating` and `tier`, and `residual-rating` and `residual-tier`, computed by the scheme.
- **A reference to another project:** SEC-0001 cites the group security baseline, `4d2f6b1e-8a3c-4f5e-9b7d-1c0e2a3f4b5d/requirement/SEC-0004`.
- **One ID in two kinds:** `requirement/SEC-0001` and `risk/SEC-0001`. Only the kind tells them apart.

**Computed derived values** (`count`, `via`) aren't here: no kind's definition declares one. The `derive/` and `graph/` fixtures cover them, with definitions of their own.
