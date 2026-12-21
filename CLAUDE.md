# The Ratio specification

The specification that every Ratio implementation conforms to:

- the Claude Code plugins: Sullivan, Needs Must, Chesterton, Whiskey Tango, Cerberus, Ludgate, Armageddon and Soap Dispenser, all in Python today;
- the Workbench and its TypeScript packages (`@ratioworks/core`, `cli`, `mcp`).

No implementation owns it. Linear project: **Specification** (P-RAT-14, team RAT).

**Start with [docs/decisions.md](docs/decisions.md).** It records what has been agreed and why, and lists what's still open.

## What belongs here

- **Prose:** the rules, in must/should language.
- **Data:** YAML and JSON Schema. The register, the relationship vocabulary, every kind's type definition (`kinds/<kind>/<n>.yml`, one file per version, each naming its owner), the meta-schema, and the schemas for the project file and the request header.
- **Fixtures:** language-neutral inputs paired with expected outputs, in plain files and JSON.

**No code that an implementation imports.** The test: could a third implementation, in another language, be built from the prose, the data and the fixtures alone? CI here checks only that the spec agrees with itself: the register's page matches its data, every definition passes the meta-schema, and every fixture is well-formed.

**The checks** are in `tests/`, in Python, and CI runs them on every push to `main` and every pull request. Run them with:

```
uv run --no-project --with pyyaml --with jsonschema python3 -m unittest discover -s tests
```

## Where things are now

**Version 2.2 is in force, at the `v2.2` tag** (RAT-481), released 2026-12-22. Version 2.1 is at the `v2.1` tag (RAT-435), released 2026-12-21, version 2.0 at the `v2.0` tag (RAT-256), released 2026-12-07, and version 1.1 at the `v1.1` tag (D23). It was moved from `~/Development/Ratioworks/sullivan/spec/` and `sullivan/examples/` (D22, step 1), and Sullivan's `spec/` is replaced by a pointer here (RAT-257).

**`main` follows `v2.2`.** A change to it is the draft of the next version, and isn't in force until that's released. Each change keeps it consistent with itself: a page changes together with the data, schemas, examples and checks it affects.

Related material:
- Peer plugins: `~/Development/Ratioworks/<plugin>/`. There's no reference implementation (D37). Sullivan owns the core library the Python plugins vendor, and each owner implements and tests its own kinds.
- Workbench architecture: `~/Development/Ratioworks/workbench/docs/architecture/workbench-architecture.md`
- The Workbench's artefact-model proposal, the starting point for this work: `~/Development/Ratioworks/workbench/docs/specs/sullivan-spec-artefact-model.md`. It isn't normative. Where it conflicts with the decisions log, the log wins.

## Conventions

- **YAML files use `.yml`**, never `.yaml`, unless a tool requires otherwise.
- **Say "the project file"** (`.project.yml`), never "the profile".
- **Use the spec's words.** A **kind** is a class of artefact (`requirement`, `risk`). A **type** is a sub-class within a kind (`functional`, `TECH`). Never call a kind a "type".
- **The repository a project keeps is a neutral store.** Directories are named after kinds, never numbered, and views hold the context. Check every proposed directory or key against the repository rules.
- **Change the spec deliberately.** Update the page, the data, the schemas, the fixtures and the checks together, and add a row to the change log.

## Working agreement

- **Discuss design before writing anything.** Give analysis and recommendations, and wait for an explicit go-ahead before changing files, Linear, or the peer repos.
- Each open topic has a Linear issue in P-RAT-14. When a topic is settled, add the decision to `docs/decisions.md`, and note what the peers must change.
- Commit or push only when asked.
