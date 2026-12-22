# The sample repository

A small, realistic project at version 2.0: the monthly close of a finance team,
moving from spreadsheets to a managed platform ([conformance.md](../../spec/conformance.md#the-sample-repository)).
It's the input to the main graph fixture (`case.yml` here, pending until the
core library's runner produces the graph), and the project the Workbench
develops and demonstrates against.

**It has no errors.** Each error case is a small repository of its own, in the
other fixtures. The checks in `tests/test_sample_repo.py` keep it that way.

| Path | What it holds |
| -- | -- |
| `repo/.project.yml` | Every directory written out, six plugins recorded, and `risk/risk` assessed under `generic-5x5` |
| `repo/.schemes.yml` | `generic-5x5@1`, copied from the library |
| `repo/.<plugin>.yml` | Each plugin's ID counters |
| `introduction-goals/` | The overview (a data file), three stakeholders, three goals and three quality goals |
| `requirements/` | Two functional requirements and one security requirement |
| `assumptions-constraints-dependencies/` | An assumption and a dependency |
| `architecture-decisions/` | Three ADRs: one superseded by another, and one proposed |
| `risks/` | Two risks, rated under the scheme, one with a residual stage |
| `security/controls/` | One control, addressed by an ADR and a risk |
| `solution-model/` | The solution model in LikeC4 (`model.c4`, `likec4.config.json`, data files), and two architecture views: CTX-0001, presenting its one view, and RTV-0001, presenting the workflow |
| `workflows/` | One business workflow in BPMN 2.0, `daily-reconciliation.bpmn`, a data file Robinson owns |
| `working/` | An open, a completed and a declined request |
| `*/_format.md` | Each kind's format, generated from its newest definition |
| `../model.json`, `../workflows.json` | The model's nodes, as the LikeC4 and BPMN bindings give them: the case's `input.model` |

**What it covers:**

- **Every core relationship:** `parents` (to a goal, and from a sub-requirement to its parent), `related`, `supersedes` and `stakeholders`. And the plugins' own: `threatens` (risk to requirement) and `addressed-by` (control to ADR and risk).
- **A placeholder:** "Internal audit manager" in `stakeholders-pending` on GOAL-0003 and SEC-0001, and an open request to record the role.
- **Every lifecycle category:** proposed (draft), active (agreed, approved, accepted, open, mitigated, confirmed), done (a verified requirement) and retired (a dropped quality goal, a superseded ADR).
- **Stored derived values:** each risk's `rating` and `tier`, and `residual-rating` and `residual-tier`, computed by the scheme.
- **A reference to another project:** SEC-0001 cites the group security baseline, `4d2f6b1e-8a3c-4f5e-9b7d-1c0e2a3f4b5d/requirement/SEC-0004`.
- **The solution model:** links to an element (FR-0001 `allocated-to` the reconciliation engine, STK-0002 `represented-by` an actor), to a deployment node (ADR-0003 `affects` the evidence storage), a placeholder for a part not yet modelled (FR-0002's `elements-pending`), and an architecture view `scoped-to` the close platform. The general ledger has no uid, so it's keyed `element:ledger`. Four artefacts reached version 2 of their definitions by the update that added the link. The rest reached it by `migrate` on 18 December, which records the new version and a change-log row where the kind keeps one, so every artefact is at its kind's newest definition and none is `older-definition`.
- **A business workflow** (D47): daily bank reconciliation, in the close platform's pool, with a lane for the reconciliation engine and one for the financial controller, each naming its element with `ratio:element`. Five named steps are nodes, and an unnamed merge gateway isn't. FR-0001 is `allocated-to` the matching step, and reached `requirement@3` by that update. RTV-0001 presents the workflow: Robinson wrote it in Eero's kind (`writer: robinson 0.1.0`), and it has no scope, because no one element contains both lanes' elements. The other artefacts of the kinds that gained `workflow` reached their new versions by `migrate` on 22 December, so none is `older-definition`.
- **One ID in two kinds:** `requirement/SEC-0001` and `risk/SEC-0001`. Only the kind tells them apart.

**Computed derived values** (`count`, `via`) aren't here: no kind's definition declares one. The `derive/` and `graph/` fixtures cover them, with definitions of their own.
