# Conformance

An implementation conforms to this specification when it passes the specification's fixtures for everything it implements. The fixtures are language-neutral: plain files and YAML, which each implementation reads with a runner of its own. Nothing here is code an implementation imports.

Rules that a schema can't express (allocating IDs, computing paths, resolving references, serialisation, the writer operations) are written in prose on the other pages, and pinned down by fixtures here.

## The fixtures

Each fixture is a directory under `fixtures/`, with a `case.yml` that says what it tests:

```
fixtures/
  serialise/        payload + definition → bytes of the new file
  update/           file + change → bytes, unchanged bytes kept, body sections
  ids/              counters + files on disk → next ID
  resolve/          reference + repository → path, or an issue
  derive/           fields → the value each operation gives
  definitions/      valid and invalid definitions
  artefacts/        definition + artefact → valid, or which issues
  graph/            repository → graph
  project-files/    project files, valid and invalid
  requests/         request files, valid and invalid
  drift/            the case of two project IDs and no project file
  migrate/          older file → issues reported + fixed bytes
  writer/           the writer operations
  sample-repo/      the sample project (below)
```

### `case.yml`

A case names the operation, its inputs, and the expected result: either the expected files, or the issues expected. Its schema is `schemas/case.schema.json`.

- **Issues are compared by code and level, never by message.** The codes are in `issues.yml`, and each implementation words its messages its own way. A graph's issues use the same codes.
- **A case fixes everything that would otherwise vary between runs:** the clock (`today`), the source of new `uid`s, and the provenance values (the plugin and its version, the writer, `architect`, `session`). A runner passes them to the writer, so every writer must accept them ([writer-operations.md](writer-operations.md#the-contract-every-operation-shares)).
- **Expected files are compared byte for byte**, except graphs, which are compared as parsed JSON in their defined order ([graph.md](graph.md#comparing-graphs)).
- **A case may name definitions,** by kind and version, from `kinds/`.

### Runners

Each implementation writes its own runner. It reads each `case.yml`, sets up the inputs, runs the operation with the fixed values, and compares the result. An implementation that doesn't implement an operation skips its cases, and says so: it conforms for what it implements.

## The sample repository

`fixtures/sample-repo/` is a small, realistic project at the current version, owned by the specification. It uses only kinds in the register, and covers:

- every core relationship, placeholders, lifecycle categories, and both stored and computed derived values;
- an assessment scheme;
- requests in `working/`;
- a reference to another project.

**It has no errors.** Each error case goes in a small repository of its own, so the sample stays valid and each failure is isolated. It's the input to the main graph fixture, and the project the Workbench develops and demonstrates against.

Kinds that aren't in the register stay out of it until an owner registers them. A large repository for performance testing (about 2,000 artefacts) is generated from the specification's kinds by whoever needs it. It's tooling, not a fixture.

## Where expected outputs come from

- **The reference implementation**, Needs Must, produces the first expected outputs for what it covers.
- **A person reviews them.** They're never regenerated without review.
- **Once reviewed, an expected output is part of the specification.** Changing one is a change to the specification, with a row in the change log.
- **A version is released only when the reference implementation passes its fixtures,** and no expected output is still pending.

## Getting the fixtures

The fixtures ship in the `@ratioworks/spec` package, with the definitions and schemes. A Python plugin vendors a pinned copy, as it does the definitions it needs, with a test that fails if the copy doesn't match its pin ([versions.md](versions.md#the-specifications-version)).

## What CI here checks

CI in this repository checks only that the specification agrees with itself:

- the register's page matches its data, and the register matches each kind's newest definition;
- every definition passes the definition meta-schema, and every scheme the scheme meta-schema;
- every `case.yml` matches its schema, every expected file parses, every issue code is in `issues.yml`, and every definition a case names exists;
- every relative link in the pages resolves.

It doesn't run any implementation.
