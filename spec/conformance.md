# Conformance

An implementation conforms to this specification when it passes the specification's fixtures for everything it implements. Correctness is the specification's: an expected output is part of it once a person has reviewed it, and no implementation is correct just because it produced the output first. The fixtures are language-neutral: plain files and YAML, which each implementation reads with a runner of its own. Nothing here is code an implementation imports.

Rules that a schema can't express (allocating IDs, computing paths, resolving references, serialisation, the writer operations) are written in prose on the other pages, and pinned down by fixtures here.

## The fixtures

Each fixture is a directory under `fixtures/`, with a `case.yml` that says what it tests:

```
fixtures/
  serialise/        payload + definition → bytes of the new file
  update/           file + change → bytes, unchanged bytes kept, body sections
  ids/              counters + files on disk → next ID
  resolve/          reference + repository (+ model) → path or model node, or an issue
  derive/           fields → the value each operation gives
  definitions/      valid and invalid definitions
  schemes/          valid and invalid assessment schemes
  artefacts/        definition + artefact → valid, or which issues
  graph/            repository → graph
  project-files/    project files, valid and invalid
  requests/         request files, valid and invalid
  drift/            the case of two project IDs and no project file
  migrate/          older file → issues, the fields to confirm, and the bytes after
  writer/           the writer operations, attach and detach included
  sample-repo/      the sample project (below)
  model-writer/     a change to the C4 model's sources → Eero's issues, or the files after (below)
  workflow-writer/  a change to a workflow's BPMN file → Robinson's issues (below)
```

### `case.yml`

A case names the operation, its inputs, and the expected result: either the expected files, or the issues expected. Its schema is `schemas/case.schema.json`.

```yaml
operation: transition
description: A move the lifecycle doesn't allow is refused, and nothing is written.
definitions: [requirement@1]
fixed:
  today: '2026-12-05'
  provenance: {plugin: needs v0.2.0, architect: Jane Citizen, session: 2026-12-05-0930}
input:
  file: requirements/functional/FR-0042-approve-purchase-requisition.md
  status: verified
expect:
  result: refused
  issues:
  - {code: disallowed-transition, level: error}
```

| Key | What it holds |
| -- | -- |
| `operation` | The writer operation (`attach` and `detach` included), or `allocate-id`, `resolve`, `derive`, `graph`, `check-definition`, `check-scheme`, `check-project-file` or `check-request` |
| `description` | What the case shows, in a sentence |
| `definitions`, `schemes` | The definitions and schemes it uses, as `<name>@<n>` |
| `fixed` | `today`, the `uids` to take in order, the `provenance` values, and `confirmed-by`. A `writer` in the provenance means the writer isn't the owning plugin |
| `input` | The operation's inputs. The repository is `repo/` unless `repo` says otherwise, and `file` is a path in it. `model` is the solution model's nodes, a file in the case's directory or a list of them, one for each binding, and `unreadable-bindings` names bindings the reader is to treat as ones it can't read ([below](#the-solution-model-in-a-case)). `guard` defaults to the hash of the input file, so a `conflict` case gives a stale one. `dry-run` asks for a dry run. For `attach`, `source` is the file to attach, relative to the case's directory, `name` the name to give it, and `replace` allows an overwrite. For `detach`, `attachment` is the file name |
| `expect` | `result` (`ok` or `refused`, for the writer operations), `files` (a directory of every file written, by its path in the repository), `value` (for `allocate-id`, the ID; for `resolve`, the path of the file found, relative to the repository's root, or for a model reference the key of the model node found, as the graph keys it; for `derive`, the value, compared as a number where it's one; `null` for none; for `migrate`, the fields the result lists for a person to confirm, in any order), `graph` (a JSON file), `removed` (the paths in the repository of the files an operation deletes), `pending` (below), and `issues`, always |

- **Paths are relative to the case's directory.** `file` is relative to the repository.
- **`pending: true`** marks a case whose expected output, `files` or `graph`, isn't written yet: it waits on the core library's runner ([below](#where-expected-outputs-come-from)). A pending case gives neither, but still gives `result` and `issues`, which the specification already fixes. A runner reports it as pending, never as a pass.
- **Only the files under `files` may change,** and only those in `removed` may be deleted. Any other change to the repository fails the case.
- **Issues are compared in any order,** by code, level and, where the case gives them, `path`, `view`, `fqn` and `reference`. `view` names the model view a graph's issue concerns, and `fqn` and `reference` the workflow and the reference of a `workflow-element-not-in-model` ([solution-model.md](solution-model.md#checks)).

### The solution model in a case

A case about the solution model gives its nodes in a file beside the repository, in the model-node format ([solution-model.md](solution-model.md#the-model-node-format)), and names it in `input.model`, usually `model.json`. A model with more than one binding gives a file for each, as a list, usually `model.json` for the C4 model and `workflows.json` for the workflows; the reader combines them ([solution-model.md](solution-model.md#combining-the-bindings)). A runner hands the nodes to the reader as they are: no case reads a model's own syntax, so a runner needs no binding. The repository may still hold the model's sources, as data files, for people to read.

**Where it does, the sources and the nodes agree:** reading them with their binding gives exactly the case's file for that binding. Change both together. The checks here run no binding, so they look only for each node's uid or id and title, and each view's id and title, in the sources. The binding's owner checks the rest: Eero reads every case's `model.c4` with its LikeC4 binding, and Robinson every case's BPMN files with its own.

A case with no `model` gives no model nodes. A model reference in it is broken, as in a project with no model. A case's `unreadable-bindings` stand for a reader that doesn't implement them: the runner gives it no nodes of theirs, and tells it it can't read them, so a reference to their nodes is left unchecked, with no issue ([solution-model.md](solution-model.md#where-the-model-is)).

- **Issues are compared by code and level, never by message.** The codes are in `issues.yml`, and each implementation words its messages its own way. A graph's issues use the same codes.
- **A case fixes everything that would otherwise vary between runs:** the clock (`today`), the source of new `uid`s, and the provenance values (the plugin and its version, the writer, `architect`, `session`). A runner passes them to the writer, so every writer must accept them ([writer-operations.md](writer-operations.md#the-contract-every-operation-shares)).
- **Expected files are compared byte for byte**, an image as much as a Markdown file, except graphs, which are compared as parsed JSON in their defined order ([graph.md](graph.md#comparing-graphs)).
- **A case may name definitions,** by kind and version, from `kinds/`. A case that needs a definition the spec doesn't have, such as a newer version to migrate to, or a kind with a gate, keeps it in its own `kinds/<kind>/<n>.yml`, as it keeps a scheme of its own in `schemes/<scheme>/<n>.yml`. A case's own definitions and schemes are for that case only, and **replace the spec's at the same version, for that case**: a case's own `requirement@2` is the one it uses, even where `kinds/requirement/2.yml` exists. Each one's `label` ends `(a fixture's own)`, so it can't be mistaken for the spec's.

### Runners

Each implementation writes its own runner. It reads each `case.yml`, sets up the inputs, runs the operation with the fixed values, and compares the result. An implementation that doesn't implement an operation skips its cases, and says so: it conforms for what it implements.

### Testing in parts

The specification defines every kind, but each kind is implemented by its owner, so no single run tests the whole specification. It's tested in parts:

- **The core** runs every case, for every kind, with the kinds' definitions as data. A case about requirements tests `create` with `kinds/requirement/1.yml` as its input, and needs no plugin's code. For the Python plugins, the core is one library, owned by Sullivan, which each peer vendors, pinned. The Workbench implements its own core, in TypeScript.
- **Each owner** runs the cases about its own kinds through its own writer, which shows that its layer over the core doesn't change what the core does. It tests what it does beyond its definition itself: its older forms, the requests it handles, and anything it derives that no definition describes.
- **Behaviour across plugins** is tested as rules in the core: owner-only fields, another writer allocating against the owner's counter, link targets. The sample repository checks that the parts fit together: every owner's check script passes over it.

**A plugin conforms to a version** when it passes the cases about its own kinds, on a core that implements that version. It says which version of the core it passed with.

## Writer fixtures

`fixtures/model-writer/` tests a writer of the C4 model's sources against Eero's rules ([solution-model.md](solution-model.md#writing-the-c4-model)). Its cases aren't for the core: each has a `writer.yml` and no `case.yml`, so a core's runner never finds them. They're run by Eero, and by any writer that keeps its rules, such as the Workbench.

```
fixtures/model-writer/
  a-writer-renames-an-element-with-a-uid/
    writer.yml
    before/           the model's directory before the change
    after/            after it, or for the uid edit, the files expected
```

`before/` and `after/` each hold the model's whole directory: its `.c4` files, `likec4.config.json` and `uid-history.yml`. The model's root is the directory itself.

```yaml
operation: check-write          # or ensure-uid
description: A writer changes the reconciliation engine's id, and every reference to it.
as: writer                      # check-write: writer, or owner for Eero
expect:
  issues:
  - code: fqn-changed
    level: error
    node: element/close.reconciler
```

- **`check-write`** checks the change from `before/` to `after/`, as a writer or, with `as: owner`, as Eero. The files that differ are what the change wrote. For the owner, the record of earlier names is `before/uid-history.yml`.
- **`ensure-uid`** applies the uid edit to `before/`, giving the nodes in `input.refs` the uids in `fixed.uids`, in that order. The files after must be exactly `after/`, byte for byte, and with nothing to change, `after/` is `before/`.
- **Issues match by `code` and `level`,** and by `node`, `refs` or `path` where the case gives them, `refs` in any order. Every issue a case expects must be found, and every issue found must match one it expects, so a code may be found more than once: LikeC4 may give `model-invalid` for each error in the text. Messages are never compared.
- **The codes are Eero's,** in the table on [solution-model.md](solution-model.md#writing-the-c4-model), not in `issues.yml`.

`fixtures/workflow-writer/` does the same for a writer of business workflows, against Robinson's rules ([solution-model.md](solution-model.md#writing-a-workflow)). Each case has a `writer.yml` and no `case.yml`. It's run by Robinson, and by any writer that keeps its rules, such as the Workbench.

```
fixtures/workflow-writer/
  change-a-steps-id/
    writer.yml
    before.bpmn       the workflow's file before the change; none for a new workflow
    after.bpmn        after it
```

```yaml
operation: check-write
description: A step that keeps its name and place under a new id has lost its id, so links to it would break.
input:
  lanes: [Lane_Office]          # the lanes and pools whose element the person chose; none if omitted
expect:
  issues:
  - code: id-lost
    level: error
    id: Activity_Approve
  - code: steps-removed
    level: warning
    refs: [workflow/let-a-plot.Activity_Approve]
```

- **`check-write`** checks the change from `before.bpmn` to `after.bpmn`, or of `after.bpmn` as a new file where there's no `before.bpmn`. It's the only operation: how a writer makes a change, and lays out the file, is its own.
- **Issues match by `code` and `level`,** and by `id`, `rule` or `refs` where the case gives them, `refs` in any order. Every issue a case expects must be found, and every issue found must match one it expects. Messages are never compared.
- **The lint findings are bpmnlint 12's,** whose recommended rules the cases were made with. A later bpmnlint that adds a rule may find more in a case, which is a change to the fixtures.
- **The codes are Robinson's,** in the table on [solution-model.md](solution-model.md#writing-a-workflow), not in `issues.yml`.

## Issues

Every issue an implementation reports, whether it's checking a file, refusing an operation or building a graph, has a code from `issues.yml`, at the root of this repository. Its schema is `schemas/issues.schema.json`.

```yaml
issues:
  broken-reference:
    level: warning
    page: identity.md
    summary: A reference resolves to nothing. The target may still be in flight.
```

| Level | Meaning |
| -- | -- |
| `error` | The file is invalid, or the operation is refused |
| `warning` | Reported, but the file is still read, and a write isn't refused for it |
| `info` | For the person's information. Nothing is wrong |

- **Each code has exactly one level,** so a code always means the same thing to a fixture.
- **`page`** names the page that defines the code. **`summary`** says what it means, for people reading the file. It isn't the message an implementation shows: each one words its own.
- **A new code is a change to the specification,** made with the page that defines it.

## The sample repository

`fixtures/sample-repo/` is a small, realistic project at the current version, owned by the specification. It uses only kinds in the register, and covers:

- every core relationship, placeholders, lifecycle categories, and both stored and computed derived values;
- an assessment scheme;
- requests in `working/`;
- a reference to another project;
- a solution model, with links to its elements and deployment nodes, and an architecture view presenting each of its views. Its nodes are in `fixtures/sample-repo/model.json`.

**It has no errors.** Each error case goes in a small repository of its own, so the sample stays valid and each failure is isolated. It's the input to the main graph fixture, and the project the Workbench develops and demonstrates against.

Kinds that aren't in the register stay out of it until an owner registers them. A large repository for performance testing (about 2,000 artefacts) is generated from the specification's kinds by whoever needs it. It's tooling, not a fixture.

## Where expected outputs come from

- **The core library's runner produces the first expected outputs,** for every case, with the kinds' definitions as data. There's no reference implementation.
- **A person reviews them.** They're never regenerated without review.
- **Once reviewed, an expected output is part of the specification.** Changing one is a change to the specification, with a row in the change log.
- **A version is released when the core library passes every fixture,** and no case is still pending. Releasing it doesn't wait for every plugin to conform.

## Getting the fixtures

The fixtures ship in the `@ratioworks/spec` package, with the definitions and schemes. A Python plugin vendors a pinned copy, as it does the definitions it needs, with a test that fails if the copy doesn't match its pin ([versions.md](versions.md#the-specifications-version)).

## What CI here checks

CI in this repository checks only that the specification agrees with itself:

- the register's page matches its data, and the register matches each kind's newest definition. No kind is named `element`, `deployment` or `workflow`;
- every definition passes the definition meta-schema, and every scheme the scheme meta-schema;
- `issues.yml` and `relationships.yml` match their schemas, every issue code is named on its page, and wherever a page gives a code's level, it's the level in `issues.yml`;
- every `case.yml` matches its schema, every model file a case names matches `schemas/model.schema.json`, every `_format.md` in a case is exactly the format of the definition version it names ([formats.md](formats.md)), every expected file parses, every issue code is in `issues.yml` at its level, every definition and scheme a case names exists, and every input a case names exists. Pending cases are reported;
- every issue code in `issues.yml` is expected by at least one fixture, except `path-in-plugin-tree`, deferred until a page says what a plugin's own tree is. `file-exists` is a guard only a race reaches in `create` ([identity.md](identity.md#checking-before-using-anything-up)), and has a fixture through `attach`;
- every writer fixture has a `writer.yml` and no `case.yml`, its `before/` and `after/`, and only Eero's codes at their levels, and every one of those codes is expected by at least one writer fixture;
- every relative link in the pages resolves.

It doesn't run any implementation.
