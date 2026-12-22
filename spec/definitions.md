# Definitions

Every kind has a **definition**: data that says what an artefact of that kind holds, what's valid, how its fields link to other artefacts, which values are derived, and how its lifecycle moves. Every writer, Python or TypeScript, owner or not, checks and writes artefacts from the definition alone. The format still belongs to the kind's owner: the definition is where the owner publishes it.

## Where definitions live

- **One file per version:** `kinds/<kind>/<n>.yml`, such as `kinds/risk/1.yml`. `<n>` is the definition's version, an integer starting at 1.
- **A released version never changes.** Any change to a definition, however small, makes a new version, beside the old one ([versions](#versions)). So a definition's version always names the same bytes.
- **Each definition names its owner**, the plugin that owns the kind. CODEOWNERS in this repository records who approves changes to it.
- **The meta-schema**, `schemas/definition.schema.json`, says what a valid definition is. CI checks every definition against it, and the `definitions/` fixtures hold valid and invalid ones.
- **Implementations consume definitions as data.** TypeScript reads them from the `@ratioworks/spec` package. A Python plugin vendors a pinned copy of the definitions it needs, with a test that fails if the copy doesn't match its pin. An implementation may generate its own types from them.

## An example

An abridged definition of a risk, to show the parts. It isn't Whiskey Tango's real definition, which is `kinds/risk/2.yml`.

```yaml
kind: risk
version: 1
owner: whiskey-tango
label: Risk
label-plural: Risks
description: >-
  Something that may happen and would affect the project's objectives.
  A good risk names a cause, an event and a consequence.

types: {TECH: technical, INTG: integration, SEC: security}
type-field: category
folders: {TECH: technical, INTG: integration, SEC: security}
summary-fields: [rating, category, owner]
change-log: true

required: [title, category, status]
expected:
  active: [owner, likelihood, impact]
fields:
  title:
    type: string
    title: Title
  category:
    type: string
    enum: [TECH, INTG, SEC]
    labels: {TECH: Technical, INTG: Integration, SEC: Security}
  owner:
    type: string
    manual-review: true
  status:
    type: string
    enum: [open, mitigating, accepted, closed]
  review-date:
    type: string
    format: date
    default: {date-offset: {from: today, interval: P6M}}
  related:
    type: array
    items: {type: string}
  requirements:
    type: array
    items: {type: string}
    reset-on-copy: true
  description:
    type: string
    body: Description

links:
  related:
    targets: any
  requirements:
    relationship: threatens
    targets: [requirement]

lifecycle:
  starting-status: open
  categories: {open: active, mitigating: active, accepted: active, closed: done}

assessments:
  risk:
    requires:
      factors: [likelihood, impact]
      output: rating
      first-stage: inherent
```

## The definition's keys

| Key | Required | Meaning |
| -- | -- | -- |
| `kind` | **yes** | The kind's name, as in the register. Never `element`, `deployment` or `workflow`, which are reserved for the solution model ([identity.md](identity.md#model-references)) |
| `version` | **yes** | This definition's version, an integer |
| `owner` | **yes** | The plugin that owns the kind |
| `label`, `label-plural` | **yes** | The kind's name for people: `Risk`, `Risks` |
| `description` | **yes** | What the kind is and what makes a good one, in prose for people and AI |
| `types` | if the kind has types | Each ID code mapped to its type name. A kind without types has a single code |
| `codes` | if the kind has no types | The kind's one ID code, in a list: `[ADR]` |
| `type-field` | if the kind has types | The field that holds the type |
| `folders` | if the kind has type folders | Each ID code mapped to its type folder under the kind's directory |
| `title-field` | no | The field that holds the title, if it isn't `title` |
| `summary-fields` | no | The fields that best sum up an artefact of the kind, in order |
| `change-log` | no | `true` if artefacts of the kind keep a change log. Default `false` |
| `required` | no | The fields an artefact must have from its first write ([required, expected and gates](#required-expected-and-gates)) |
| `expected` | no | The fields a complete artefact has at each lifecycle category |
| `gates` | no | The fields an artefact must have to reach each status listed |
| `fields` | **yes** | Each field's schema, in the order they're written |
| `links` | no | Which fields are link fields, and what they link to |
| `lifecycle` | no | The kind's lifecycle field |
| `assessments` | no | The assessments the kind takes, and what each requires |
| `migration` | no | How to reach this version from the one before ([versions.md](versions.md)) |

The register lists every kind's codes, type field and type folders as well. Where the register and the newest definition differ, the definition wins, and CI here checks that they agree.

## The envelope

The **envelope** is the set of front-matter keys the specification defines for every artefact. A definition can't declare a field with an envelope key's name.

| Key | Rule | Written by |
| -- | -- | -- |
| `provenance` | must. Never changes | the writer, on create ([provenance.md](provenance.md)) |
| `id`, `uid`, `project-id` | must | the writer, never taken from a payload ([identity.md](identity.md)) |
| `derived-from` | only on a copy | the `copy` operation |
| `kind` | must | the writer, never taken from a payload |
| `created`, `updated` | should. Quoted ISO dates | the writer |
| `updated-by` | after the first update | the writer ([provenance.md](provenance.md#updated-and-updated-by)) |
| `schemes` | only on kinds with assessments | the writer ([assessment-schemes.md](assessment-schemes.md)) |
| `derived` | only on a generated Markdown file, which is never an artefact and never has `id` or `uid` ([repository.md](repository.md#files-that-tools-generate)) | the tool that generates it |

**Reserved names.** Besides the envelope keys, a field's name can't end in `-pending`: that suffix is for placeholders ([link fields](#link-fields)). `type` isn't reserved. It's a real field for requirements and ACDs, and a definition names its type field in `type-field`.

**Everything else is a field of the kind**, `title`, `status` and `owner` included.

## Fields

`fields` maps each field's name to its schema. Names are kebab-case.

- **Fields are flat.** Each one is a top-level key in the front matter, never under a `fields:` block in the artefact. A value can still be structured, such as Cerberus's `catalogue` map.
- **The order of `fields` is the order they're written in** (the canonical form, [serialisation.md](serialisation.md#level-3-on-create-the-canonical-form)).
- **Keys an artefact has that the definition doesn't declare** are kept, and reported as warnings (`undeclared-field`), never errors.
- **`null` means absent.** A key whose value is `null` is treated exactly like a missing key.

### The schema subset

A field's schema uses a subset of JSON Schema, so that Python can check it with `jsonschema` and TypeScript can convert it to Zod:

| Keywords | For |
| -- | -- |
| `type` | `string`, `integer`, `number`, `boolean`, `array` or `object` |
| `title`, `description` | The field's name and meaning for people |
| `enum` | A fixed list of values ([enumerated fields](#enumerated-fields)) |
| `format: date` | A quoted ISO date |
| `pattern`, `minLength`, `maxLength` | Strings |
| `minimum`, `maximum` | Numbers |
| `items`, `minItems`, `maxItems`, `uniqueItems` | Lists |
| `properties`, `required`, `additionalProperties` | Maps |

There's no `$ref`, `oneOf`, `anyOf`, `allOf`, `not` or `if`. A map's values, and a list's items, may themselves be maps or lists only one level deep. The meta-schema holds the exact subset, and the `definitions/` fixtures pin it down.

### What a field may add

Beside its schema, a field may carry these keys, which the specification defines:

| Key | Meaning |
| -- | -- |
| `body` | The field is held in the body, under the level-2 heading given (`body: Description`) |
| `empty-text` | For a body field: text that reads as empty, such as `_None._` |
| `labels` | For an enumerated field: a label for each value |
| `manual-review` | `true` if a person settles the value with the architect, even when a request or a model suggests one. Default `false` |
| `default` | A value, or an operation, applied once, on create or copy ([defaults](#defaults)) |
| `derived` | An operation that gives the field's value ([derived values](#derived-values)) |
| `stored` | For a derived value: `true` if it's written to the artefact |
| `owner-only` | `true` if only the owning plugin computes or sets the value |
| `reset-on-copy` | `true` if a copy leaves the field out ([the copy rule](identity.md#the-copy-rule)) |
| `attachment` | `image` if the string names one of the artefact's attachments ([attachment fields](#attachment-fields)). Unlike the other keys, it may also go on a list's items or a map's property |

### Body fields

A field with `body` is held in the body, not the front matter. Its value is always a Markdown string, so a body field can't be an enum or a number. How it's read and written is on [serialisation.md](serialisation.md#body-fields).

- **The headings are the owner's choice.** A required body field must have its section, which may be empty. An expected or gated body field counts only when its section holds more than its `empty-text` ([what "present" means](#what-present-means)).
- **A kind that declares no body fields** has one free-text body.
- **The change log isn't a body field** (below).

### Attachment fields

A string marked `attachment: image` is a **file entry**: it names one of the artefact's own attachments ([repository.md](repository.md#attachments)). `architecture-view`'s `diagrams` is the first field to hold them.

```yaml
mockups:
  type: array
  items:
    type: string
    attachment: image
```

- **Where it goes:** on a string field, on a list's items when they're strings, or on a string property of a map, the field's own or its items'. A list of maps can then hold an image in one property and something else in another. It never goes on a body field or a derived value.
- **A file entry is a bare file name:** `<ID>-<name>.<ext>`, with the artefact's own ID, in the artefact's own folder, so it has no `/`. Anything else is `invalid-field`, another artefact's attachment included.
- **`image` accepts PNG, JPEG, SVG, WebP and PDF,** judged by the extension, in any case: `.png`, `.jpg`, `.jpeg`, `.svg`, `.webp` and `.pdf`. Any other is `invalid-field`. The list is here, not in a `pattern` in the definition, so adding a format changes no definition and migrates nothing ([versions.md](versions.md#a-version-that-only-loosens)). How a reader shows each format is on [repository.md](repository.md#showing-an-attachment).
- **A file entry that names no file** is a warning (`broken-attachment`), as a reference to nothing is. The file may still be on its way, so a write isn't refused for it.
- **`image` is the only value for now.** A value, rather than `true`, leaves room for another without changing what `image` means.
- **Setting a file entry is an `update`.** The file is written first, by `attach` ([writer-operations.md](writer-operations.md#attach)).
- **A copy leaves out a field that holds a file entry** (`attachment-dropped`), because the copy has a new ID and the attachments aren't its own ([writer-operations.md](writer-operations.md#copy)).

**A kind needs no attachment field to have attachments.** Any artefact can own them, and link them from its body. A field is for when a tool must find an image by what it means, as the Workbench and Eero find a view's diagram.

### The title and type fields

- **The title field is `title`**, unless the definition names another in `title-field` (a stakeholder's is `role`). The field it names must be declared. A definition that relies on the default but has no `title` field is invalid.
- **The type field** is named in `type-field`, and holds a type name or a code, as the definition's `enum` says. It decides the artefact's type folder, if the kind has them.

### Common fields

A kind doesn't have to have any of these. But **if a kind records one of these things, it uses the common name, meaning and form**, so the same name means the same thing in every kind, and views across kinds group by it with no mapping:

| Field | Meaning | Form |
| -- | -- | -- |
| `title` | What the artefact is called | Text. A kind may name a different field with `title-field` |
| `status` | Its lifecycle field | An enum. A kind may name a different field with `lifecycle.field` |
| `owner` | Who is accountable for it | Text: a person or a role |
| `author` | Who wrote it down | Text |
| `source` | Where it came from: a workshop, a document or a conversation | Text |
| `tags` | Free tags | A list of text |
| `related` | Related artefacts | A link field |

- **Every kind declares `source`,** because a writer answers a request by citing its `raised-for` records there ([requests.md](requests.md)). It needn't be required or expected. This is a rule for the definitions in `kinds/`, which CI checks, not a check a reader makes.
- **Only `title` and `status` can be replaced by another field**, because they carry structural meaning: the card heading and the lifecycle.
- **Priority stays with each kind**, in the field and on the scale that suit its domain. Priorities don't compare across kinds.
- **People are text.** There are no users in the specification.
- **An unknown value is left out,** never written as `TBC` or another stand-in. `null` already means absent, and a check can see an absent field ([expected fields](#expected-fields)) but can't tell a stand-in from an answer. `TBC` stays in request drafts, where it marks what a person decides ([requests.md](requests.md)).

## Enumerated fields

A field with `enum` is an enumerated field.

- **The order of the values is meaningful.** It's the order of columns and of sorting.
- **A list whose items are an enum** (fixed tags, say) counts as well. An artefact shows in each column it matches.
- **`labels`** gives each value a name for people. Labels aren't stored in artefacts: views and `_format.md` show them.

  ```yaml
  likelihood:
    type: integer
    enum: [1, 2, 3, 4, 5]
    labels: {1: Rare, 2: Unlikely, 3: Possible, 4: Likely, 5: Almost certain}
  ```
- **A definition doesn't mark which fields a view can group by.** A view can group by any single-value field. An enum adds columns known in advance, in order, including empty ones.

## The lifecycle

A kind may name **at most one** enumerated field as its lifecycle field. A kind without one is still valid.

```yaml
lifecycle:
  field: status              # optional: the default is status
  starting-status: draft
  create-statuses: [draft, proposed]   # optional
  categories:                # optional
    draft: proposed
    approved: active
    verified: done
    rejected: retired
  transitions:               # optional: when absent, any move is allowed
    draft:
    - to: proposed
    - to: approved
      requires: [status-confirmed-by]
    - to: rejected
```

- **`starting-status`** is the status a new artefact gets. **`create-statuses`** lists the others an artefact may be created with. When it's left out, a new artefact always starts at `starting-status`. A create at any other status is refused (`disallowed-transition`).
- **`categories`** map every status to one of four fixed categories: `proposed`, `active`, `done` and `retired`. If a kind gives categories, it gives one for every status. A kind that gives none doesn't appear in views that group across kinds by category.
- **`transitions`**, when declared, are the only moves a writer may make. A transition may list the fields it **requires**, and a writer refuses the move unless they're [present](#what-present-means) (`missing-transition-field`). A transition marked **`owner-only: true`** is made only by the owning plugin. A condition on arriving at a status, wherever the move starts, is a [gate](#gates) instead.
- **A status that isn't declared is an error** (`undeclared-status`). A writer won't move an artefact whose status isn't declared: a person corrects it first.
- **Transitions bind writers, never edits by hand.** A file holds only its current status, so a check can't tell how it got there. A writer checks a move against the status on disk.
- **Only the `transition` operation changes the lifecycle field.** An update never does ([writer-operations.md](writer-operations.md)).

A kind's other state fields (a control's `implementation-status`, say) are ordinary enumerated fields.

## Required, expected and gates

Three keys say which fields an artefact must have, and when:

| Key | What it protects | Issue | When it refuses |
| -- | -- | -- | -- |
| `required` | What the folders, IDs and graph depend on, and who wrote it | `missing-field`, error | Every write |
| `expected` | How complete an artefact is for its stage | `expected-field`, info, or `overdue-field`, warning | Never |
| `gates` | Statuses that other people or plugins rely on | `unmet-gate`, error | Only on arriving at the gated status |

```yaml
required: [title, type, status, author]
expected:
  proposed: [statement, source]
  active: [owner, priority, verification-method]
gates:
  approved: [statement, priority, owner]
```

**A field that's present but wrong is still an error** (`invalid-field`), at every level. A wrong value is worse than none, because it reads as an answer.

### What "present" means

The same rule applies to expected fields, gates and a transition's `requires`:

- **A front-matter field is present** when it holds a value other than `null`.
- **A body field is present** when its section holds text other than the field's `empty-text`, ignoring the whitespace around it. An empty section, or one holding only `_None._` where that's the `empty-text`, doesn't count.

A required body field keeps a weaker rule: it only needs its section, which may be empty.

### Required fields

`required` lists the structural floor: the title field, the type field if the kind has one, the lifecycle field, and `author` if the kind has one. The envelope isn't part of it: its keys are checked on every write, as [identity.md](identity.md) and [provenance.md](provenance.md) define them.

- **Every write refuses an artefact without its required fields** (`missing-field`).
- **They're checked after [defaults](#defaults) are applied.** A field a default fills in counts as given, as the lifecycle field's starting status does.

### Expected fields

`expected` maps lifecycle categories (`proposed`, `active`, `done`) to the fields a complete artefact has by then. `retired` takes no list.

- **The fields expected of an artefact** are those listed for its current category and for every category before it, in the order `proposed`, `active`, `done`. A `retired` artefact expects nothing, and nor does one whose lifecycle field is missing or holds an undeclared status.
- **A missing field expected at the current category** is `expected-field` (info). **A missing field expected at an earlier category** is `overdue-field` (warning): an approved requirement with no verification method, for example.
- **Expected fields never refuse a write.** They're the to-do list for skills, and the measure of how complete an artefact is in views.
- **A kind needs `categories` to declare `expected`.**

### Gates

`gates` maps a status to the fields an artefact must have to arrive there.

- **`transition` and `create` check them.** A move to a gated status, or a create at one, is refused while a gated field isn't present (`unmet-gate`).
- **A gate doesn't restrict moves.** `transitions` still decide which moves are allowed, and a gate only adds a condition on arriving. A transition's `requires` stays, for a condition that depends on where the move starts.
- **Gates bind writers, as transitions do.** `check` doesn't report them, because a file can't say how it reached its status. A gated field that's also expected is reported as `overdue-field` once it's late.

## Link fields

**A link field is a relationship.** `links` names each link field, the relationship it records, and the kinds it may point at:

```yaml
links:
  related:
    targets: any
  requirements:
    relationship: threatens
    targets: [requirement]
  stakeholders:
    targets: [stakeholder]
    placeholders: true
```

- **The relationship** comes from the vocabulary in `relationships.yml`. By default it's the field's own name. Each entry there gives its inverse or says it's symmetric, and an `acyclic` relationship must never loop. A new relationship needs a reason in the change log: reuse one first.
- **A link field is declared in `fields` too**, as a string (one reference) or a list of strings.
- **It holds only qualified references** ([identity.md](identity.md#references)). Anything else, such as a reference to something outside the project or free text about something that has no kind yet, is an ordinary field and isn't in the graph.
- **`targets`** is `any`, or a list of the kinds it may point at. A reference to another kind is an error (`disallowed-target`). A reference to an artefact that doesn't exist is a warning (`broken-reference`), because it may still be in flight.
- **`targets` may name `element`, `deployment` and `workflow`,** the solution model's nodes, beside kinds or alone ([solution-model.md](solution-model.md#links-to-the-model)). A model reference in a field that doesn't name its node is `disallowed-target`. `any` means any kind, and allows no model reference.
- **Each relationship is written in one direction only.** Its inverse is derived by the index and shown by views, and fields that only hold an inverse aren't written. Writing a link never touches the file at the other end.
- **Links carry no properties.** A link that needs properties should be an artefact.
- **Whether a link field resets on a copy** is declared with `reset-on-copy`. A copy drops every link field anyway, and reports them.

### The relationship vocabulary

`relationships.yml`, at the root of this repository, lists every relationship a link field may record. Its schema is `schemas/relationships.schema.json`.

```yaml
relationships:
  parents:
    inverse: children
    acyclic: true
    description: The artefact is part of, or refines, each target, as a sub-requirement refines its parent.
  related:
    symmetric: true
    description: The artefact is related to each target, with no direction and no stronger meaning.
```

| Key | Meaning |
| -- | -- |
| `inverse` | The name of the derived relationship, from the target back. A graph uses it for the derived edge |
| `symmetric` | `true` if the relationship reads the same both ways. It has `inverse` or `symmetric`, never both |
| `acyclic` | `true` if the relationship must never loop. A symmetric relationship can't be acyclic |
| `owner` | The plugin that uses it, when only one plugin does. The core entries have none |
| `description` | What the relationship means, from the holder to each target. Required |

- **The core entries** are `parents`, `related`, `supersedes` and `stakeholders`.
- **Names are kebab-case and unique across the file,** inverses included, so a graph's edge names never clash. None ends in `-pending`.
- **An entry that only one plugin uses** is added with that plugin's definition, and names it as `owner`.

### Placeholders

A link field with `placeholders: true` may record an artefact that should exist but doesn't yet:

```yaml
stakeholders:
- stakeholder/STK-0001
stakeholders-pending:
- Head of Procurement
```

- **Only a link field with exactly one target kind** may allow placeholders, so the placeholder's kind is known. The exception is a field whose targets are only the solution model's, `element`, `deployment`, `workflow` or any of them: its placeholder is a part the model doesn't have yet, whose kind of node isn't known until it's modelled.
- **Placeholders go in a companion field, `<field>-pending`**, as a list of plain text. The link field itself holds only references, so a malformed reference is still caught. A `-pending` field on a link field that doesn't allow placeholders is an error (`placeholder-not-allowed`).
- **A graph shows each placeholder as an unresolved node** of the target kind, labelled with its text, or with no kind for the model's ([graph.md](graph.md#other-nodes)).
- **Resolving:** when an artefact of the target kind exists whose title field matches a placeholder's text, or for the model a node of a target `node` whose `title` matches it, the owner's check script reports it (`resolvable-placeholder`). With `--fix`, it moves the entry out of `-pending` and into the link field, as a reference.
- **A placeholder can lead to a request** to the target kind's owner ([requests.md](requests.md#requests-for-placeholders)).

## Derived values

A field with `derived` gets its value from an operation, not from a person.

```yaml
rating:
  type: string
  derived: {thresholds: {of: {product: [likelihood, impact]}, bands: {low: 1, medium: 5, high: 10, extreme: 17}}}
  stored: true
```

- **Operations are declarative data:** a tree whose nodes are operations, field names and constants. There are no string expressions and no code.
- **The catalogue of operations** grows only when the specification changes, and each new operation comes with its fixtures (`derive/`), which fix its exact meaning:

| Operation | What it gives |
| -- | -- |
| `lookup` | A value from a table keyed by one or more fields. A missing key gives no value, never an error |
| `count` | The number of links of a relationship, its inverse included. It can be narrowed to linking artefacts in one lifecycle category |
| `date-offset` | A date field, `created`, `updated` or `today`, plus an ISO 8601 interval (`P3M`). The interval is a constant or an operation |
| `via` | One field of the artefact that a single-reference link points to. A placeholder gives its text. A missing link gives nothing. A missing target gives nothing, with a warning |
| `product`, `sum`, `weighted`, `max` | Arithmetic over fields |
| `thresholds` | A number banded into named ranges |
| `person` | The person the operation is done with: its `confirmed-by`. Only in a `default` |

Each operation is a map with one key, the operation's name. Its forms:

```yaml
lookup:      {keys: [effort, value], table: {…}}       # nested maps, one level per key, in the keys' order
lookup:      {keys: [rating], scheme-table: {assessment: risk, table: review-interval}}
count:       {relationship: children, category: active}   # category is optional
date-offset: {from: today, interval: P6M}
via:         {link: parent-goal, field: title}
product:     [likelihood, impact]                       # sum and max take the same form
weighted:    {cost: 0.4, value: 0.6}                    # each field and its weight
thresholds:  {of: {product: [likelihood, impact]}, bands: {low: 1, medium: 5, high: 10, extreme: 17}}
person:      confirmed-by                               # the only form
```

- **An operand** is a field name, a number, or another operation. `product`, `sum` and `max` take two or more.
- **`lookup`** takes `table`, written in the definition, or `scheme-table`, a table from the scheme the project chose for one of the kind's assessments ([assessment-schemes.md](assessment-schemes.md)). Each key must be an enumerated field, or a field the assessment adds, and a `table` must cover every combination of the keys' values. A `scheme-table` that the chosen scheme doesn't have gives no value, never an error, just as a missing key doesn't.
- **`count`** names a relationship from the vocabulary, or an inverse (`children` counts the artefacts whose `parents` name this one).
- **`date-offset`** starts `from` a declared date field, or `today`, or one of the envelope's dates, `created` or `updated`. On a create, both are today. Otherwise they're the values the artefact held before the write, so a migration's `set` reads the `updated` it started with. Its `interval` is an ISO 8601 interval of whole days, weeks, months or years, or an operation that gives one. If the operation gives no value, neither does the `date-offset`, so a default that uses it isn't applied. Months and years are added first, then weeks and days. When the month reached is too short for the day, the date is that month's last day: 31 January plus `P1M` is 28 February, or 29 in a leap year.
- **`via`** follows a link field that holds a single reference.
- **`thresholds`** gives each band its lower bound, in ascending order. A value takes the highest band whose bound it reaches. A value below every bound gets no band.
- **`person`** gives the operation's `confirmed-by` ([writer-operations.md](writer-operations.md#the-contract-every-operation-shares)). An operation without one gives no value, so the default isn't applied. It's used only as a `default`, because only an operation has a person: `author: {default: {person: confirmed-by}}` makes the person who creates an artefact its author, unless the payload names someone else. A value taken from `confirmed-by` is confirmed by definition, so a `manual-review` field filled this way needs nobody to confirm it twice.

- **An operation may take another derived value as input**, as long as nothing loops. A loop makes the definition invalid.
- **Anything the catalogue can't express is `owner-only`.** Only the owning plugin computes it, and other writers leave the field alone. External engines, such as a Monte Carlo calculation, are owner-only.

**Stored or computed depends on what a value is derived from.**

- **A value derived only from the artefact's own fields may be stored** (`stored: true`). Every write recomputes it when its inputs change, and a writer never takes it from a payload. If a stored value disagrees with what the definition computes (someone edited it by hand), the check reports it (`stored-value-mismatch`) and fixes it with `--fix`. The index uses the computed value.
- **A value derived from other artefacts (`count`, `via`) is never stored.** Only the index computes it. Storing it would mean writing an artefact because another one changed.

## Defaults

A field's `default` is a constant, or an operation from the catalogue. **It's applied once, on create or copy,** when the payload doesn't give the field. After that, the field is ordinary data that a person may set, and changing the default's inputs doesn't change it.

**A default is an operation** when it's a map with exactly one key, and that key is an operation's name. Any other value is a constant. A field has a `default` or is `derived`, never both.

**Defaults are applied before `required` is checked,** so a field a default fills in counts as given. A default whose operation gives no value, such as `person` without a `confirmed-by`, leaves the field out, and a required field left out refuses the create (`missing-field`).

## Assessments

A kind may take one **assessment**, rated under an assessment scheme that the project chooses. The definition says what it requires of any scheme used for it:

```yaml
assessments:
  risk:
    requires:
      factors: [likelihood, impact]
      output: rating
      first-stage: inherent
```

The fields an assessment adds come from the scheme, not the kind, and an artefact records the scheme and version it was assessed under in `schemes`. Their keys must not clash with the kind's own fields or with the envelope.

**At most one assessment per kind.** Its first stage's keys have no prefix (`likelihood`, `rating`, `tier`), so a second assessment's keys would clash with them. The assessment keeps those bare keys. If a kind ever needs a second assessment, a later version may let it declare a prefix for its keys, which changes nothing already stored (D38). Schemes, and how an artefact is checked against its kind and its scheme together, are on [assessment-schemes.md](assessment-schemes.md).

## The change log

A definition may opt in with `change-log: true`. Then every artefact of the kind keeps a table under `## Change log`, at the end of the body, and every writer appends a row on every operation that changes the file. The table's form and wording are on [writer-operations.md](writer-operations.md). The change log isn't a body field, and no field holds it.

## When a definition is invalid

**A definition that doesn't match the meta-schema** is invalid (`definition-schema`). The meta-schema checks its shape: the keys, the schema subset and its nesting, the reserved names, placeholders only with one target kind, `types` or `codes` but not both, and the operations' forms.

**A definition that matches it** is still invalid when one part disagrees with another:

| Rule | Issue |
| -- | -- |
| Every field a key names is declared, or added by one of the kind's assessments: the title field (`title` by default), the type field, `required`, `expected`, `gates`, `summary-fields`, the lifecycle field, each link field, a transition's `requires`, the fields an operation reads, and the fields a migration renames to, maps, sets or lists for review | `undeclared-field-reference` |
| Every label names one of its field's values. Every code in `folders` is in `types`. The type field's `enum` is the kind's codes, or its type names | `undeclared-value` |
| The lifecycle field is a string with an `enum`. Every status the lifecycle names is in it, and so is every status `gates` names. If there are `categories`, every status has one. A kind with `gates` has a lifecycle, and a kind with `expected` has `categories` | `invalid-lifecycle` |
| A link field is declared as a string or a list of strings | `invalid-link-field` |
| A link field's relationship, and a `count`'s, is in `relationships.yml` | `unknown-relationship` |
| An operation's arguments fit it, as in [derived values](#derived-values). A value from `count` or `via` isn't `stored`. `person` is used only as a field's `default`, not nested in another operation | `invalid-operation` |
| Derived values don't read each other in a loop | `derived-loop` |
| A `lookup` table covers every combination of its keys' values | `incomplete-table` |
| The fields an assessment adds don't clash with the kind's own fields or with the envelope | `key-clash` |

A definition is checked against the meta-schema first, because only a valid shape can be checked further. The `definitions/` fixtures hold valid definitions, and an invalid one for each rule.

## Checking an artefact

Checking an artefact against its definition (the `check` operation) reports:

- the envelope: `kind`, `uid` and the identity fields present and well formed ([identity.md](identity.md));
- each field against its schema (`invalid-field`), and each required field present, with a section for each required body field (`missing-field`);
- the lifecycle field holding a declared status (`undeclared-status`);
- each expected field [present](#what-present-means), at the current category (`expected-field`) and at earlier ones (`overdue-field`);
- each link field holding qualified references to allowed kinds, and placeholders only where allowed ([identity.md](identity.md#references), `placeholder-not-allowed`);
- each stored derived value matching what the definition computes (`stored-value-mismatch`);
- keys the definition doesn't declare, as warnings (`undeclared-field`).

The definition is the one its `kind` names. Without a `kind`, nothing more is checked. A `kind` that disagrees with the code in `id` (`kind-mismatch`) still names the definition it's checked against.

An artefact is checked against the definition version it records, never a newer one ([provenance.md](provenance.md#an-artefacts-version)). The issues are codes from `issues.yml` ([conformance.md](conformance.md#issues)).

## Versions

**Every change to a released definition makes a new version.** That includes adding an enum value, which an older writer would otherwise report as an error, and it includes labels, descriptions, `summary-fields` and field titles.

- **A version that changes only labels, descriptions, `summary-fields` or field titles needs no migration steps.** It changes no artefact's validity, so migrating to it only records the new version.
- **A version that only loosens** leaves every valid artefact valid, and needs no `migrate`: the next write reaches it ([versions.md](versions.md#a-version-that-only-loosens)).
- **Any other change** may need migration steps, declared in the new version's `migration`.

How an artefact moves from one version to the next is on [versions.md](versions.md).
