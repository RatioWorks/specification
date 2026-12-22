# The default register

The register lists the family's directories, the kinds each one holds, and who owns them. It gives the defaults a plugin uses when the project file doesn't say otherwise, and it's what `sullivan init` writes into a project file.

The data is in [register.yml](register.yml). Where this page and the data differ, the data wins.

## Directories

| Directory | Kinds (subdirectory) | Owner | Status |
| -- | -- | -- | -- |
| `requirements/` | `requirement` | Needs Must | Agreed |
| `assumptions-constraints-dependencies/` | `acd` | Needs Must | Agreed |
| `architecture-decisions/` | `adr` | Chesterton | Agreed |
| `risks/` | `risk` | Whiskey Tango | Agreed |
| `technical-debt/` | `technical-debt` (name proposed) | Ludgate (RAT-192) | Agreed |
| `security/` | `control` (`controls/`), `threat` (`threats/`). Data files: `*.facts.json`, `*.profile.json` | Cerberus | Agreed |
| `quality-requirements/` | none yet (`quality-scenario` proposed) | Undecided (RAT-191) | Undecided |
| `assessments/` | `business-impact-assessment` (`business-impact/`) | Per kind, undecided | Directory agreed |
| `costs/` | none yet | Undecided | Undecided |
| `introduction-goals/` | `goal` (`goals/`), `quality-goal` (`quality-goals/`), `stakeholder` (`stakeholders/`). Data file: `overview.md` | Sullivan (RAT-222) | Agreed |
| `solution-strategy/` | defined in RAT-190 | Sullivan | Agreed |
| `solution-model/` | `architecture-view` (`architecture-views/`). The model's sources, read by the LikeC4 binding from the directory's root. Data files: `**/*.c4`, `likec4.config.json`, `uid-history.yml` | Eero (D45) | Agreed |
| `workflows/` | none. Business workflows, read by the BPMN binding from the directory's root. Data files: `**/*.bpmn` | Robinson (D47) | Agreed |
| `principles-concepts/` | principles and concepts, one subdirectory each (RAT-190) | Sullivan | Agreed |
| `glossary/` | defined in RAT-190 | Sullivan | Agreed |

**Not committed:** `continuity-recovery/` (expected to belong to Armageddon), `operations/` and `retirement/`. Soap Dispenser owns no directory: its output is transient, in `working/soap/`. A project may register any of these itself.

A directory may also register **data files**: files its owner writes in the directory that aren't artefacts ([repository.md](spec/repository.md#data-files)). Four directories have them today: `security/` (Cerberus's facts and profile for the solution), `introduction-goals/` (`overview.md`, the narrative of the project's purpose and context), `solution-model/` (the model's sources, and Eero's record of each uid's references) and `workflows/` (the BPMN files, which a writer keeping Robinson's published rules may write too).

**The solution model.** `solution-model/` holds the project's solution design as a model, and replaces `context-scope/`, `building-block-view/`, `runtime-view/` and `deployment-view/`, none of which registered a kind (D45). Its entry says where the model's root is (`model.root`, relative to the directory) and which binding reads it (`model.binding`). A project's existing directories of the four old names stay allowed ([repository.md](spec/repository.md#directories-not-in-the-register)). Sullivan's arc42 view maps §3, §5, §6 and §7 to the types of `architecture-view` ([solution-model.md](spec/solution-model.md)).

**Workflows.** `workflows/` holds the project's business workflows, in BPMN 2.0, and is part of the same model: the model is read from every directory whose entry has `model`, and each binding names one directory (D47). It has no kinds. A workflow is a runtime view (§6), explained by an `RTV` architecture view in `solution-model/`, which Robinson writes in Eero's kind. `sullivan init` creates the directory when Robinson is installed.

Where a directory or kind hasn't been decided, the register says so rather than guessing. RAT-190 (Sullivan), RAT-191 (§10), RAT-192 (Ludgate) and RAT-207 (Cerberus) settle the gaps.

## Kinds and ID codes

| Kind | Owner | Codes and types | Type folders | Type field |
| -- | -- | -- | -- | -- |
| `requirement` | Needs Must | `FR` functional, `UR` usability, `RR` reliability, `PR` performance, `SR` supportability, `SEC` security, `DR` data, `IR` interface, `CR` constraint, `BR` business-rule | The type name (`functional/`) | `type` |
| `acd` | Needs Must | `ASM` assumption, `CON` constraint, `DEP` dependency | The plural (`assumptions/`) | `type` |
| `adr` | Chesterton | `ADR` | None (flat) | none |
| `risk` | Whiskey Tango | `TECH` technical, `INTG` integration, `SEC` security, `COMP` compliance, `VND` vendor, `OPS` operational, `DEL` delivery | The type name (`technical/`) | `category` (holds the code) |
| `technical-debt` | Ludgate | `TD` (proposed) | To be decided | To be decided |
| `control` | Cerberus | `CTL` | None | none |
| `threat` | Cerberus | To be settled by Cerberus (`THR` proposed) | None | To be settled |
| `goal` | Sullivan | `GOAL` | None | none |
| `quality-goal` | Sullivan | `QG` | None | none |
| `stakeholder` | Sullivan | `STK` | None | none |
| `architecture-view` | Eero | `CTX` context, `BBV` building-block, `RTV` runtime, `DPV` deployment | None (a shared directory) | `type` |

**Codes.**

- Within one plugin, codes are unique, so an ID identifies its kind.
- Across plugins, one code is shared today: `SEC` is both a requirement and a risk. That's safe because a reference across kinds is always qualified (`requirement/SEC-0001`, `risk/SEC-0001`; see [identity.md](spec/identity.md#references)).
- A new code should avoid every code in this table. `REQ` is reserved and unused, because it reads as "requirement".

**Reserved kind names.** `element`, `deployment` and `workflow` name the solution model's nodes in references (`element/<fqn>`, `workflow/<fqn>`), so no kind may take any of them ([identity.md](spec/identity.md#model-references)).

## Plugin names

`needs`, `chesterton`, `whiskey-tango`, `cerberus`, `ludgate`, `armageddon`, `soap-dispenser`, `sullivan`, `eero` and `robinson`. A plugin's name is its `working/<plugin>/` directory and its key in the project file. It must never be the same as a kind name, singular or plural.

## Changing the register

The register changes through Sullivan. To add a kind or directory:

1. Check it against the rules in [repository.md](spec/repository.md).
2. Choose codes that clash with none in use.
3. Add it to `register.yml` and this page, with its status.

A project can add directories and kinds of its own in its project file without changing the register.
