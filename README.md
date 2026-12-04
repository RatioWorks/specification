# The Ratioworks family specification

**Version 2.0, draft.** Not in force: version 1.1 is, at the [`v1.1` tag](https://github.com/RatioWorks/specification/tree/v1.1). Version 2.0 is released when the reference implementation, Needs Must, passes its fixtures. The project file's `version` is the version of the specification that introduced its keys (see [versioning](spec/project-file.md#versioning)).

**Status.** First issue, 30 Nov 2026 (RAT-188). It replaces the Linear document *Cerberus: interop, identity and request conventions*, which was its seed, and takes identity from *Document ID mechanism* (Needs Must). Where they differ from this specification, this specification wins.

The plugins of the Ratioworks family (Needs Must, Chesterton, Whiskey Tango, Cerberus, Ludgate, Armageddon, Soap Dispenser and Sullivan) share one project repository. This specification is what they agree on. Each plugin works on its own and needs to build in only three things from it:

1. how to read the project file, `.project.yml` ([project-file.md](spec/project-file.md))
2. the identity and reference conventions ([identity.md](spec/identity.md))
3. the request header ([requests.md](spec/requests.md))

Everything else a plugin learns from the project file as data, or from the formats that other plugins publish ([formats.md](spec/formats.md)).

## Contents

| Document | What it covers |
| -- | -- |
| [repository.md](spec/repository.md) | The repository model, its five rules, and local materialisations |
| [register.md](register.md) | The default register of directories and kinds, and who owns them. The data is in [register.yml](register.yml) |
| [project-file.md](spec/project-file.md) | The project file: its keys, how it's created and edited, precedence, versioning and migration |
| [identity.md](spec/identity.md) | `id`, `uid`, `project-id`, `derived-from` and `kind`, ID allocation, the copy rule and references |
| [provenance.md](spec/provenance.md) | The provenance block, `updated-by`, and an artefact's version |
| [serialisation.md](spec/serialisation.md) | How front matter and body are written: parsing the same in YAML 1.1 and 1.2, updates that change only what's changing, the canonical form, the top heading and body fields |
| [requests.md](spec/requests.md) | `working/`, request files and their fixed header, and the request lifecycle |
| [definitions.md](spec/definitions.md) | Each kind's definition: its keys, the envelope, fields and the schema subset, body fields, common fields, enumerated fields and the lifecycle, link fields and placeholders, derived values, defaults and assessments |
| [assessment-schemes.md](spec/assessment-schemes.md) | Assessment schemes: scales, factors, stages, the output and tiers, what an artefact stores, `.schemes.yml`, and moving to a new scheme |
| [versions.md](spec/versions.md) | The specification's version, definition versions and scheme versions; reading newer artefacts and migrating older ones |
| [writer-operations.md](spec/writer-operations.md) | The seven operations every writer implements, their shared contract, and the change log |
| [graph.md](spec/graph.md) | The graph format: nodes, edges, layers, and how graphs are compared |
| [conformance.md](spec/conformance.md) | Fixtures, `case.yml`, runners, the sample repository, and where expected outputs come from |
| [formats.md](spec/formats.md) | `_format.md`, each kind's format in the project, generated from its definition |
| [schemas/project-file.schema.json](schemas/project-file.schema.json) | JSON Schema for `.project.yml` |
| [schemas/request-header.schema.json](schemas/request-header.schema.json) | JSON Schema for a request file's front matter |

Outside the specification, but in this repository:

- [examples/](examples/): example project files and request files for peers' tests.
- [tests/](tests/): the checks that the specification agrees with itself: the register and its page, the schemas, the examples, and every relative link. Implementations don't import them.

Outside this repository:

- [views/arc42.yml](https://github.com/brettgullan/sullivan/blob/main/views/arc42.yml), in Sullivan: Sullivan's arc42 view, which maps the directories to arc42 §1–12. It isn't part of the specification, and no project repository stores it.

## Principles

1. **Artefacts are the interface, not skills.** Each plugin owns its kinds. Any plugin can read them, and writes go through the owner.
2. **Skills know domains, not other skills.** A plugin knows that requirements, risks and ADRs exist. It doesn't know or assume which skill, if any, manages them.
3. **Skill-to-skill invocation is a convenience.** It's model-mediated, so nothing critical depends on it. The file is the contract.
4. **Links are one-way by default.** An artefact cites what it depends on, and back-links are found by query. A plugin that needs a strict audit trail may also write back-links, but only in its own artefacts.
5. **Working files are transient.** Everything in `working/` should eventually be redundant, with its content carried into formal artefacts.
6. **Humans decide.** People accept risks, approve ADRs and approve requirements. Plugins propose.
7. **Surface, don't resolve.** A plugin reports conflicts and gaps to the architect and to the owner. It doesn't fix another domain's artefacts.
8. **IDs are immutable once issued**, and never reused.
9. **Each plugin works on its own first.** A project with one plugin and no project file is valid. Being in a team is a gradient, not a switch.

## Words used here

| Term | Meaning |
| -- | -- |
| **artefact** | A formal file a plugin writes, with identity (`id`, `uid`, `project-id`) in its front matter |
| **kind** | A named class of artefact, such as `requirement`, `adr` or `control`. Each kind has exactly one owner |
| **type** | A sub-class within a kind, such as `functional` for a requirement. It decides the artefact's sub-directory, if the kind has sub-directories |
| **owner** | The plugin that writes a kind. Only the owner creates or changes its artefacts |
| **directory** | A top-level directory of the repository, named after the class of artefact it holds |
| **the project file** | `.project.yml` at the repository root. Never "the profile": that's a Cerberus term |
| **materialisation** | A derived file kept inside the directory it summarises, such as `index.md` or `_format.md` |
| **data file** | A file an owner keeps at the top of its directory that isn't an artefact, such as Cerberus's facts file. Not derived, so it's committed and never regenerated |
| **request** | A file in `working/<domain>/` asking a domain's owner to create an artefact |

The words **must**, **must not**, **should** and **may** carry their usual specification meanings.

## Change log

| Version | Date | Change |
| -- | -- | -- |
| 1.0 | 2026-11-30 | First issue (RAT-188) |
| 1.1 | 2026-11-30 | Data files: non-artefact files an owner keeps at the top of its directory, registered by name pattern (`data_files`, optional in the project file). Rule 4 allows them. Cerberus's `fact` and `profile` kinds become data files (`*.facts.json`, `*.profile.json`), so `security/` has two kinds, `control` and `threat` (RAT-207) |
| 1.1 | 2026-12-01 | Creating the project file: a plugin checks only its own config for a `project_id`, never another plugin's. Only Sullivan reads older plugin configs, to report IDs and map paths during migration. States the trade-off, and the drift example now gives each plugin's behaviour. No change to the project file's keys (RAT-218) |
| 1.1 | 2026-12-01 | Clarification, no change in behaviour: each kind's format belongs to its owner, published in `_format.md`. Sullivan's schemas cover only the project file and the request header |
| 1.1 | 2026-12-01 | `introduction-goals/` gets its kinds: `goal` (`GOAL`), `quality-goal` (`QG`) and `stakeholder` (`STK`), one subdirectory each, and the data file `overview.md`. A markdown data file is registered by its exact name and never has `id` or `uid`. No change to the project file's keys (RAT-222) |
| 1.1 | 2026-12-04 | Moved from Sullivan to the specification repository (D22). `identity.md`'s provenance example now shows `plugin` as one string (`plugin: needs v0.2.0`), as the writers write it (D6). No change to the project file's keys (RAT-249) |
| 2.0 | draft | Every key is kebab-case, plugin configs included: `project-id`, `project-name`, `data-files`, `id-counters` and the register's keys (D11, D24). The project file requires `version`, now `"2.0"`, and gains `assessments` (D21). A 2.0 plugin reads a 1.x project file under 1.1 and doesn't write it. Only Sullivan moves it to 2.0, once the architect confirms (D22, D24). Every artefact must have `kind` and `uid`, and every stored reference is qualified; a bare ID is reported (D11, D13). New pages: serialisation (D5) and provenance (D6, D19). Requests form a separate layer in a graph (D13). The root's dot-directories are ignored, and no index is kept in the repository (D17). New page: definitions, one file per version in `kinds/<kind>/<n>.yml` (D9–D16, D19, D21). `_format.md` is generated from the definition alone (D10, D20). New page: assessment schemes, with `.schemes.yml` and the fixed tier scale (D21). New pages: versions (D19), writer operations and the standard change log (D20), the graph format (D17, D18), and conformance (D18) (RAT-251) |
