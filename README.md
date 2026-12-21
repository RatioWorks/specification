# The Ratio specification

**Version 2.2, in force, at the [`v2.2` tag](https://github.com/RatioWorks/specification/tree/v2.2).** It was released when the core library passed every fixture, with none pending ([conformance.md](spec/conformance.md#where-expected-outputs-come-from)). Version 2.1 stays at the [`v2.1` tag](https://github.com/RatioWorks/specification/tree/v2.1), 2.0 at the [`v2.0` tag](https://github.com/RatioWorks/specification/tree/v2.0), and 1.1 at the [`v1.1` tag](https://github.com/RatioWorks/specification/tree/v1.1). The project file's `version` is the version of the specification that introduced its keys ([versions.md](spec/versions.md)).

The Ratio plugins (Needs Must, Chesterton, Whiskey Tango, Cerberus, Ludgate, Armageddon, Soap Dispenser and Sullivan) and the Workbench share one project repository of Markdown artefacts with YAML front matter. This specification is what they agree on. No implementation owns it: it holds prose, data and fixtures, and no code. Why each rule is as it is, is recorded in [docs/decisions.md](docs/decisions.md).

**History.** First issued in Sullivan on 30 Nov 2026 (RAT-188), replacing the Linear document *Cerberus: interop, identity and request conventions*, and taking identity from Needs Must's *Document ID mechanism*. Moved to this repository at version 1.1. Version 2.0 comes from reconciling the plugins with the Workbench's artefact model.

## What an implementation builds in

Every implementation, plugin or Workbench, Python or TypeScript, builds in:

1. **the project file**: how to read it, and where each kind lives ([project-file.md](spec/project-file.md));
2. **identity and references**: identity fields, ID allocation and qualified references ([identity.md](spec/identity.md));
3. **reading definitions**: each kind's definition, as data ([definitions.md](spec/definitions.md)).

A **writer** also builds in serialisation ([serialisation.md](spec/serialisation.md)), provenance ([provenance.md](spec/provenance.md)) and the writer operations ([writer-operations.md](spec/writer-operations.md)), and passes the fixtures for them ([conformance.md](spec/conformance.md)). A plugin that asks another domain for an artefact writes a request ([requests.md](spec/requests.md)). A tool that indexes the repository produces the graph ([graph.md](spec/graph.md)).

Everything else, an implementation learns as data: from the project file, the register, each kind's definition and the assessment schemes.

## Contents

**The repository and the project**

| Document | What it covers |
| -- | -- |
| [repository.md](spec/repository.md) | The repository model and its five rules, computing a path, ownership, which files are artefacts, files that tools generate, data files, the files at the root, and `working/` |
| [project-file.md](spec/project-file.md) | The project file: its keys, how it's created and edited, versioning, 1.x project files, plugin configs and migration |
| [register.md](register.md) | The default register of directories and kinds, and who owns them. The data is in [register.yml](register.yml) |
| [requests.md](spec/requests.md) | `working/`, request files and their fixed header, the request lifecycle, and requests in a graph |

**Artefacts**

| Document | What it covers |
| -- | -- |
| [identity.md](spec/identity.md) | `id`, `uid`, `project-id`, `derived-from` and `kind`, ID allocation, the copy rule, and references |
| [provenance.md](spec/provenance.md) | The provenance block, `updated-by`, and an artefact's version |
| [serialisation.md](spec/serialisation.md) | Front matter that parses the same in YAML 1.1 and 1.2, updates that change only what's changing, the canonical form, the top heading and body fields |
| [definitions.md](spec/definitions.md) | Each kind's definition: its keys, the envelope, fields and the schema subset, body and common fields, enumerated fields and the lifecycle, link fields and placeholders, derived values, defaults and assessments |
| [assessment-schemes.md](spec/assessment-schemes.md) | Scales, factors, stages, the output and tiers, what an artefact stores, `.schemes.yml`, and moving to a new scheme |
| [formats.md](spec/formats.md) | `_format.md`, each kind's format in the project, generated from its definition |

**Writing, reading and conforming**

| Document | What it covers |
| -- | -- |
| [writer-operations.md](spec/writer-operations.md) | The operations every writer implements, `attach` and `detach` included, their shared contract, and the change log |
| [versions.md](spec/versions.md) | The specification's version, definition versions and scheme versions; reading newer artefacts and migrating older ones |
| [graph.md](spec/graph.md) | The graph format: nodes, edges, layers, and how graphs are compared |
| [solution-model.md](spec/solution-model.md) | The solution model: bindings and the model-node format, model references, links to the model, architecture views and their checks |
| [conformance.md](spec/conformance.md) | Fixtures, `case.yml`, runners, the sample repository, and where expected outputs come from |

**Data**

| File | What it is |
| -- | -- |
| [register.yml](register.yml) | The default register |
| [relationships.yml](relationships.yml) | The relationship vocabulary: each relationship a link field may record, and its inverse |
| [issues.yml](issues.yml) | Every issue code and its level |
| [kinds/](kinds/) | Each kind's definition, `kinds/<kind>/<n>.yml`, one file per version. [CODEOWNERS](.github/CODEOWNERS) says who approves a change to each |
| [schemes/](schemes/) | The library of neutral assessment schemes, `schemes/<name>/<n>.yml` |
| [schemas/project-file.schema.json](schemas/project-file.schema.json) | JSON Schema for `.project.yml` |
| [schemas/request-header.schema.json](schemas/request-header.schema.json) | JSON Schema for a request file's front matter |
| [schemas/relationships.schema.json](schemas/relationships.schema.json) | JSON Schema for `relationships.yml` |
| [schemas/issues.schema.json](schemas/issues.schema.json) | JSON Schema for `issues.yml` |
| [schemas/definition.schema.json](schemas/definition.schema.json) | The definition meta-schema: what a valid definition is |
| [schemas/scheme.schema.json](schemas/scheme.schema.json) | The scheme meta-schema: what a valid assessment scheme is |
| [schemas/schemes-file.schema.json](schemas/schemes-file.schema.json) | JSON Schema for a project's `.schemes.yml` |
| [schemas/graph.schema.json](schemas/graph.schema.json) | JSON Schema for a repository's graph |
| [schemas/case.schema.json](schemas/case.schema.json) | JSON Schema for a fixture's `case.yml` |
| [schemas/model.schema.json](schemas/model.schema.json) | JSON Schema for the model-node format: a solution model's elements, deployment nodes and views, as a binding gives them |

Still to come in 2.0: the definitions of `threat` and `technical-debt`, once Cerberus and RAT-192 settle them, and a fixture for `path-in-plugin-tree`, deferred until a page says what a plugin's own tree is. The [definitions/](fixtures/definitions/), [schemes/](fixtures/schemes/), [project-files/](fixtures/project-files/), [requests/](fixtures/requests/), [drift/](fixtures/drift/), [ids/](fixtures/ids/), [resolve/](fixtures/resolve/), [derive/](fixtures/derive/), [artefacts/](fixtures/artefacts/), [migrate/](fixtures/migrate/), [writer/](fixtures/writer/), [serialise/](fixtures/serialise/), [update/](fixtures/update/) and [graph/](fixtures/graph/) fixtures are written, and so is the [sample repository](fixtures/sample-repo/).

Outside the specification, but in this repository:

- [tests/](tests/): the checks that the specification agrees with itself. Implementations don't import them.
- [docs/decisions.md](docs/decisions.md): the decisions behind the specification, and why.

Outside this repository:

- [views/arc42.yml](https://github.com/brettgullan/sullivan/blob/main/views/arc42.yml), in Sullivan: Sullivan's arc42 view, which maps the directories to arc42 §1–12. It isn't part of the specification, and no project repository stores it.

## Principles

1. **Artefacts are the interface, not skills.** Each kind has one owner, who defines it. Anyone can read it. Writes follow the owner's definition: the owner writes its kinds, and so may a writer that conforms to the definition, such as the Workbench. A plugin never writes another plugin's kinds: it raises a request.
2. **Skills know domains, not other skills.** A plugin knows that requirements, risks and ADRs exist. It doesn't know or assume which skill, if any, manages them.
3. **Skill-to-skill invocation is a convenience.** It's model-mediated, so nothing critical depends on it. The file is the contract.
4. **Links are one-way.** An artefact cites what it depends on, and the inverse is always derived. Writing a link never touches the file at the other end.
5. **Working files are transient.** Everything in `working/` should eventually be redundant, with its content carried into formal artefacts.
6. **Humans decide.** People accept risks, approve ADRs and approve requirements, and confirm every `manual-review` field. Plugins and models propose.
7. **Surface, don't resolve.** A plugin reports conflicts and gaps to the architect and to the owner. It doesn't fix another domain's artefacts.
8. **IDs are immutable once issued**, and never reused or renumbered.
9. **Each plugin works on its own first.** A project with one plugin and a two-line project file is valid. Being in a team is a gradient, not a switch.
10. **The files in git are the source of truth.** Indexes and graphs are derived, can be rebuilt, and are never part of the repository.

## Words used here

| Term | Meaning |
| -- | -- |
| **artefact** | A formal file in a kind's location, with identity (`id`, `uid`, `project-id`) and `kind` in its front matter. Readers recognise one by its name, `<ID>-<slug>.md`, or by its `id` or `uid`, and ignore every other file |
| **kind** | A named class of artefact, such as `requirement`, `adr` or `control`. Each kind has exactly one owner, and a definition |
| **type** | A sub-class within a kind, such as `functional` for a requirement. It decides the artefact's type folder, if the kind has them |
| **owner** | The plugin that owns a kind: it writes the kind's definition, and its writes are recorded in the project file |
| **writer** | Anything that writes artefacts: an owner plugin, or another writer that conforms to the kind's definition, such as the Workbench |
| **definition** | The data that says what an artefact of a kind holds and what's valid: `kinds/<kind>/<n>.yml`, one file per version |
| **envelope** | The front-matter keys the specification defines for every artefact. A definition can't declare them |
| **reference** | A qualified pointer to an artefact, `<kind>/<id>`, or `<project-id>/<kind>/<id>` across projects |
| **link field** | A field that holds references, and records a relationship from the vocabulary |
| **placeholder** | An artefact that should exist but doesn't yet, recorded as text in a link field's `-pending` companion |
| **lifecycle field** | The one enumerated field, if any, that holds an artefact's status. Its statuses may map to four categories: proposed, active, done and retired |
| **assessment scheme** | Versioned data that says how an artefact is assessed: scales, factors, stages and an output. The project chooses one for each assessment |
| **tier** | The fixed scale from 1 to 5 that every scheme maps its output onto, so outputs compare across schemes |
| **directory** | A top-level directory of the repository, named after the class of artefact it holds |
| **the project file** | `.project.yml` at the repository root. Never "the profile": that's a Cerberus term |
| **generated file** | A file a tool writes for people or tools to read, such as an index or `_format.md`. A generated Markdown file carries `derived: true` and is never an artefact |
| **attachment** | A file that belongs to one artefact, such as a diagram or a mockup: beside it, named `<ID>-<name>.<ext>`, and never a `.md` file |
| **file entry** | A string in a field, marked `attachment: image`, that names one of the artefact's own attachments |
| **data file** | A file an owner keeps in its directory that isn't an artefact, such as Cerberus's facts file. Not derived, so it's committed and never regenerated |
| **request** | A file in `working/<domain>/` asking a domain's owner to create an artefact |
| **fixture** | A language-neutral case, with inputs and an expected result, that an implementation's runner checks it against |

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
| 2.0 | 2026-12-07 | **Keys:** every key is kebab-case, plugin configs included (`project-id`, `id-counters`); the project file requires `version` (`"2.0"`) and gains `assessments`; a 2.0 plugin reads a 1.x project file and doesn't write it, and only Sullivan moves it to 2.0 (D11, D22, D24). **Artefacts:** `kind` and `uid` are required, every stored reference is qualified, and provenance records the definition version (D6, D11, D13, D19). **Definitions:** every kind has one, one file per version, and `_format.md` is generated from it (D9–D16, D26). **New pages:** serialisation, provenance, definitions, assessment schemes, versions, writer operations, the graph and conformance (D5, D6, D17–D21, D25–D28). **Repository:** dot-directories at the root are ignored, no index is kept in the repository, and `.schemes.yml` sits at the root (D17, D21) (RAT-251). **Data:** `relationships.yml`, the relationship vocabulary, and `issues.yml`, every issue code with one level each: `error`, `warning` or `info` (D13, D18, D25, D30) (RAT-252). **The definition meta-schema**, the operations' exact forms, and the rules that make a definition invalid, each with a code and a fixture (D31). **The scheme meta-schema** and the schema for `.schemes.yml`, with the rules that make a scheme invalid (D32). **The graph and `case.yml` schemas.** An artefact whose `uid` is missing, malformed or shared is keyed by its path, and an ambiguous reference has no edge (D33). **Every agreed kind's definition** is in `kinds/`, at version 1, translated from what its owner writes today, and CODEOWNERS names who approves each. `relationships.yml` gains `threatens` (Whiskey Tango) and `addressed-by` (Cerberus) (D34) (RAT-253). **The library of neutral schemes** in `schemes/`: `generic-3x3`, `generic-5x5`, `generic-5x5-by-category`, `asil` and `fmea-rpn`, each usable for a risk. A `scheme-table` the chosen scheme doesn't have gives no value (D35) (RAT-254). **The fixtures**, for every operation and every issue code but two, and the sample repository. Expected outputs that only an implementation can produce are marked pending. `date-offset` keeps to a month's last day and may start from `created` or `updated`. A reference to another project resolves to nothing, with no issue. A create at a status it can't start at is `disallowed-transition`. `link` may name the placeholder a reference resolves. `examples/` is removed (D36) (RAT-255). **A file written before 2.0**, with no `provenance.definition`, is read at version 1 of its kind's definition. Only the owner's check script writes it, bringing it up to date (D34) (RAT-279) **Roles:** the specification defines what's correct, and there's no reference implementation. Sullivan owns the core library the Python plugins vendor, each owner implements and tests its own kinds, and the spec is tested in parts. A version is released when the core library passes every fixture; a plugin conforms when it passes the cases about its own kinds (D37) (RAT-296). **One assessment per kind:** a kind takes at most one, and it keeps its unprefixed keys; a later version may let a second declare a prefix (D38) (RAT-301). **Sullivan's writers check the older configs:** before creating a project file, a Sullivan writer checks every older plugin config for a `project_id`, as `sullivan init` does, and stops if it finds one (D39) (RAT-286). **Released** with the core library 0.1.0 (Sullivan), which passes every fixture, none pending (RAT-256). The npm package `@ratioworks/spec` follows later (D10) |
| 2.1 | 2026-12-10 | **Fixtures for `control`**, the first kind to get its own set: `create`, `update` of a field and of a body field (a confirmed control's response changes with no confirmation), `transition` back to `draft`, `link` to `addressed-by`, a placeholder refused there, and a valid `check`. Expected outputs from the core library 0.2.1, reviewed. No change to the rules (RAT-297) **Required, expected and gates:** each kind's `required` shrinks to its title, type, lifecycle and `author` fields; the rest moves to `expected`, keyed by lifecycle category and reported as `expected-field` (info) or `overdue-field` (warning), never refused; `gates` name the fields a status can't be reached without, checked by `create` and `transition` (`unmet-gate`), and no kind declares one yet. "Present" is defined once: a body section holding only its `empty-text` doesn't count. A new operation, `person`, fills `author` from `confirmed-by`, and `required` is checked after defaults. `update` checks only what it changes. An unrated risk is valid. `TBC` leaves artefacts. Version 2 of every kind's definition but `control` (D40) (RAT-433). **A version that only loosens** leaves every valid artefact valid, and is reached by the next write, with no `migrate`; a version with no `migration` must only loosen, and CI checks it. A case's own definition replaces the spec's at the same version, for that case (D41) (RAT-433). **A version that widens a field's limits still only loosens:** a field's validation keywords may change in ways that accept at least what they did, such as a raised `maxItems`, a lowered `minLength`, a removed `format` or `uniqueItems`, or fewer `required` entries in a map; `type` and `pattern` never change, and a map gains a property only where it had `additionalProperties: false`. Fixtures for a raised limit reached by an update, and a lowered one refused with `requires-migration` (D43) (RAT-443) **Which files are artefacts, and everything else is ignored:** a candidate is a `.md` file in a kind's location, not under a dot-directory; it's an artefact if its name is `<ID>-<slug>.md` for a code of that location or its front matter has `id` or `uid`, and one with only the identity is still read, with the new warning `misnamed-artefact`. Every other file is ignored, with no issue: people's notes, Obsidian files, a tool's own files, unknown subfolders, and an artefact moved out of its location. Dot-directories are ignored at every level, not only at the root. Data-file patterns may include folders (`model/**/*.c4`), and a Markdown data file needn't be registered by its exact name. Materialisations and their reserved names leave the spec: a tool never overwrites or deletes a file it didn't write, and a generated Markdown file carries `derived: true` and never `id` or `uid`. `_format.md` stays, as a file the owner publishes. The project file's `materialisations` key is deprecated. Fixtures for Obsidian files, a plain note in a type folder, a misnamed artefact, a dot-directory below the root, a person's own `index.md` and a data file in a subfolder (D42) (RAT-442) |
| 2.1 | 2026-12-17 | **Attachments: files that sit beside their artefact.** An attachment is a file in a kind's location, not `.md`, named `<ID>-<name>.<ext>`; the artefact with that ID in the same folder owns it. The body shows one with a standard Markdown link to the bare name, never Obsidian's `![[…]]`, and links in the body aren't checked. A field marks a file entry with `attachment: image`, on a string, a list's string items or a map's string property; an entry names only the artefact's own attachments, as a bare name, in PNG, JPEG, SVG, WebP or PDF, or it's `invalid-field`, and one naming no file is `broken-attachment` (warning). An attachment whose ID matches no artefact is `orphaned-attachment` (info). A reader shows the images, an SVG only as an image, and a PDF or a link to it. The graph lists each artefact's `attachments`, when it has any. Two writer operations: `attach`, which names the file, writes it, and records it in the artefact, overwriting only with `replace`; and `detach`, which deletes one unless a field still names it. A copy leaves out file entries (`attachment-dropped`). New codes for writers: `invalid-attachment-name`, `not-an-attachment`, `attachment-in-use`, and `missing-artefact` for any operation given a file that isn't an artefact. Adding `attachment` to a field doesn't only loosen; removing it does. **How a slug is made**, for artefacts and attachments: ASCII, accents folded, apostrophes deleted, each run of other characters one hyphen, at most 128 characters; an artefact whose slug is empty is named `<ID>.md`. Existing kinds get no attachment field. The fixtures' format gains `attach`, `detach` and `expect.removed`. Fixtures for attaching, replacing, refusals, detaching, file entries, a copy, a slug, the graph's `attachments` and the definitions (D44) (RAT-444) |
| 2.1 | 2026-12-17 | **The C4 solution model.** A project's solution design is a model in `solution-model/`, a shared directory Eero owns, which replaces `context-scope/`, `building-block-view/`, `runtime-view/` and `deployment-view/` in the register; the four stay allowed where a project has them. The spec defines **model nodes**, not a modelling language: a binding (LikeC4 first, in Eero) reads the model into elements, deployment nodes and views in the model-node format (`schemas/model.schema.json`), and readers resolve and check against the nodes. The register's and project file's `model` key gives the model's root and binding. **Model references** `element/<fqn>` and `deployment/<fqn>` stay within their project, and `element` and `deployment` are reserved: no kind may take either name. One that resolves to nothing is `broken-reference`. `targets` may name `element` and `deployment`; `any` means any kind and allows neither, and a model reference where it isn't allowed is `disallowed-target`. A link field whose targets are only the model's may allow placeholders. **`elements`** on requirement (`allocated-to`), risk (`materialises-in`), control (`implemented-by`), ADR (`affects`), ACD (`concerns`) and stakeholder (`represented-by`, elements only), with placeholders, not expected: version 2 of each, and control's first version 2, which still only loosens. **A new kind, `architecture-view`** (`CTX`, `BBV`, `RTV`, `DPV`), in `solution-model/architecture-views/`, with `diagrams` (at most one entry, a model `view` or an attached `file`), `scope` (`scoped-to`), owner-only `level`, and generic `Overview` and `Motivation` sections. **The graph** has a node for each element and deployment node, keyed by uid or `element:<fqn>`, edges to them with inverses derived, model placeholders with no kind, and a repository issue's `view`. New codes: `view-not-in-model` and `view-presented-twice` (warnings), `view-kind-mismatch` and `view-without-artefact` (info), `link-to-retired-element` (warning). A case gives model nodes in `input.model`. The sample repository gains a model, links to it and an architecture view. Fixtures for resolving model references, a broken and a qualified one, `disallowed-target`, placeholders, each view check, a retired element, an element without a uid, the graph with model nodes, linking and creating, and the definitions (D45) (RAT-451) |
| 2.1 | 2026-12-17 | **Fixtures regenerated for version 2:** the `_format.md` files of `writer/create-with-only-the-required-fields` (an expected output), `artefacts/expected-and-overdue-fields` and `artefacts/unrated-risk` follow `requirement@2` and `risk@2` as D45 left them. CI now checks that every `_format.md` in a case is exactly the format of the definition version it names. No change to the rules (RAT-435) |
| 2.1 | 2026-12-21 | **Fixtures fixed for D45 and D46:** the graph cases built on the `artefacts/` repository list its own issues too, and have their expected graphs; `writer/create-an-architecture-view` gives `level` as a number; and the sample repository's artefacts are at version 2 throughout, migrated, so none is `older-definition` (RAT-455). **A 2.1 graph says `spec-version` 2.1:** every expected graph is regenerated, and differs in that line alone (RAT-435). No change to the rules. What a graph holds when a reader can't read the project's model is deferred to 2.2 (RAT-456). **Released** with the core library 0.3.0 (Sullivan), which passes every fixture, none pending (RAT-436, RAT-435) |
| 2.2 | 2026-12-21 | **`uid-history.yml` is a data file of `solution-model/`:** Eero's record of the references each uid in the model has had, in the model's root folder. The register lists it, which only loosens (RAT-466). **A case's LikeC4 sources and its `model.json` agree:** six cases' `model.c4` now declare what their nodes hold, and a check looks for each uid, title and view in the sources (RAT-464). No change to any case's inputs or expected outputs, apart from the pattern in the project files |
| 2.2 | 2026-12-22 | **`architecture-view` has a `source`:** version 2 of its definition adds an optional `source`, so a writer can answer a request for an architecture view in one step, as for other kinds. It only loosens. The sample repository's architecture view is migrated to version 2, and its `_format.md` and expected graph follow (RAT-478) |
| 2.2 | 2026-12-22 | **Every kind declares `source`,** where a writer cites a request's `raised-for` records, as `requests.md` now says. Version 3 of `control` adds it, optional, so it only loosens; it was the last kind without one. CI checks each kind's newest definition. The sample repository's control is migrated to version 3, and its `_format.md` and expected graph follow (RAT-309) |
| 2.2 | 2026-12-22 | **A 2.2 document says `spec-version` 2.2:** every expected graph and every case's `model.json` is regenerated, and differs in that line alone, as are the examples in `graph.md` and `solution-model.md`. No change to the rules (RAT-481). **Released** with the core library 0.4.0 (Sullivan), which passes every fixture, none pending (RAT-482, RAT-481) |
