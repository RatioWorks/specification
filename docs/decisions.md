# Decisions

The decisions that shape the Ratio specification, and why they were made. Add new ones at the end, dated. Don't rewrite an earlier decision: add a new one that replaces it, and say so.

## Background

Ratio is the family of Claude Code plugins for architecture work: Sullivan, Needs Must, Chesterton, Whiskey Tango, Cerberus, Ludgate, Armageddon and Soap Dispenser. They share one project repository of Markdown artefacts with YAML front matter. They agree on how through a family specification, which until now lived in Sullivan (`sullivan/spec/`, version 1.1).

The **Workbench** is a new surface for viewing, organising and reasoning over those artefacts: tables, boards, details and relationship graphs. Later it adds editing and an AI agent. Eventually it's for enterprise and solution practitioners who don't use text files, IDEs, CLIs or git. Its proposed artefact model (`workbench/docs/specs/sullivan-spec-artefact-model.md`) was written without sight of the family spec, and conflicted with it in many places. The decisions below come from reconciling the two, in a discussion on 2026-12-03.

## 2026-12-03

### D1. The files in git are the source of truth

Markdown files with YAML front matter, in git, stay canonical for the current horizon. Indexes and graphs (graphology now, Neo4j perhaps later) are derived, and can be rebuilt. A database as the source of truth, Notion included, would break every plugin.

### D2. Users, permissions and roles are out of scope

A multi-user version would add them later, probably as auth and permissions as a service. The Workbench's `requireUser()` seam leaves room for this.

### D3. One specification, with parallel writers (option B)

A separate specification that both the Workbench (TypeScript) and the plugins (Python) conform to, each with its own writers. A Workbench writer counts as the owner's writer when it conforms to the owner's type definition.

*Why:* the Workbench needs to edit every kind generically, from data, and can't depend on running each plugin's Python scripts. Two writers that agree on something outside both of them is also the first step of any later move to one implementation.

*Deferred:* moving the plugins into a monorepo, or porting them to TypeScript. That's decided later, on evidence: when the TypeScript writers pass the same fixtures as the Python ones, porting a plugin is mostly packaging. Check first that plugins (which install by copying files, with no build step) can run TypeScript, and that users have Node.

### D4. One user, one session at a time

For the proof of product (M1), only one session writes at a time. The Workbench and Claude Code share **the same checkout**, so the Workbench sees Claude Code's writes through its file watcher, and no push or pull is needed between them.

*Deferred, as multi-user concerns:* a lock both languages can honour (Python uses `flock` on the root folder, which Node has no built-in equivalent of), and where the ID counters live.

*Not deferred:* a TypeScript writer allocates IDs by the same algorithm as the plugins, `max(counter, highest on disk) + 1`, against the owner's counters, and saves the counter back. A scan of filenames alone would reissue the ID of a deleted file. A duplicate human ID is reported, and never renumbered: `uid` keeps the graph sound.

### D5. Serialisation, at three levels

1. **MUST:** front matter parses identically under YAML 1.1 (PyYAML) and YAML 1.2 (eemeli's `yaml`). In practice, quote any string that 1.1 reads as something else: dates, `yes`/`no`/`on`/`off`, strings that look like numbers.
2. **MUST, on update:** leave everything not being changed byte-identical, including comments, human edits and flow lists. Python makes targeted text edits; TypeScript uses the `yaml` Document API.
3. **SHOULD, on create:** one canonical form, PyYAML's existing style:
   - block style, 2-space indent, and list items not indented under their key;
   - single quotes where quoting is needed;
   - no line folding (unlimited width);
   - UTF-8 and LF, one blank line after the closing `---`, and a trailing newline;
   - keys in order: `provenance`, the identity fields, `kind`, then the owner's declared field order, with keys the writer doesn't recognise kept in place;
   - empty optional fields left out, unless the owner's definition says otherwise.

Conformance is checked with shared fixtures (payload → expected bytes). Byte-identical output isn't required beyond those fixtures.

*Found while deciding:* Needs Must's writer folds lines at 80 characters and Sullivan's at 100. Level 3 fixes both.

### D6. Provenance

```yaml
provenance:
  plugin: sullivan v0.1.0     # the owning plugin; for a Workbench write, its name only
  writer: workbench 0.1.0     # only when someone other than the owner plugin wrote the file
  definition: goal@1          # the kind's definition version the write was checked against
  architect: Brett Gullan
  session: 2026-12-03-1415
  source: kick-off workshop
  agent: claude-opus-5-5      # optional: a model drafted the content
```

- No `writer` means the owner plugin wrote the file, so every existing file keeps its meaning.
- `plugin` keeps its existing one-string form. The current spec's example in `identity.md` (separate `plugin` and `version` keys) is fixed to match what the writers actually do.
- `architect`, `session` and `source` are common keys. An owner may add its own, such as Cerberus's `skill`.
- Provenance records **creation**, and never changes. An **`updated-by`** block beside `updated`, with the same keys, records the last write, overwriting the previous one. Git holds the full history. This replaces the Workbench proposal's `updatedBy`.

### D7. `kind`, not `type`, in every writer

Cerberus writes `type: control` to mean the kind. It changes to `kind: control`. In the spec, a **type** is a sub-class within a kind.

### D8. The specification moves to its own repository

This repository, named **the Ratio specification**. Neither a plugin nor the Workbench owns it.

- **What moves here:** the principles, terms and change log; the repository, identity, project file, requests and formats pages; the register; the schemas; and the examples, which become conformance fixtures.
- **What's new:**
  - `relationships.yml`;
  - a meta-schema for type definitions;
  - pages on serialisation (D5) and provenance (D6);
  - later, the writer operations;
  - fixtures (payload → bytes, repo → graph, reference → path).
- **What stays in Sullivan:** the arc42 view, its intent kinds (`goal`, `quality-goal`, `stakeholder`), and `init` and coverage. Sullivan becomes the arc42 gateway, the tool for setting up a project, and one conformant plugin among the others.

*Rejected:* keeping the spec in Sullivan, which would make a commercial TypeScript product depend on one Python plugin's repo; and putting it in the Workbench monorepo, which would make the Python peers depend on a product repo, and might mean moving the spec twice.

### D9. The specification holds prose, data and fixtures, and no code

- Rules that a schema can't express are written in prose and pinned down by fixtures: allocating IDs, computing paths, resolving references, serialisation, the request lifecycle.
- Each implementation writes its own runner over the fixtures, so fixtures are language-neutral.
- The spec defines the subset of JSON Schema that type definitions may use, with valid and invalid fixtures. Python validates with `jsonschema`, and TypeScript converts the same schema to Zod.
- Derived values use a closed set of declarative operations: `lookup` (a table keyed by field values), `count` (links of a given relationship) and `date-offset` (a date plus an interval). Anything they can't express is **owner-only**: only the owning plugin computes it, and other writers leave the field alone. No expression language.
- CI here checks only that the spec is consistent with itself. Implementations may generate their own types from the data.

### D10. Every kind's type definition lives here

All of them, in `kinds/<kind>.yml`. Each names its owning plugin, and CODEOWNERS records who approves changes. Each kind's definition has an **integer version** (`goal@1`), bumped on a breaking change, and recorded in provenance as `definition` (D6).

The format still belongs to its owner. What changes is that it's published in a neutral place, not only inside the plugin. This partly reverses the clarification of 2026-12-01 in Sullivan's spec, "Sullivan publishes no schema for any kind". `_format.md` in project repositories stays, generated from the definition.

**Versions:** the spec is versioned `MAJOR.MINOR` per release. The project file's `version` keeps tracking the spec version that introduced its keys.

**How each side consumes it:** TypeScript through a data-only npm package, `@ratioworks/spec`. Python plugins keep their no-build-step model, and vendor a pinned copy of the definitions they own plus the fixtures, with a test that fails if the copy doesn't match the pinned version.

### D11. The artefact envelope (RAT-225)

The spec is written for the target state. Older files that don't meet it are reported, and each owner's check script brings them up to date. The spec has no rules for reading older forms: it doesn't infer `kind` from the provenance plugin and the ID code, it has no table of old plugin names (Whiskey Tango was once `risks`), and it doesn't read `type: control` as a kind.

**The envelope** is the set of keys the spec itself defines:

| Key | Rule | Written by |
| -- | -- | -- |
| `provenance` | MUST. Never changes (D6) | the writer, on create |
| `id`, `uid`, `project-id` | MUST | the writer, never taken from a payload |
| `derived-from` | only on a copy | the derive script |
| `kind` | MUST | the writer, never taken from a payload |
| `created`, `updated` | SHOULD. Quoted ISO dates, not datetimes | the writer |
| `updated-by` | only after the first update. If it's missing, the creating write was the last one | the writer |
| `derived: true` | only on a materialisation, which never has `id` or `uid` | the owner |

A file with no `kind` or no `uid` fails validation. If `kind` disagrees with the ID's code, that's an error.

**Every other field belongs to its kind's definition**, including `title`, `status`, `owner`, `priority` and `tags`. Field roles (an open topic) say which field plays which part.

- **A kind can't declare a field with an envelope key's name.** `type` isn't reserved: it's a real field for requirements and ACDs, and a definition names its type field in `type-field`.
- **Kind-specific fields are flat:** each is a top-level key in the front matter, with no `fields:` block. A value can still be structured (Cerberus's `catalogue` map). The meta-schema decides how deep it may nest.
- **`null` means absent.** A reader treats a key whose value is `null` exactly like a missing key.
- **Keys the definition doesn't declare** are kept (D5) and reported as warnings, never errors.

**The graph key is `uid`.** People see `<kind>/<id>`, because a human ID can belong to two kinds.

**The title field is `title`, unless a definition overrides it** with `title-field` (a stakeholder's is `role`). The meta-schema checks that the field it points to is declared. A definition that relies on the default but has no `title` field is invalid. Field roles should follow the same convention: by default a role is the field with its own name, and a definition names a field only when its own is different.

**Every key is kebab-case.** This covers every key the spec defines: in artefact front matter, type definitions, the project file, the request header and the register. It also covers the fields an owner adds. snake_case and camelCase aren't allowed. Values aren't affected: kind names are already kebab-case, and references keep their form. A plugin's own config (`.needs.yml` and so on) is the plugin's to name.

**Body fields.** The spec defines how a definition declares a field held in the body, and how writers read and update one. Which headings a kind uses is its owner's choice. A kind that declares no body fields has one free-text body.

- **Declared as data:** `body: Purpose`. This replaces the string form `in: 'body: ## Purpose'` in Sullivan's `_format.md`, which generated `_format.md` files may keep showing.
- **Where it is:** a level-2 heading whose text matches exactly. Its value is the Markdown from that heading up to the next level-1 or level-2 heading, trimmed. Lower-level headings inside belong to the field.
- **Its value is always a Markdown string.** A field held in the body can't be an enum or a number.
- **Empty:** an empty section is an empty value. A definition may also declare a placeholder that reads as empty, such as Chesterton's `_None._`.
- **Updating** a body field replaces only that section's text. Every other byte stays the same (D5 level 2 applied to the body).
- **Headings the definition doesn't declare**, and any text before the first heading, are free text. They're kept and never validated.
- **The proposal's `sections` become body fields.** A required section is a required body field.
- **Not fields:** the `## Change log` table that Needs Must, Chesterton, Whiskey Tango and Cerberus keep. It's for its owner only, and other writers leave it alone. Whether a Workbench edit adds a row to it is a question for the writer operations.

**The top heading** `# <id> — <title>` is presentation, never a field, and readers ignore it. On create it's written with an em dash. When the title changes, a writer rewrites the heading only if it still matches the form it would have generated from the old title.

**`version`** in requirements, ADRs and risks is the owner's revision number for the artefact. It isn't the definition version, which is `provenance.definition` (D10). It stays an owner field, and each definition says what it means.

*Replaced from the Workbench proposal:* `type` as the kind (now `kind`), `id` as the graph key (now `uid`), the `fields:` block (now flat fields), `schemaVersion` (now `provenance.definition`), the required envelope keys `title`, `status` and `owner` (now kind fields), `sections` (now body fields), and camelCase keys (now kebab-case).

**What the peers must change:**

- **Every writer:** write `kind` and `uid` on every artefact. Use kebab-case for every key, and rename existing snake_case fields (for example Whiskey Tango's `review_date`, `treatment_plan` and `likelihood_label`, and Sullivan's `open_questions`), in what they write and in the drafts their `_format.md` describes.
- **The project file:** `project_id` becomes `project-id`.
- **The register:** `type_field` and `data_files` become `type-field` and `data-files`, along with any other snake_case keys.
- **Sullivan:** top heading `# <id>: <title>` becomes `# <id> — <title>`.
- **Cerberus:** `type: control` becomes `kind: control` (D7).
- **Each owner's check script:** report files without `kind` or `uid`, and files with snake_case keys, and fix them.

### D12. Enumerated fields, and at most one lifecycle field (RAT-226)

The spec doesn't force every kind into one lifecycle. Some kinds have no real lifecycle, and those that do need their own. Instead it follows the pattern that GitHub Projects, Airtable, Notion, Linear and Jira all reach: enumerated fields are first-class, at most one of them is the status, and views across kinds work through a small fixed set of categories, not a shared lifecycle.

**Enumerated fields.** A kind declares zero or more of them, with `enum` from the JSON Schema subset (D9).

- **The order of the values is meaningful.** It's the order of columns and of sorting.
- **A list whose items are an enum** (fixed tags, say) counts as well. A card shows in each column it matches.
- **A definition doesn't mark which fields can be grouped.** A view can group by any single-value field, using its distinct values. What an enum adds is columns known in advance, in order, including empty ones. Which field a view groups by is a setting of the view (RAT-230).

**At most one lifecycle field.** A kind may name one enumerated field as its lifecycle, which gives it extra meaning. A kind without one is still valid.

```yaml
lifecycle:
  field: status              # optional: the default is status (the convention in D11)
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

- **`starting-status`** is the status a new artefact gets. **`create-statuses`** lists the others an artefact may be created with (Chesterton allows `accepted` and `rejected`). When it's left out, a new artefact always starts at `starting-status`.
- **Categories are optional, from a fixed set:** `proposed`, `active`, `done` and `retired`. If a kind gives categories, it gives one for every status. A kind that gives none just doesn't appear in views that group across kinds by category. Each owner maps its own statuses in its kind's definition.
- **Transitions are optional.** When they're declared, a writer may make only the moves listed.
  - A transition may list the fields it **requires**: Chesterton's `supersede` needs the replacing ADR, and Needs Must's confirmation needs whoever confirmed it. The writer refuses the move without them.
  - A transition may be **owner-only**, like a derived value (D9): only the owning plugin makes it. Chesterton's `supersede` also changes the ADR it replaces.
  - What a writer does to carry out a transition (change-log rows, links, side effects) is for the writer operations (RAT-234).
- **A kind's other state fields stay ordinary enums.** Examples are a control's `implementation-status` and `applicability`, and an ACD's `validation-status`.

**Checking a file, and edits by hand.** A file holds only its current status, not the one it came from, so a file edited by hand can't be checked against the transitions.

- **Checking a file** confirms that the lifecycle field holds a declared status. A status that isn't declared is an error.
- **Transitions bind writers, never edits by hand.** A writer checks a move against the status on disk. A status a person set by hand becomes the starting point for the next move.
- **A writer won't move an artefact whose status isn't declared.** A person corrects it first.
- **Only the transition operation changes the lifecycle field.** An update never does.

*Replaced from the Workbench proposal:* a required lifecycle for every kind, the required `status` envelope key (already removed by D11), `initial` (now `starting-status`), and stages required for every status (now optional categories).

*Effect on field roles (RAT-228):* the `status` role is now the lifecycle field, and the `category` role overlaps with `type-field`. That leaves `priority` and `person`, and the topic may reduce to "a view can group by any field".

**What the peers must change:** nothing yet. Each owner declares its lifecycle, categories included, when its kind's definition is written (`kinds/<kind>.yml`). Chesterton's transitions in `adr-status.py`, and Needs Must's confirmation rule, are recorded there as data.

### D13. Link fields and the relationship vocabulary (RAT-227)

**A link field is the relationship.** Each kind declares its link fields, and each one names a relationship from the vocabulary. By default the relationship is the field's own name (the convention in D11). A field holds one reference or a list of them, as its schema says.

```yaml
# kinds/risk.yml
links:
  related:
    targets: any
  requirements:
    relationship: threatens
    targets: [requirement]
```

**The vocabulary is one file, `relationships.yml`.** Each entry gives its inverse or says it's symmetric. An entry marked `acyclic` must never loop, and a loop is an error.

```yaml
parents:      { inverse: children, acyclic: true }
related:      { symmetric: true }
supersedes:   { inverse: superseded-by, acyclic: true }
stakeholders: { inverse: stakeholder-of }
threatens:    { inverse: threatened-by, owner: whiskey-tango }
```

- **The core entries** are `parents`, `related`, `supersedes` and `stakeholders`. An entry that only one plugin uses names its owner.
- **Reuse before adding.** A new relationship needs a reason in the change log. The proposal's rule against `related` is dropped, because every plugin already writes it.
- **`derived-from` stays an envelope key** (D11). It holds `uid`s and may point across projects. The graph shows it as lineage, not as a relationship from the vocabulary.

**Each relationship is written in one direction only, and the inverse is always derived.** The index works out the inverse, and views show it. Fields that only hold an inverse aren't written. A reader of the raw file loses the back-link. In return the two ends can never disagree, and writing a link never touches the file at the other end.

*Rejected:* mirrored pairs (both fields declared, kept in step by the writer, merged by the index, with a warning when they disagree). It keeps back-links readable in plain files, at the cost of a rule both writers must follow, and a whole class of errors.

**Every stored reference is qualified,** as `<kind>/<id>`. A bare ID is an older form: it's reported, and the owner's check script qualifies it. A reference then resolves without reading any definition.

- **Qualified references are enough. Link fields don't hold `uid`s.** Within a project, `<kind>/<id>` names one artefact:
  - a human ID is never reused or renumbered (D4);
  - the path is computed, so moving a file doesn't break a reference;
  - the index turns each reference into a `uid` when it builds the graph.

  `uid`s would make links unreadable to people and AI, and a writer would need the index to write one. A renamed kind is a breaking change with its own migration. A reference to a duplicate human ID is reported as ambiguous, and the duplicate is already an error.
- **Across projects**, `<project-id>/<kind>/<id>` is the readable form, and `uid` stays the canonical identity. Such a reference is a node outside this project in the graph.
- **A target that doesn't exist** is a warning, because it may still be in flight. **A target of a kind the field doesn't allow** is an error.

**A link field holds only references to artefacts.** Anything else is an ordinary field, and isn't in the graph:

- references that point outside the project (Whiskey Tango's `compliance`, a list of `{framework, control}`);
- free text about things that have no kind yet (Needs Must's `satisfies`, design elements, and `verified-by`, tests or checks). Each can become a link field once its target kind is in the register.

Whether a field resets when an artefact is copied is declared on its own, not implied by its being a link field.

**Placeholders.** A link field may record an artefact that should exist but doesn't yet, such as a stakeholder named in a workshop before anyone has written one up.

```yaml
# in the definition
links:
  stakeholders:
    targets: [stakeholder]
    placeholders: true

# in the artefact
stakeholders:
- stakeholder/STK-0001
stakeholders-pending:
- Head of Procurement
```

- **Only a link field with exactly one target kind** can allow placeholders, so the placeholder's kind is known without being written down.
- **Placeholders go in a companion field, `<field>-pending`,** as a list of plain text. The link field itself holds only references, so a malformed reference is still caught. The JSON Schema subset also has no `oneOf` to mix value types in one list. The suffix `-pending` is reserved: a kind can't declare a field that ends in it.
- **The graph shows each placeholder as an unresolved node** of the target kind, labelled with its text.
- **Resolving.** When an artefact of the target kind exists whose title field (D11) matches a placeholder's text, the owner's check script reports it. With `--fix`, the script moves the entry out of `-pending` and into the link field, as a reference.
- **A placeholder can trigger a request.** The owner of the artefact that holds the link may raise a request to the target kind's owner, with `raised-for` set to that artefact.

*Rejected:* mixing placeholders and references in one field (a malformed reference would quietly become a placeholder), and creating draft stub artefacts (a plugin can write only the kinds it owns).

**Requests form a separate layer.** `raised-for` and `completed-artefact` aren't relationships between artefacts: requests are transient, and nothing references them. The index may read `working/` and show them as a separate layer of transient edges, keyed by the request's file path, since a request has no `uid`. The requests page defines these fields, and they aren't in `relationships.yml`.

**Links carry no properties of their own.** The proposal allowed a `note` on an edge, and that's gone. A link that needs properties should be an artefact.

*Replaced from the Workbench proposal:* the generic `links: [{rel, to}]` list (now named link fields), bare IDs as targets (now qualified references), `from`/`to` in the vocabulary (now `targets` on each link field), `cardinality` (now the field's schema), the envelope's `parent` (now the `parents` link field), and notes on edges.

**What the peers must change:**

- **Needs Must:**
  - stop writing `children`;
  - `stakeholders` holds only references, with names in `stakeholders-pending`;
  - `satisfies` and `verified-by` become text fields;
  - separate resetting on a copy from being a link field;
  - qualify every reference.
- **Chesterton:** stop writing `superseded-by`. Supersede still moves the old ADR to `superseded` as a transition (D12). Qualify every reference.
- **Whiskey Tango:** qualify every reference, including bare IDs in `related`.
- **Cerberus:**
  - its catalogue control ID moves from `derived-from` to `catalogue.control`, so `derived-from` means only lineage;
  - its generic `links` field becomes a named relationship, with the name chosen by Cerberus's owner (`addressed-by` is a working name);
  - qualify every reference.
- **Sullivan:** qualify every reference (its examples already do).

### D14. Common fields, not roles (RAT-228)

**There's no roles mechanism.** The proposal mapped each kind's fields to common roles (`title`, `status`, `priority`, `person`, `category`). Instead:

- **`title`** is settled by D11, and **`status`** by D12.
- **`category`** duplicates `type-field`, and types belong to their kind, so grouping by type across kinds means little.
- **Priority doesn't compare across kinds.** A requirement's MoSCoW `priority`, a goal's rank and a risk's derived `band` are different scales, and mapping them onto one would make up an answer. A view across kinds sorts within each kind, by the enum's declared order (D12) or by numeric order.
- **A person role would blur fields that mean different things.** `owner` and `author` already mean the same in every kind that has them. A stakeholder's `person` and an ADR's `decision-makers` mean something else.

**Common fields.** The spec keeps a short list of them. A kind doesn't have to have any. But if a kind records one of these things, it uses the common name, meaning and form. That way a field with the same name means the same thing in every kind, and views across kinds group by it directly, with no mapping. The spec also guards against the riskier kind of drift: the same name used with different meanings.

| Field | Meaning | Form |
| -- | -- | -- |
| `title` | What the artefact is called | Text. A kind may name a different field with `title-field` (D11) |
| `status` | Its lifecycle field (D12) | An enum. A kind may name a different field with `lifecycle.field` |
| `owner` | Who is accountable for it | Text: a person or a role, or `TBC` |
| `author` | Who wrote it down | Text |
| `source` | Where it came from: a workshop, a document or a conversation | Text |
| `tags` | Free tags | A list of text |
| `related` | Related artefacts | A link field (D13) |

- **Only `title` and `status` can be overridden,** because they carry structural meaning: the card heading and the lifecycle. No other common field can.
- **Priority stays with each kind.** It uses the field and the scale that suit its domain.
- **People are text.** Users are out of scope (D2). `owner` may later become a reference to an artefact, with placeholders for names not yet recorded (D13).
- *Future:* **a kind may derive a common field from its own fields.** For example, an ADR might keep a `decision-owner` link and resolve `owner` as text taken from the artefact it points to. This would be a new derived-value operation that reads through a link, and it belongs with derived values (RAT-229). Like any derived value (D9), other writers wouldn't write it.

**The `manual-review` flag.** A field's definition may set `manual-review: true`. That means a person settles its value with the architect, even when a request or a model suggests one. When it's left out, it's false.

- It replaces `person: true` in today's formats, a name that would read as "this field is a person".
- A person editing in the Workbench satisfies it. A value that only a model or a request supplied doesn't.

*Replaced from the Workbench proposal:* roles (`title`, `status`, `priority`, `person`, `category`).

**What the peers must change:** in each kind's definition and in its generated `_format.md`, `person: true` becomes `manual-review: true`. The common field names already match what the plugins write.

### D15. Derived values, defaults and labels (RAT-229)

**This replaces D9's bullet on derived values.** The rest of D9 stands. The rule behind it is unchanged: the spec holds data, never code. What loosens is the fixed set of three operations.

**Operations.**

- **Operations are declarative data:** structured trees whose nodes are operations and field names. There are no string expressions, and no code.
- **The spec keeps a catalogue of operations that grows when the spec changes.** Each new operation comes with its fixtures, so every implementation gives the same results.
- **An operation may take another derived value as input**, as long as nothing loops.
- **Anything the catalogue can't express is owner-only.** Only the owning plugin computes it, and other writers leave the field alone. This includes external engines, such as a Monte Carlo or FAIR calculation.

**The catalogue starts with these operations.** Their exact meaning comes with their fixtures:

| Operation | What it gives |
| -- | -- |
| `lookup` | A value from a table keyed by one or more fields. A missing key gives no value, never an error |
| `count` | The number of links of a relationship, its inverse included (D13). It can be narrowed to linking artefacts in one lifecycle category (D12) |
| `date-offset` | A date field, or `today`, plus an ISO 8601 interval (`P3M`). The interval is a constant or an operation |
| `via` | One field of the artefact that a single-reference link points to. A placeholder (D13) gives its text. A missing link gives nothing. A missing target gives nothing, with a warning |
| `product`, `sum`, `weighted`, `max` | Arithmetic over fields, for assessment schemes (RAT-248) |
| `thresholds` | A number banded into named ranges |

**Stored or computed depends on what a value is derived from.**

- **A value derived only from the artefact's own fields may be stored** (`stored: true`). Then readers see the value without needing to know how it's worked out.
  - **Any write recomputes it** when its inputs change, and any writer can do that from the definition. A writer never takes a stored derived value from a payload.
  - **If a stored value disagrees with what its definition computes** (someone edited `likelihood` by hand, say), the check script reports it, and fixes it with `--fix`. The index uses the computed value.
- **A value derived from other artefacts (`count`, `via`) is never stored.** It changes whenever a different file changes, and storing it would mean writing an artefact because another one changed. Only the index computes it.

**Defaults.** A field may give its `default:` as an operation. The default is applied once, on create or copy. After that, the field is ordinary data that a person may set, and changing its inputs doesn't change it. Whiskey Tango's `review-date` is a field with a default (the write date plus an interval for its rating), not a derived value.

**Labels go on the enum.** An enumerated field (D12) may give a label for each value:

```yaml
likelihood:
  type: integer
  enum: [1, 2, 3, 4, 5]
  labels: {1: Rare, 2: Unlikely, 3: Possible, 4: Likely, 5: Almost certain}
```

Labels aren't derived values, and they aren't stored in artefacts. Views and `_format.md` show them.

**Tables, and assessment schemes.** A kind's own tables are data in its definition. Scales and methods that vary by organisation (a risk's matrix, its rating bands, its review intervals) are **assessment schemes**, settled separately (RAT-248). What's agreed so far:

- **The current assessment lives on the artefact,** and git keeps the history. Repeated assessments as artefacts of their own are deferred.
- **Flat keys named by stage.** The inherent stage has no prefix, and other stages are prefixed (`residual-rating`), so the shape is the same under every scheme.
- **Each artefact records the scheme and version it was assessed under.** A stored result is never quietly re-rated: changing a scheme re-rates an artefact only when a person asks.
- **Schemes are copied into the project file at init** from a library. The spec ships neutral schemes only, never one organisation's policy.

*Replaced from the Workbench proposal:* "derived values are never written to the artefact file" (now: values derived from the artefact's own fields may be stored).

**What the peers must change:**

- **Whiskey Tango:**
  - keep storing `band` and `residual-band`, renamed to kebab-case, until its assessment scheme replaces them (RAT-248);
  - stop writing `likelihood_label`, `consequence_label` and their residual versions;
  - `review-date` becomes a field with a default;
  - the heat map and review intervals stop being built into the writer, and move to an assessment scheme.
- **Others:** nothing yet.

### D16. Display hints go in views, and definitions keep what a kind means (RAT-230)

The proposal's `display` block mixed three things: one product's way of presenting things (`icon`, `colorToken`), the settings of a view (`card`, `tableColumns`, `facets`, `defaultSort`), and what a kind means (`label`, `labelPlural`). Only the last belongs in a type definition.

**Presentation and view settings go in views, outside the spec.** Icons, colours, card fields, table columns, facets and default sorting go in the **Workbench view config**, keyed by kind. That config is the product's defaults, and saved views and URL state sit on top of it. This is the repository principle that context lives in views, like Sullivan's arc42 view. A neutral spec doesn't name an icon set or one product's design tokens. Whether a project can have its own Workbench settings is a Workbench question, related to RAT-231.

**The definition keeps what a kind means:**

- the kind's name for people: `label`, `label-plural` and `description`;
- field titles and descriptions, in the JSON Schema;
- enum value labels (D15), and the order of enum values (D12);
- **`summary-fields`** (optional): an ordered list of the fields that best sum up an artefact of the kind (`[rating, category, owner]` for a risk). It says which fields matter, not how to show them. Cards, default table columns, exports and AI summaries can all use it. It also lets a tool with no config for a kind, such as a new plugin's, show it sensibly. When it's left out, a tool shows the title and the lifecycle field.

**Views work out the rest from the definition**, with no hints:

- facets come from enumerated fields, the lifecycle field and its categories (D12), link fields (D13) and the common fields (D14);
- sort order comes from the declared order of enum values (D12);
- a board that mixes kinds uses D12's categories as its columns, and a kind with no categories doesn't appear on it.

*Replaced from the Workbench proposal:* the `display` block (`icon`, `colorToken`, `card`, `tableColumns`, `facets`, `defaultSort`). Also `labelPlural`, now `label-plural`.

**What the peers must change:**

- **The Workbench architecture document**, §6.4 and §7:
  - views read the Workbench view config, not `display.*`;
  - each kind's icon and colour token move into the view config;
  - board columns for mixed kinds come from D12's categories;
  - the common field set is D14's;
  - "type" becomes "kind" (D7).
- **Owner plugins:** nothing. Each definition gains `label`, `label-plural`, `description` and, optionally, `summary-fields` when it's written.

### D17. The index is never part of the repository, and the spec defines the graph format (RAT-231)

**Where an index goes.** An index or a cache is never part of the repository. The Workbench proposal's `.ratio-index/graph.json` isn't an artefact, a materialisation or a data file. If it were committed, it would change on every write, cause merge conflicts and go stale.

- **A tool's cache lives in the user's cache folder** (`~/.cache/ratioworks/…`, or the platform's equivalent), keyed by `project-id` together with the checkout's path, because two checkouts of one project can differ.
- **`ratio index` writes to stdout, or to a path given with `--out`.** CI and exporters pipe the output or name a file, so there's no default file in the repository.
- **Tools ignore dot-directories at the repository root.** Sullivan's coverage report doesn't list them, so a gitignored cache that someone adds stays harmless. The dot-files the family already keeps at the root (`.project.yml`, each plugin's config) are unaffected.
- **A tool's settings for a project**, such as Workbench views (D16), are tool state and are kept outside the repository too. Shared views for a team are a later topic.

**The graph format is part of the spec.** The "repo → graph" fixtures (D8) need a defined output. Exporters (Jira, ServiceNow, Backstage) need a format that a single product release can't change under them, and the Python plugins can read and produce it as well. The spec defines it with a JSON Schema, versioned with the spec:

- **Nodes for artefacts:**
  - `uid`, `kind`, `id`, `project-id` and `path`;
  - the front matter as written, with its flat keys (D11);
  - body fields (D11);
  - derived values, including those that are never stored (D15);
  - the lifecycle category (D12);
  - any issues found when checking it.
- **Other nodes:** placeholders (D13), and nodes outside the project for references across projects.
- **Edges:**
  - `from` and `to` (as `uid`s), and `relationship`;
  - `declared` or `derived` (an inverse);
  - the layer: `artefact`, `request` (transient, D13) or `lineage` (`derived-from`).
- **Left out:**
  - definitions, which consumers read from `@ratioworks/spec` or the vendored copy (D10);
  - a generation timestamp, so that the same repository always gives the same bytes and fixtures can compare them.
- **Extras:** a tool's own format, such as the Workbench's `RatioIndex`, may be a superset, with its extras under a key carrying its own namespace. A tool may add a timestamp there.

The format's exact shape comes with its fixtures (RAT-232).

*Replaced from the Workbench proposal:* `.ratio-index/graph.json` in the repository. Also §1.10's index output, which was "informative" and is now normative: `generatedAt` is gone, `id` is replaced by `uid` as the node key (D11), and `type` is replaced by `kind` (D7).

**What the peers must change:**

- **The Workbench:**
  - the CLI drops `.ratio-index/`, for `--out` or stdout plus the user's cache folder;
  - `RatioIndex` follows the spec's graph format, with any extras under a namespaced key;
  - its golden files move to the spec's "repo → graph" fixtures;
  - the architecture document is updated to match.
- **Sullivan:** the coverage report skips dot-directories at the root.

### D18. Conformance fixtures, and one sample repo (RAT-232)

**Each fixture is a directory, and a `case.yml` in it says what it tests:** the operation, its inputs, and the expected result. The result is either the expected files, or the issues expected. Each implementation writes its own runner, which reads `case.yml` (D9). Nothing here is code an implementation imports.

```
fixtures/
  serialise/        payload + definition → bytes of the new file           (D5 level 3)
  update/           file + change → bytes (unchanged bytes kept, body sections)   (D5 level 2, D11)
  ids/              counters + files on disk → next ID                      (D4)
  resolve/          reference + repo → path, or an issue                    (D13)
  derive/           fields → the value each operation gives                 (D15)
  definitions/      valid and invalid type definitions                      (D9, D11–D16)
  artefacts/        definition + artefact → valid, or which issues          (D11–D13)
  graph/            repo → graph                                            (D17)
  project-files/, requests/, drift/   Sullivan's examples, at the target state
  migrate/          older file → issues reported + fixed bytes              (D11)
  writer/           the writer operations, later                            (RAT-234)
  sample-repo/      the sample project (below)
```

**Issues are compared by code, not by message.** `issues.yml` lists every issue's code and its level, error or warning. Example codes: `missing-kind`, `bare-reference`, `broken-reference`, `undeclared-status`, `stored-value-mismatch`, `ambiguous-reference`. Fixtures expect codes, and the graph's issues (D17) use the same codes. Each implementation words its messages its own way.

**Runners must be able to fix what would otherwise vary between runs:** the clock (`today`), the source of new `uid`s, and the provenance values (plugin and version, `architect`, `session`). `case.yml` supplies them. An implementation's writers must accept them, or no file a writer creates could be compared byte for byte.

**One sample repo, owned by the spec, kept clean.**

- **A small, realistic project at the target state**, using only kinds in the register: goal, quality-goal, stakeholder, requirement, acd, adr, risk and control. It covers:
  - every core relationship, placeholders, lifecycle categories, and both stored and computed derived values;
  - requests in `working/`;
  - one reference to another project.
- **It's the input to the main graph fixture,** and the project the Workbench develops and demonstrates against. The Workbench has no sample repo of its own.
- **Each error case goes in a small repo of its own,** so the sample repo stays valid and each failure is isolated.
- **A large repo for performance testing** (about 2,000 artefacts) is generated by the Workbench from the spec's kinds. It's tooling, not a fixture.
- **Kinds that aren't in the register** (`debt`, `dr-plan`, named in the Workbench architecture document) stay out until an owner registers them.

**Graphs are compared as parsed JSON, in a defined order.** Nodes are sorted by `uid`, and edges by `from`, then `relationship`, then `to`. **This refines D17:** a repository always gives the same graph content in the same order, not the same bytes. Making both languages agree on JSON formatting would be extra work, and would prove nothing.

**Where expected outputs come from.** The reference implementation (Needs Must, for what it covers) produces the first expected outputs. A person reviews them, and they're never regenerated without review. Changing an expected output is a change to the spec, with a row in the change log.

**How the peers get them (D10).** The fixtures ship in `@ratioworks/spec`. Each Python plugin vendors a pinned copy, which replaces the hand-copied `tests/data/family/`. Moving Sullivan's examples here, brought to the target state, is part of RAT-235.

CI here checks that the fixtures are well formed:

- every `case.yml` matches its schema;
- every expected file parses;
- every issue code is in `issues.yml`;
- every definition a fixture names exists.

**What the peers must change:**

- **The Workbench:**
  - use the spec's sample repo and fixtures, not a `fixtures/sample-repo` of its own;
  - generate its large repo for performance testing;
  - write a runner;
  - drop `debt` and `dr-plan` from the architecture document's examples, unless they're registered.
- **Each plugin:**
  - vendor the fixtures in place of `tests/data/family/`, and write a runner;
  - make its writers accept a fixed clock, `uid` source and provenance values.

### D19. Version skew: read what's newer, migrate what's older (RAT-233)

**An artefact's version** is `updated-by.definition` if that's present, and otherwise `provenance.definition`. Provenance records creation and never changes (D6). `updated-by` has the same keys, so every update records the definition version it was checked against.

**When the version is newer than the writer knows: read it, don't write it.**

- **The writer shows the artefact.** Link fields it knows still produce edges, and fields it doesn't recognise are shown as they are. It reports `newer-definition` as a warning.
- **It doesn't check the artefact against its older definition,** which would report errors that aren't real (a new enum value, say).
- **It refuses every write,** and tells the person to update the tool or the spec package.
- **An artefact of a kind the reader has no definition for** is treated the same way.

**An artefact at an older version stays valid under the version it was written with.**

- **Every released version of every definition is kept, and never changes.** A reader checks an older artefact against its own version, and reports `older-definition` as information.
- **This replaces D10's `kinds/<kind>.yml`.** Definitions live in `kinds/<kind>/<n>.yml`, one file per version.

**Updating an older artefact requires migrating it first, explicitly.** A migration changes fields nobody asked to change, so doing it silently during an unrelated update would break D5 level 2.

- **`migrate` is a writer operation of its own** (RAT-234). An update to an older artefact is refused until it's migrated.
- **The Workbench may offer "migrate, then edit"** as one confirmed step, showing the diff.
- **The owner's check script reports older artefacts,** and migrates them with `--fix` where the migration is declared.

**Migrations are declared as data where possible.** Each new version may declare how to reach it from the one before:

```yaml
# kinds/risk/3.yml
version: 3
migration:                     # from version 2
  rename: {consequence: impact}
  remove: [likelihood-label, consequence-label]
  map: {status: {retired: closed}}
  set:                         # values for new fields, using D15's operations
    review-date: { date-offset: { from: updated, interval: P6M } }
  manual-review: [rating]      # fields a person must confirm afterwards
```

- **Any conformant writer may apply a declared migration** (D3). Anything that can't be declared is owner-only.
- **A migration runs one version at a time.** Going from 1 to 3 applies 1→2, then 2→3.
- **Migrations get their own fixtures,** in `migrate/` (D18).

**When a version is bumped: whenever the set of valid artefacts changes, in either direction.** Adding an enum value counts, because an older writer would otherwise report a valid value as an error. Only changes that affect no artefact's validity leave the version unchanged: labels, descriptions, `summary-fields` and field titles.

**Assessment schemes follow the same rules.** The scheme version recorded on the artefact (D15) plays the part of `definition`. The difference is that re-rating under a new scheme version always needs a person. A declared mapping between versions may suggest values, but a person confirms them (RAT-248).

**The spec's own version follows the same rule, one level up.** A tool that implements an older spec than the project file's `version` (D10) reads the project, but doesn't write the project file.

**What the peers must change:**

- **Every writer:**
  - record `definition` in `updated-by` on every update;
  - refuse to write an artefact at a newer version, or of a kind it doesn't know;
  - refuse to update an older artefact until it's migrated.
- **The owners' check scripts:** report older artefacts, and migrate the declared ones with `--fix`.
- **The Workbench:** show newer and unknown kinds read-only, and offer "migrate, then edit".

### D20. The writer operations (RAT-234)

Every writer, Python and TypeScript alike, implements the same seven operations, with the same results. Their fixtures go in `writer/` (D18).

**A contract every operation shares.**

1. **Check everything before touching anything.** An operation that fails uses no ID, saves no counter, creates no project file, and writes nothing. This generalises the writer's order of operations in the identity rules.
2. **One operation changes one artefact file,** with an atomic save, and creates a new file exclusively. An action that touches two files is a sequence of operations, and the spec doesn't promise it's atomic across files. Chesterton's supersede is an example: a link on the new ADR, then a transition on the old one.
3. **A guard against changes made in between.** Every operation on an existing file takes a hash of the content it's based on, and refuses with `conflict` if the file has changed since. This replaces the Workbench's planned `expectedMtime`: a hash works the same in both languages, and can be used in fixtures.
4. **Every operation has a dry run.** It returns the bytes it would write, its side effects and any issues, and changes nothing. This is the Workbench's patch preview.
5. **Inputs that would otherwise vary are passed in** (D18): the clock, the source of `uid`s, and the provenance values, including the writer's name.
6. **Issues come back as codes** from `issues.yml` (D18).
7. **Confirming `manual-review` fields** (D14). An operation that sets one must carry `confirmed-by`, naming the person, and is refused without it.
   - In the Workbench, the person editing is the confirmer, and an agent's proposal is confirmed when someone accepts it.
   - A plugin asks the architect. Needs Must's `--confirm-status` is an example.

**The operations.**

| Operation | Checks | Writes | Side effects |
| -- | -- | -- | -- |
| `create` | The payload against the definition. The starting status, or one in `create-statuses` (D12). Qualified references, and allowed target kinds (D13). `manual-review` confirmations | The envelope (D11), with `writer` in provenance when the writer isn't the owner (D6). Defaults and stored derived values (D15). Body fields under their headings, and the top heading. The canonical form (D5 level 3), created exclusively | The ID counter (D4). `_format.md` refreshed. The `plugins` entry, for the owner only |
| `update` | The artefact is at the current version (D19). No changes to identity, `kind`, derived values or the lifecycle field. The result is valid | Targeted edits only (D5 level 2). A field set to `null` is removed. Stored derived values are recomputed when their inputs change. The top heading is rewritten when the title changes (D11). `updated` and `updated-by` | — |
| `transition` | The target status is declared, and the move is allowed from the current one. Required fields are present. The move isn't owner-only for this writer (D12) | The lifecycle field, the required fields, `updated` and `updated-by` | — |
| `link`, `unlink` | It's a link field, the reference is qualified, and the target kind is allowed. A missing target is a warning, not a refusal. A loop in an `acyclic` relationship is refused. A placeholder is accepted only where the field allows them | The reference, or a `-pending` entry. `link` may resolve a placeholder, moving it from `-pending` into the link field. An emptied list's key is removed. The target's file is never touched (D13) | — |
| `migrate` | The declared migration steps exist. No step is owner-only for this writer (D19) | Each step in turn, then `updated-by.definition` set to the new version. The result lists the `manual-review` fields to confirm | — |
| `copy` | The source has a valid `uid` | The copy rule in the identity rules: a new `id` and `uid`, the destination's `project-id`, `derived-from` and fresh provenance. The starting status. Declared fields reset, and link fields dropped and reported | The ID counter, and `_format.md` |
| `check` | Read-only: one file against its definition | Nothing. It returns issues | The index uses it, and so do the check scripts, whose `--fix` applies the operations above |

**What isn't an operation.**

- **Deleting.** Retiring an artefact is a transition. Deleting a file is a person's act, in git.
- **A separate body update.** Body fields are fields (D11), so `update` covers them. A kind with no declared body fields has one implicit body field holding the whole body except the top heading. Free text sitting between declared sections isn't editable by any operation.
- **Completing a request.** That stays as the requests page defines it.
- **`validate`,** in the proposal. It's replaced by the dry run on every operation, and by `check`.

**Writers that aren't the owner** (D3):

- **`_format.md` is generated from the definition alone** (D10). It records the definition's version, not a plugin's version, so every writer produces identical bytes, and any writer may refresh it.
- **The `plugins` entry in the project file** records what a plugin did. Only the owner writes it. A non-owner's write is recorded in the artefact's provenance (`writer`).
- **ID counters.** A non-owner allocates against the owner's counters, in the owner's config (D4). It's the one exception to the rule that a plugin reads only its own config.
- **A repository with no project file.** A writer that isn't a plugin (the Workbench) refuses to write, and points the person to `sullivan init`. The first-run rules, the drift case included, stay with the plugins.

**The change log is standardised.** This replaces D11's rule that it's for its owner only.

- **A definition opts in,** with `change-log: true`.
- **One table format,** under `## Change log`: `| Date | Change | By |`.
- **Every writer appends a row on every operation** that changes the file. The wording is defined by the spec, so fixtures can check it: for example "Created", "Status: draft → approved", "Updated: title, owner", "Linked: parents requirement/FR-0003", "Migrated: risk@2 → risk@3".
- **The table has no version column.** The owner field `version` (D11) stays the owner's, and other writers don't change it.

*Replaced from the Workbench proposal:* the commands `createArtefact`, `updateFields`, `transitionStatus`, `addLink`, `removeLink` and `updateBody` (now the operations above), and the `expectedMtime` guard (now a content hash).

**What the peers must change:**

- **Every writer:**
  - implement the seven operations with the shared contract;
  - accept a content hash as a guard;
  - support a dry run;
  - require `confirmed-by` for `manual-review` fields.
- **Needs Must, Chesterton, Whiskey Tango and Cerberus:**
  - move their change-log tables to the standard format, with the standard wording;
  - drop the version column (Chesterton bumps `version` in it today);
  - generate `_format.md` from the definition, without the plugin version.
- **The Workbench:**
  - change the commands in `@ratioworks/core/write` to these operations;
  - use a content hash, not the file's modification time;
  - refuse to write without a project file;
  - update §6.5 of the architecture document.

### D21. Assessment schemes (RAT-248)

An **assessment scheme** is pluggable, versioned data that says how an artefact is assessed: its scales, its factors, its stages, and how they combine into an output. Risk is the first use. Maturity, criticality, technical debt, vendor scoring, requirement priority and sizing can use the same model. This settles what D15 left open.

**An example scheme** (from the spec's library, `schemes/generic-5x5/1.yml`):

```yaml
scheme: generic-5x5
version: 1
label: Generic 5×5 risk matrix

scales:
  five:
    levels:
    - {value: 1, label: Rare,           measure: [0, 0.05]}
    - {value: 2, label: Unlikely,       measure: [0.05, 0.25]}
    - {value: 3, label: Possible,       measure: [0.25, 0.5]}
    - {value: 4, label: Likely,         measure: [0.5, 0.8]}
    - {value: 5, label: Almost certain, measure: [0.8, 1]}
  impact-5:
    levels: [...]
  rating:
    levels:
    - {value: low,     tier: 1, guidance: Accept and monitor}
    - {value: medium,  tier: 2, guidance: Manage within the project}
    - {value: high,    tier: 4, guidance: Escalate to the steering group}
    - {value: extreme, tier: 5, guidance: Stop and escalate now}
  effectiveness: {levels: [...]}
  confidence:    {levels: [...]}

factors:
  likelihood:            {scale: five, role: input}
  impact:                {scale: impact-5, role: input, label: Consequence}
  control-effectiveness: {scale: effectiveness, role: modifier}
  confidence:            {scale: confidence, role: annotation}

stages:
- {name: inherent, assess: [likelihood, impact, confidence]}
- {name: residual, assess: [likelihood, impact, control-effectiveness], optional: true}

output:
  field: rating
  scale: rating
  method:
    thresholds:
      of: {product: [likelihood, impact]}
      bands: {low: 1, medium: 5, high: 10, extreme: 17}

tables:
  review-interval: {low: P12M, medium: P6M, high: P3M, extreme: P1M}
```

**What it stores in an artefact.** The keys are flat and named by stage (D15), and outputs and tiers are stored:

```yaml
schemes: {risk: generic-5x5@1}
likelihood: 4
impact: 3
confidence: medium
rating: high
tier: 4
residual-likelihood: 2
residual-control-effectiveness: 3
residual-rating: medium
residual-tier: 2
```

**Scales.** A scale is an ordered list of levels. Each level has a `value` (what's stored), a `label`, and optionally a `measure` (a number, or a range). The order of the levels is the rank. A factor's scale becomes that field's enum, with its labels (D12, D15). **Scales are defined inside the scheme**, so a scheme stands on its own once it's copied into a project. Reuse happens when someone writes a scheme, by copying from a library, not by references between files.

**Factors.** Each factor has an ID (its field name), a scale, an optional `label`, and a role:

- `input`: rated by a person, and feeds the output;
- `modifier`: an input that only adjusts a later stage (control effectiveness, say);
- `annotation`: rated, but never used in a calculation. A method that uses one is invalid.

`label` lets a scheme use its domain's word ("Consequence") while the key stays stable (`impact`). A factor may be **assessed per category** (`per-category: [safety, financial, …]` with `aggregate: max`). Each category is stored as `impact-safety`, `impact-financial` and so on, and `impact` itself is stored as a derived value.

**Stages** are ordered. The first has no prefix, and later ones prefix their keys with their name. **Values carry over implicitly:** when a stage's method uses a factor the stage didn't assess, it reads the previous stage's value, so nothing is duplicated. An `optional` stage with no values gives no output and no error.

**The output** is one field, rated on its own scale and computed by a method from D15's catalogue. The method applies to every stage unless a stage gives its own. Each output level may carry a `tier` and `guidance` (appetite, escalation, the action required). Guidance is descriptive text for views and `_format.md`, and is never computed. Each stage's tier is stored beside its output (`tier`, `residual-tier`).

**The tier is a fixed scale, 1 to 5, defined by the spec,** where 1 is the lowest. A project may give the tiers labels. Each scheme maps its outputs onto it, so "tier 4 or above" means the same in every scheme and every project. This is how views across schemes compare risks honestly: the organisation declares the mapping, and nothing is invented (D14).

**What a kind requires.** A kind's definition declares its assessments, and what each one needs:

```yaml
# kinds/risk/2.yml
assessments:
  risk:
    requires:
      factors: [likelihood, impact]
      output: rating
      first-stage: inherent
```

- **Every scheme used for an assessment must provide the IDs it requires,** so they're stable keys across schemes. A scheme may add factors, stages and annotations.
- **The fields come from the scheme, not the kind.** An artefact is checked against its kind and its recorded scheme version together.
- **A kind may have several assessments** (a requirement's `priority` and `sizing`, say). Their keys must not clash with each other, with the kind's own fields, or with the envelope.
- **`schemes` joins the envelope (D11),** present only on kinds that have assessments.
- **For risk, the required IDs are `likelihood`, `impact` and `rating`.**

**Choosing a scheme, and where it lives.**

- **The spec's library** is `schemes/<name>/<n>.yml`. It holds neutral schemes only, and ships in `@ratioworks/spec`. An organisation keeps its own library wherever it likes.
- **The project file says which scheme each assessment uses:** `assessments: {risk/risk: generic-5x5}`.
- **The scheme's content lives in `.schemes.yml`** at the repository root, beside the plugin configs. `init` copies it in. The file keeps every version some artefact still records, and the check script reports versions nothing uses any more. It's separate from the project file so the project file stays small, and only the owners and the Workbench read it.

**Moving to a new scheme version, or to another scheme,** is a `migrate` (D19, D20).

- A new version may declare value mappings (from a 5-step scale to a 4-step one, say). They only suggest values.
- Every factor is `manual-review`, so a person confirms the ratings.
- Moving to a different scheme works the same way, with or without a mapping.
- Until it's migrated, an artefact stays valid under the scheme it recorded.

**Stored values.** Outputs and tiers are stored derived values, derived from the artefact's own fields (D15). Any write recomputes them when their inputs change. A mismatch is checked against the scheme the artefact records, never the newest one, so nothing is quietly re-rated.

**Settled while building the core library's schemes (RAT-299):**

- **Where an assessment's fields go in the file.** After the kind's own fields: stage by stage, the factors in the order the stage lists them, then the output, then the tier. A factor assessed per category has its categories first, then the factor itself, as inputs come before what's derived from them. The `valid-risk` fixture was already in this order.
- **An artefact that records no scheme for an assessment** is `unknown-scheme`, as one that records a version `.schemes.yml` doesn't hold. Its assessment's fields can't be checked either way.

**The operations.**

- `lookup` takes any number of keys, for ASIL and the AIAG Action Priority table. A lookup table is nested maps in the order of its keys, and must cover every combination.
- `product`, `sum`, `weighted`, `max` and `thresholds` cover the rest (D15).
- `quotient` waits until a scheme needs it (WSJF).

**Fixtures** (D18): a 3×3 lookup, a 5×5 with a residual stage, ASIL (three inputs, giving QM or A–D), FMEA (S×O×D with thresholds), and impact per category with `max`.

*Adapted from a reference design:* its nested assessment block becomes flat keys, `expression` is rejected, `external` becomes owner-only, semver becomes an integer version, camelCase keys become kebab-case, and shared libraries of scales are reused by copying rather than referenced.

**What the peers must change:**

- **Whiskey Tango:**
  - `consequence` becomes `impact`, labelled "Consequence" by its scheme;
  - `band` becomes `rating`, and `residual_band` becomes `residual-rating`;
  - record `schemes`, and add tiers;
  - the heat map leaves the writer and becomes a scheme. Aurecon's becomes an organisation scheme, not the default;
  - `review-date`'s default reads `review-interval` from the scheme.
- **Sullivan's `init`:** choose a scheme for each assessment, write `.schemes.yml`, and record the choice under `assessments` in the project file.
- **The Workbench:** build validation and forms from the kind and the scheme together, and offer tier as a facet across schemes.

### D22. Moving the spec here: first the move, then 2.0 (RAT-235)

D11–D21 changed the spec in ways that break it, so moving it here and redesigning it are separate steps. Doing both at once would leave a stretch when no version is clearly in force.

**Step 1: move version 1.1 here, unchanged in substance.**

- The principles, terms and change log; the repository, register, project file, identity, requests and formats pages; `register.yml`; the two schemas; and the examples all move here.
- **The one fix** is `identity.md`'s provenance example (D6).
- **The consistency checks move too** (`test_register.py`, `test_schemas.py`), and stay in Python. That's the shortest route, and implementations never import them.
- **From that commit, this repository is in force.** `sullivan/spec/` becomes a README pointing here, CLAUDE.md's "Where things are now" is updated, and the peers update their citations of `sullivan/spec/`.

**Step 2: version 2.0, from D11–D21.**

- It's written here as a draft, and **released when the reference implementation (Needs Must) passes its fixtures.** Its outputs become the expected outputs, after review (D18).
- The other peers then move to 2.0, each at its own pace.
- 2.0 is a major version because its keys change: the project file's `project_id` becomes `project-id`, among others (D11). The project file's `version` becomes `"2.0"`.

**The layout after both steps:**

```
README.md                  principles, terms, change log
spec/                      the pages: the moved ones, revised for 2.0, plus
                           serialisation (D5), provenance (D6), definitions (D11–D16),
                           assessment schemes (D21), graph (D17), versions (D19),
                           writer operations (D20), conformance (D18)
register.yml, register.md
relationships.yml, issues.yml
kinds/<kind>/<n>.yml       drafted from each owner's _format.md, confirmed by the owner
schemes/<name>/<n>.yml     neutral schemes only
schemas/                   project file, request header, definition meta-schema,
                           scheme meta-schema, case.yml, graph
fixtures/                  as D18
docs/decisions.md
```

`@ratioworks/spec`, the data-only package (D10), is set up in step 2, when there are definitions to ship.

**Moving a project file from 1.1 to 2.0 is Sullivan's job alone.** It renames `project_id`, sets `version`, and keeps the editing rules (targeted edits, under the project lock). A 2.0 plugin that finds a 1.1 project file reads it, doesn't write it, and points to Sullivan. This matches the project file's editing rules, where only Sullivan writes `version`.

**Sullivan after the move:**

- `spec/` and `examples/` are replaced by a pointer here, and its CLAUDE.md no longer claims the spec;
- `references/sullivan-spec-artefact-model.md`, its copy of the Workbench proposal, is removed;
- it keeps the arc42 view, `init` and coverage, and owns the intent kinds (`goal`, `quality-goal`, `stakeholder`), whose definitions live here.

**The Workbench:** its proposal (`docs/specs/sullivan-spec-artefact-model.md`) is marked retired, pointing to this log, and its architecture document cites this spec.

**Tracking.** The Specification project has a milestone for each step. Each peer's changes are raised as issues in that peer's own Linear project, collected from D5–D21, so none of the context is lost.

## 2026-12-04

### D23. Using version 1.1 from here: a tag, citations, and Sullivan's vendored copy (RAT-235)

D22 left out two things. Sullivan's scripts read `spec/register.yml` when they run, so replacing `spec/` with a pointer would break `init`. And a citation needs something stable to point at.

**This repository is tagged `v1.1`.** The tag marks version 1.1 as moved (RAT-249) and checked (RAT-250). From the tag, 1.1 is frozen: a correction goes into 2.0, not into a new 1.1. Each later release gets its own tag (`v2.0`).

**The peers cite the tag, not a path.** For example: `RatioWorks/specification@v1.1, spec/identity.md`. As a link: `https://github.com/RatioWorks/specification/blob/v1.1/spec/identity.md`. A path like `../specification/` works only on one machine, and a link to `main` changes under the citer. The repository is private, so the citations are for members of the RatioWorks organisation.

**Sullivan vendors a pinned copy of what it runs on.** This is D10's model for Python plugins, used early:

- **`register.yml`**, which `init` writes into project files and `Arc42ViewTest` checks the view against. It's kept outside any `spec/` directory, so it can't be mistaken for the spec.
- **`examples/intent/`**, which Sullivan's tests compare with what `write-intent.py` produces.
- **A pin file** records the tag, and a SHA-256 hash for each vendored file. A test fails if a vendored file doesn't match its recorded hash, which catches hand edits. A refresh copies the files from the tag and rewrites the pin.

How a peer holds its pins is the peer's own business, until step 2 brings in vendored definitions and fixtures (D10, D18).

**This replaces D22's first bullet under "Sullivan after the move".** Sullivan's `spec/` and `examples/` are replaced by a README pointing here, plus the vendored copy. The rest of D22 stands.

**What the peers change:**

- **Sullivan (RAT-257):**
  - vendor `register.yml` and `examples/intent/`, with the pin and its test;
  - point `REGISTER_PATH` at the vendored copy;
  - keep `Arc42ViewTest` and the intent check, reading the vendored copy;
  - delete the checks that moved here;
  - cite the tag in its scripts' comments and in `skills/init/SKILL.md`.
- **Needs Must, Chesterton, Cerberus and Whiskey Tango (RAT-258 to RAT-261):** cite `RatioWorks/specification@v1.1` wherever they now cite `sullivan/spec/` or `sullivan/examples/`. Their hand-copied fixtures, such as Needs Must's `tests/data/family/`, stay until step 2.
- **The Workbench (RAT-262):** its architecture document cites the tag.

### D24. Kebab-case keys in plugin configs too, and moving a project file to 2.0 (RAT-251)

**Every 2.0 plugin uses kebab-case keys in its own config as well.** This replaces D11's sentence "A plugin's own config (`.needs.yml` and so on) is the plugin's to name". One rule for every key is simpler to state, check and follow than one with an exception.

- **The counters are `id-counters`**, and it's the one key the spec fixes in a plugin's config. A writer that isn't the owner allocates against the owner's counters (D20), so it has to know the name.
- **Inside `overrides`**, each entry's keys are that plugin's config keys, so they're kebab-case too. `overrides` can't set `project-id`, `id-counters` or paths (`output-dir`, `acd-output-dir`).
- **Configs from before the project file** keep their older keys (`project_id`, `output_dir`), because they're older forms. A plugin checks its own for `project_id` when it creates the project file, and only Sullivan reads the others. A plugin renames the snake_case keys left in its own config, as it brings any older file up to date (D11).

**The 2.0 project file requires `version`.** A file without one is version 1.0, so a 2.0 file has to say so. The first plugin to run writes `version` and `project-id`, and the schema accepts only `2.x`.

**1.1 promised that every major version keeps `project_id`, and 2.0 breaks that promise** by renaming it. A 1.1 plugin can't find the project ID in a 2.0 file. So before Sullivan moves a project file to 2.0 (D22), it lists the plugins recorded under `plugins`, warns that any still on 1.1 will no longer find the project ID, and moves the file only when the architect confirms. A 2.0 plugin reads a 1.x file under the 1.1 rules, may write artefacts stamped with its ID, and doesn't write the project file, its own `plugins` entry included.

**What the peers must change:**

- **Every 2.0 plugin:** rename its config keys to kebab-case, `id_counters` to `id-counters` included. When it creates a project file, write `version` as well as `project-id`.
- **Sullivan:** when moving a project file to 2.0, rename `project_name` and `data_files` as well as `project_id`, and ask the architect to confirm first.

### D25. Details settled while writing the 2.0 pages: identity, serialisation and provenance (RAT-251)

Writing slice 2 of the 2.0 pages turned up gaps that D5, D6, D11, D13 and D18 didn't settle.

- **New issue codes**, beside D18's: `missing-uid` (error), `kind-mismatch` (error: `kind` disagrees with the ID's code), `duplicate-id` (error), `disallowed-target` (error: a reference to a kind the link field doesn't allow) and `malformed-reference` (error). They go into `issues.yml`.
- **Issues have three levels: `error`, `warning` and `info`.** This refines D18, which named two. D19 reports `older-definition` as information.
- **The canonical key order** (D5 level 3) is `provenance`; `id`, `uid`, `project-id`, `derived-from`; `kind`; `created`, `updated`, `updated-by`, `schemes`; then the kind's own fields in the order its definition declares them.
- **On update** (D5 level 2), a new key goes where the canonical order would put it among the keys already there. A key set to `null` is removed, with its line (D20).
- **Body fields on create** are written in the order the definition declares them, each as `## <heading>`, a blank line, the value and a blank line.
- **Provenance keys:** `plugin` and `definition` are required. `architect`, `session` and `source` are *should*, and `agent` is *may* (D6).

**What the peers must change:** nothing beyond D5, D6 and D11. Writers follow the key order and the body layout when they create a file.

### D26. Details settled while writing the 2.0 pages: definitions and formats (RAT-251)

Writing slice 3 of the 2.0 pages (`definitions.md`, `formats.md`) settled these.

- **A definition carries its kind's codes and folders:** `types` (or `codes`, for a kind with no types), `type-field` and `folders`, so the path rule works from the definition alone. The register still lists them. Where they differ, the newest definition wins, and CI checks that they agree.
- **Key names.** Per field: `reset-on-copy`, `empty-text` (D11's placeholder that reads as empty, renamed so it isn't confused with D13's placeholders), `owner-only` and `stored`. At the top level: `required` (a list, as in JSON Schema) and `codes`. `label`, `label-plural` and `description` are required.
- **The schema subset** (D9): `type`, `title`, `description`, `enum`, `format: date`, `pattern`, `minLength`, `maxLength`, `minimum`, `maximum`, `items`, `minItems`, `maxItems`, `uniqueItems`, `properties`, `required` and `additionalProperties`. There's no `$ref`, `oneOf`, `anyOf`, `allOf`, `not` or `if`. A map's values and a list's items may nest one level deep. This settles the depth D11 left to the meta-schema.
- **More issue codes:** `undeclared-field` (warning), `placeholder-not-allowed` (error) and `resolvable-placeholder` (info).
- **A link field is declared in `fields`**, as a string or a list of strings, **and in `links`**, with its relationship and targets.
- **A required body field must have its section,** which may be empty.
- **A released definition never changes.** This replaces D19's rule that labels, descriptions, `summary-fields` and field titles may change without a new version. Every change makes a new version, so a version always names the same bytes: `_format.md` stays identical across writers, and a vendored copy's pin holds. A version that changes only those things needs no migration steps.
- **`_format.md`** (D10, D20) holds three parts and nothing else: front matter (`derived: true`, `kind`, `owner`, `definition`), then `# Format: <label>` and the definition's `description`, then the definition file's bytes in a `yaml` block. It records no plugin version. Guidance that owners keep in their `_format.md` today moves into `description`.
- **`_format.md` never goes backwards.** A writer refreshes it only when its definition version is the same as or newer than the one the file records.

**What the peers must change:**

- **Every owner:** move the guidance in its `_format.md` into its kinds' `description` when they're drafted (RAT-253).
- **Every writer:** generate `_format.md` in the form above, and never replace a newer one.

### D27. Details settled while writing the 2.0 pages: assessment schemes (RAT-251)

Writing slice 4 of the 2.0 pages (`assessment-schemes.md`) settled these, beside D21.

- **A scheme's keys:** `scheme`, `version`, `label`, `description`, `scales`, `factors`, `stages` and `output` are required. `tables` holds tables that a kind's defaults may read. `migration` holds value mappings from the version before, which only suggest values.
- **Every output level carries a tier.** D21 said a level *may* carry one. Tiers are stored, and views compare artefacts across schemes by tier, so every level needs one.
- **A level's `value`** is a number or a kebab-case string.
- **Tier labels** go in `.schemes.yml`, under `tier-labels`.
- **`.schemes.yml`** holds an optional `tier-labels`, and `schemes`: a list of whole scheme documents.
- **A new issue code:** `unknown-scheme` (error). An artefact records a scheme version that `.schemes.yml` doesn't hold.
- **A kind's default reads a scheme's table** with a `lookup` that names `scheme-table` (Whiskey Tango's `review-date` reads `review-interval`). Its exact form comes with the operations' fixtures (RAT-252).
- **Sullivan adds a new scheme version to `.schemes.yml`**, at the architect's request, after `init` as well as during it. The owner's `migrate` then moves artefacts to it.

**What the peers must change:**

- **Sullivan:** write `.schemes.yml` in this shape, and add scheme versions to it on request.
- **Whiskey Tango:** read `review-interval` through `scheme-table` (RAT-253).

### D28. Details settled while writing the 2.0 pages: versions, writer operations, the graph and conformance (RAT-251)

Writing slice 5 of the 2.0 pages settled these, beside D17–D20.

**Versions (D19).**

- **Migration steps run in the order** `rename`, `remove`, `map`, `set`. `set` fills a field only if the artefact doesn't have it.
- **A change that can't be declared** is marked `owner-only: true` in `migration`.
- **Every operation but `migrate` and `check` refuses an older artefact.** This extends D19, which named `update`. Every operation but `check` refuses a newer artefact, or one of a kind the writer has no definition for.

**Writer operations (D20).**

- **The guard** is the SHA-256 of the file's bytes, in lower-case hex.
- **New issue codes,** all errors: `unconfirmed-field`, `cycle` and `no-project-file`.
- **The change log's wording** is the table in `spec/writer-operations.md`. **By** is `confirmed-by`, otherwise the provenance's `architect`, otherwise the writer's name. A missing `## Change log` section is added at the end of the body. A copy starts a fresh log.

**The graph (D17, D18).**

- **The document** has `spec-version`, `project-id`, `nodes`, `edges`, and `issues` for the repository as a whole.
- **Every node has a `key` and a `node` type.** An artefact's key is its `uid`, and its node holds `front-matter`, `body`, `derived`, `category` and `issues`.
- **Nodes that aren't artefacts** have prefixed keys: `pending:<holder uid>/<field>/<text>`, `external:<project-id>/<kind>/<id>` or `external:<uid>`, `missing:<kind>/<id>` and `request:<path>`. Edges join keys. This refines D17, where `from` and `to` were `uid`s. `missing` is new: the target of a broken reference.
- **Edges carry `origin`** (`declared` or `derived`) **and `layer`**.
- **A tool's extras go under one key,** `x-<tool>`.

**Conformance (D18).**

- **An implementation conforms for what it implements.** A runner skips the operations it doesn't have, and says so.
- **Issues are compared by code and level.**
- **CI here also checks** that the register matches each kind's newest definition (D26), and every scheme against its meta-schema.

**What the peers must change:** nothing beyond D17–D20. The Workbench's index follows the graph shape above, with its extras under `x-workbench`.

### D29. Who writes a kind, and no back-links (RAT-251)

Revising the principles for 2.0 settled two points that D3 and D13 implied but didn't state.

- **Writes follow the owner's definition.** The owner writes its kinds, and so may any writer that conforms to the definition, such as the Workbench (D3). **A plugin never writes another plugin's kinds**: it raises a request. This replaces 1.1's principle that writes go through the owner.
- **No back-links.** 1.1 let a plugin that needs an audit trail write back-links in its own artefacts, including a requester when it closes a request. D13 writes each relationship in one direction only, and always derives the inverse, so that allowance is dropped. A requester may still record, in its own artefact, that a request was declined.

**What the peers must change:** stop writing back-links when closing a request, where a plugin does. Each owner's check script reports a link field that only holds an inverse.

### D30. Issue codes and the relationship vocabulary, as data (RAT-252)

Writing `issues.yml` and `relationships.yml` settled these, beside D13, D18 and D25–D28.

**`issues.yml`.**

- **Each code has exactly one level**, so comparing by code and level (D28) is well defined. A refusal is an error, so a write refused for an older or newer artefact has its own code, apart from the reading levels of `older-definition` (info) and `newer-definition` (warning).
- **Each entry has `level`, `page` and `summary`.** `page` names the page that defines the code, and CI checks that the page names it. Wherever a page gives a code's level, CI checks that it agrees. `summary` is for people reading the file, not the message an implementation shows.
- **The levels:** `error`, the file is invalid or the operation refused; `warning`, reported, but nothing is refused for it; `info`, nothing is wrong. They're defined in `spec/conformance.md`.
- **New codes for what the pages already report or refuse:**
  - identity: `missing-id`, `missing-project-id`, `malformed-identity`, `duplicate-uid` (errors), and `foreign-project-id` (warning);
  - allocating and creating: `counter-behind` (info), and `not-a-folder`, `path-in-plugin-tree` and `file-exists` (errors);
  - an artefact against its definition: `invalid-field` and `missing-field` (errors). `missing-field` covers a required body field with no section;
  - refusals: `requires-migration` (older), `unsupported-definition` (newer, or no definition), `immutable-field`, `disallowed-transition`, `missing-transition-field` and `owner-only`, all errors; `link-dropped` (info) on a copy;
  - the project file: `invalid-project-file`, `project-id-in-config` and `project-id-mismatch` (errors), `older-project-file` and `newer-project-file` (warnings), and `stale-config-key` (info);
  - requests and schemes: `invalid-request` (error) and `unused-scheme-version` (info).
- **Levels D18 and D25 left open:** `bare-reference` and `stored-value-mismatch` are warnings. Each is an older or hand-edited form that the owner's check script fixes, and the index already reads past it.
- **A field that holds only an inverse** (`children`, `superseded-by`) is reported as `undeclared-field`, so D29 needs no code of its own.
- **A duplicate `uid`** comes only from a file copied by hand with its `uid` left as it was. It's still reported (`duplicate-uid`), because the graph has to handle it.

**`relationships.yml`.**

- **Each entry has `inverse` or `symmetric`, never both,** with an optional `acyclic` and `owner`, and a required `description`. A symmetric relationship can't be acyclic.
- **Names and inverses are kebab-case and unique across the file,** so a graph's edge names never clash. None ends in `-pending`, or takes an envelope key's name.
- **It starts with the four core entries.** An entry that only one plugin uses is added with that plugin's definition (RAT-253), because its name is the owner's to choose (`addressed-by` is still only a working name for Cerberus) and no definition uses one yet.

**What the peers must change:** report issues by these codes, at these levels. Nothing else: the codes name what the pages already required.

### D31. The definition meta-schema, the operations' forms, and invalid definitions (RAT-252)

Writing `schemas/definition.schema.json` settled these, beside D9, D11–D16, D19 and D26.

**The meta-schema checks a definition's shape:**

- every key and its form, closed to keys the specification doesn't define. Definitions take no `x-` keys, because display hints go in views (D16);
- the schema subset (D26), with `type` required on every field. A field may be a map or a list, and the maps or lists inside it may hold only scalars;
- a field's name isn't an envelope key, and doesn't end in `-pending`;
- `types` or `codes`, never both. `types` and `type-field` come together, and `folders` needs `types`;
- placeholders only on a link field with one target kind;
- a body field is a string, not an enum and not derived. `empty-text` needs `body`, `stored` needs `derived`, and a field is never both `derived` and defaulted;
- each operation's form.

**The operations' forms.** Each operation is a map with one key, its name. An operand is a field name, a number or another operation.
- `lookup` takes `keys` and either `table` or `scheme-table: {assessment, table}`. This settles the form D27 left open.
- `count` takes `relationship`, which may be an inverse, and an optional `category`.
- `date-offset` takes `from` (a date field or `today`) and `interval`, an ISO 8601 interval of whole days, weeks, months or years, or an operation.
- `via` takes `link` and `field`, and follows a single-reference link field.
- `product`, `sum` and `max` take a list of two or more operands. `weighted` maps each field to its weight.
- `thresholds` takes `of` and `bands`, each band's lower bound in ascending order. A value takes the highest band it reaches, and below every bound it gets none.

**A default is an operation** when it's a map with exactly one key, and that key is an operation's name. Anything else is a constant.

**Rules that compare one part of a definition with another,** each with a code (all errors): `undeclared-field-reference`, `undeclared-value`, `invalid-lifecycle`, `invalid-link-field`, `unknown-relationship`, `invalid-operation`, `derived-loop`, `incomplete-table` and `key-clash`. A definition that fails the meta-schema reports `definition-schema`, and is checked no further. Each code names the rule broken, so a fixture fails an implementation that rejects a definition for the wrong reason.

- **The fields an assessment requires count as declared,** so `summary-fields` and operations may name `rating` though the scheme, not the kind, adds it.
- **The fixtures start here.** `fixtures/definitions/` holds three valid definitions, and an invalid one for each rule and for each part of the meta-schema. CI checks that each gives exactly its expected codes, so the meta-schema and the rules agree with the fixtures.
- **CI checks every definition in `kinds/`** against the meta-schema and the rules, its file name against its kind and version, versions running from 1 without gaps, and the newest against the register (D26).

**What the peers must change:** nothing beyond D9–D16 and D26. An implementation that checks definitions reports these codes.

### D32. The scheme meta-schema, `.schemes.yml`, and invalid schemes (RAT-252)

Writing `schemas/scheme.schema.json` and `schemas/schemes-file.schema.json` settled these, beside D21 and D27.

**The meta-schema checks a scheme's shape:**
- the keys D27 lists, closed to others;
- every level has a `value` and a `label`. A scale has at least two levels, and the order of the levels is their rank. The page's example now gives the output levels labels too;
- a `tier` is an integer from 1 to 5;
- a factor's role is `input`, `modifier` or `annotation`, and `per-category` comes with `aggregate: max`;
- the operations take the definition meta-schema's forms (D31).

**Smaller points:**
- **A scheme's methods use only `lookup`, `product`, `sum`, `weighted`, `max` and `thresholds`.** `count`, `via` and `date-offset` read other artefacts or dates, and a scheme rates one artefact. A scheme's `lookup` takes a `table`, never a `scheme-table`. Operands are factor keys, without a stage's prefix.
- **A table in `tables` is keyed by the output's levels,** with an entry for every one, so a kind's `scheme-table` lookup (D27, D31) always finds a value.
- **`migration`** holds `map`: for a factor or the output, each old value and the value it suggests in this version.
- **`.schemes.yml`** is validated in its JSON form, where `tier-labels`' keys are the strings `"1"` to `"5"`. Each scheme in it matches the meta-schema, and each scheme and version appears once.

**Rules that compare one part of a scheme with another,** each with a code (all errors): `undeclared-scheme-reference`, `invalid-scale`, `invalid-stage` and `annotation-in-method`, which are new, and `invalid-operation`, `incomplete-table` and `undeclared-value`, which D31 defined and which now apply to schemes as well. A scheme that fails the meta-schema reports `scheme-schema`. A `.schemes.yml` that fails its schema, or holds a scheme version twice, reports `invalid-schemes-file`.

- **`invalid-scale`:** a scale's values don't repeat. Every output level has a tier, and only output levels carry a tier or `guidance`.
- **`invalid-stage`:** stage names don't repeat. The first stage isn't optional, and assesses no modifier, since a modifier only adjusts a later stage. Every factor is assessed in some stage. A method reads only factors assessed by its stage or an earlier one, since values carry over and nothing comes before the first stage.
- **The fixtures:** `fixtures/schemes/` holds three valid schemes, including the page's `generic-5x5` in full, and an invalid one for each rule. CI checks that each gives exactly its expected codes. It also checks every scheme in `schemes/` against the meta-schema and the rules, and that versions run from 1 without gaps.

**What the peers must change:** nothing beyond D21 and D27. Sullivan writes `.schemes.yml` in this shape, and an implementation that checks schemes reports these codes.

### D33. The graph schema, gaps in the graph, and `case.yml` (RAT-252)

Writing `schemas/graph.schema.json` and `schemas/case.schema.json` settled these, beside D17, D18 and D28.

**An artefact without a usable `uid` is keyed `path:<path>`.** D28 keyed every artefact by its `uid`, but some have none that can serve.
- **Why it's needed:** every 1.1 artefact written before `uid` was required lacks one. A graph must still give such a file a node and a deterministic key.
- **The cases:** a missing `uid` (`missing-uid`), a malformed one (`malformed-identity`), or one shared with another file (`duplicate-uid`).
- **A shared `uid`** happens only when someone copies a file by hand and leaves its `uid` as it was. Every file that shares it is keyed by its path, so no file wins by accident, and the repository's `duplicate-uid` issue lists them.
- **This refines D28.** Everything that points at such an artefact uses its path key, a placeholder's `pending:<holder key>/…` included.

**Smaller points:**
- **An ambiguous reference has no edge,** only the issue on the artefact that holds it. The graph doesn't guess which of two artefacts with one ID is meant.
- **A repository's issue carries `paths`,** the files it concerns, sorted, so an issue like `duplicate-uid` says where to look.
- **`derived-from`** goes to the node keyed by the source's `uid` if there is one, and otherwise to `external:<uid>`. A source whose `uid` is shared is in that second case, and the `duplicate-uid` issue already flags it.
- **What the graph schema checks:** each kind of node's keys, closed to others except `x-` keys, at the top and on a node only. A lineage edge is always `derived-from`, and a request edge `raised-for` or `completed-artefact`. Order can't be checked by a schema: the `graph/` fixtures check it.

**`case.yml`.**
- **Its keys:** `operation`, `description`, `definitions`, `schemes`, `fixed`, `input` and `expect`.
- **Operations:** the seven writer operations, plus `allocate-id`, `resolve`, `derive`, `graph`, `check-definition`, `check-scheme`, `check-project-file` and `check-request`. Each operation requires its own inputs.
- **`fixed`** holds `today`, the `uids` to take in order, the `provenance` values and `confirmed-by`. A `writer` in the provenance means the writer isn't the owning plugin, so owner-only cases need no key of their own.
- **`input`:**
  - the repository is `repo/` by default, and every path is relative to the case's directory;
  - `guard` defaults to the input file's own hash, so only a `conflict` case gives one;
  - `derive` takes a `method` in the catalogue's form and the `values` it reads.
- **`expect`:**
  - `result` is `ok` or `refused`, and is required for the writer operations;
  - `files` is a directory of every file written, and nothing else in the repository may change;
  - `value` is for `allocate-id`, `resolve` and `derive`, and `graph` names a JSON file;
  - `issues` is always given, compared in any order by code, level and, where a case gives one, `path`.
- **A graph fixture's expected graph** comes from the reference implementation and is reviewed (D18), so none is written by hand here. The schema is checked against a sample in the checks instead.

**What the peers must change:**
- **The Workbench:** key an artefact without a usable `uid` by its path, and draw no edge for an ambiguous reference.
- **Every implementation's runner:** read `case.yml` in this shape.

### D34. Each kind's first definition (RAT-253)

Writing `kinds/<kind>/1.yml` for the eight agreed kinds settled these, beside D9–D16, D21 and D29.

**Each definition records what its owner writes today, translated to 2.0. It isn't a redesign.** Each owner can change its kind in version 2.
- **Envelope keys aren't declared.** Every other key is kebab-case: `review_date` becomes `review-date`, and `open_questions` becomes `open-questions`.
- **Body sections become body fields**, each with `body: <heading>`. A section the owner shows as `_None._` when empty gets `empty-text: _None._`.
- **A kind that keeps a change log** has `change-log: true`, with the Date, Change and By columns (D28).
- **A field the owner marks as a person's decision** (`person: true`) is `manual-review`. Required fields are those the owner's writer requires.
- **A field lives in one place.** Where the front matter held a brief copy of a body section (the requirement's `rationale`, and the ACD's `rationale` and `impact`), only the body field is kept.
- **The `version` field is dropped** from requirement, ACD, ADR and risk. The change log and git record that history, and the name is easily confused with the definition's version.
- **A field that holds only an inverse is dropped** (D29): `children` (Needs Must) and `superseded-by` (Chesterton).
- **Free text stays an ordinary field** (D13): `satisfies` and `verified-by` (Needs Must), and Cerberus's `met-by`, which mixes text with references. `stakeholders` is a link field to `stakeholder` that allows placeholders.
- **Each `description`** comes from the owner's guidance: what the kind is, what makes a good one, and what a request should give.
- **Turning existing 1.x files into 2.0 artefacts** is each owner's own script. It isn't a `migration` in these definitions, since each starts at version 1. A 1.x file, with no `provenance.definition`, is read at version 1. Every operation but `check` refuses it (`requires-migration`) until the owner's check script brings it up to date with `--fix` (RAT-279).

**Status, confirmation and transitions.**
- **A status that's a person's decision** is `manual-review` on the lifecycle field, so every change to it carries `confirmed-by`. That holds for every kind except the ACD, whose status isn't a person's decision today. A risk's is, because only a person accepts a risk.
- **`create-statuses`:** a requirement, goal, quality goal or stakeholder can be created in any status, with a confirmation, and an ADR as `accepted` or `rejected`.
- **Transitions are declared only where the owner enforces them today,** which is only the ADR (Chesterton's `adr-status.py`). A superseded ADR can be reinstated as accepted, `owner-only`, because the condition (its successor was rejected) can't be declared.
- **Lifecycle categories:**

  | Kind | proposed | active | done | retired |
  | -- | -- | -- | -- | -- |
  | requirement | draft, proposed, deferred | approved, implemented | verified | rejected, obsolete |
  | acd | draft | confirmed, validated | resolved | superseded |
  | adr | proposed | accepted | — | rejected, deprecated, superseded |
  | risk | — | open, mitigated, accepted | closed | retired |
  | control | draft | confirmed | — | — |
  | goal | draft | agreed | achieved | dropped |
  | quality-goal | draft | agreed | — | dropped |
  | stakeholder | — | active | — | inactive |

  This settles RAT-226's open points: `deferred` is postponed, not dead, so proposed; a mitigated or accepted risk is still monitored, so active; and a resolved ACD's question was answered, so done.

**Each kind.**
- **requirement:** `parents` targets requirements and goals. `acceptance-criteria-ref` stays, because Needs Must writes it.
- **acd:** the Validation section is the body field `validation-notes`, without the **Status:** and **Owner:** lines that repeat `validation-status` and `validation-owner`.
- **adr:** one body field for each MADR section. "Decision Outcome", with its Consequences and Confirmation subsections, is the single field `outcome`. `decision-makers`, `consulted` and `informed` are free text.
- **risk:** `likelihood`, `impact` and `rating` come from the project's scheme through `assessments.risk`, whose first stage is `inherent` (D21). `consequence`, `band` and the `*_label` fields are gone. `review-date` defaults through the scheme's `review-interval` table. `treatment` is a person's decision. An organisation's own heat map is a scheme of its own, and stays out of the neutral library.
- **control:** what comes from the catalogue (`title`, `domain`, `catalogue`, `applicability` and `applies-because`) is `owner-only`. The catalogue control ID moves from `derived-from` to `catalogue.control` (D13). `catalogue.parameters` is an open map, because it's nested deeper than the schema subset allows. Cerberus doesn't write `_None._`, so its body fields have no `empty-text`.
- **goal, quality-goal and stakeholder:** a stakeholder's title is its `role`. `open-questions` stays in the front matter, as a list, as Sullivan writes it.

**Two relationships join the vocabulary:**
- **`threatens`** (inverse `threatened-by`, owner `whiskey-tango`): a risk's `requirements` field, the requirements it threatens. It says more than `related`.
- **`addressed-by`** (inverse `addresses`, owner `cerberus`): Cerberus's `links`, the ADRs, risks, requirements and ACDs raised to address a control. `technical-debt` becomes a target once RAT-192 names it.

**Two kinds wait.** `threat` waits until Cerberus writes threats: its skill is a placeholder, so there are no fields to draft from. `technical-debt` waits on RAT-192. The checks require a definition for every kind the register marks agreed with codes, so each must arrive with its codes.

**CODEOWNERS** (`.github/CODEOWNERS`) has a line for each `kinds/<kind>/` folder, naming who approves a change to it and, in a comment, the owning plugin. The checks require a line for every kind that has a definition.

**What the peers must change:**
- **Needs Must:** drop `version`, `children` and the front-matter copies of `rationale` and `impact`; drop the repeated lines in the ACD's Validation section; keep only references in `stakeholders`, with other names in `stakeholders-pending`; move to the Date, Change and By change log.
- **Chesterton:** stop writing `version` and `superseded-by`; move to the new change log.
- **Whiskey Tango:** rename `consequence` to `impact` and `band` to `rating`; drop the label fields and `version`; make the other keys kebab-case; read `review-interval` from the scheme; move to the new change log.
- **Cerberus:** rename `links` to `addressed-by`; move `derived-from` into `catalogue.control`; write `kind` and drop `type`.
- **Sullivan:** write the top heading as `# <id> — <title>`, with an em dash; rename `open_questions` to `open-questions`.

### D35. The library of neutral schemes (RAT-254)

Writing `schemes/<name>/1.yml` for the five schemes D21 lists settled these, beside D21, D27 and D32.

**The five schemes:**

| Scheme | What it is | Output (tiers) |
| -- | -- | -- |
| `generic-3x3` | Likelihood and impact on three levels, with the rating read from a lookup table | low, medium, high (1, 3, 5) |
| `generic-5x5` | D21's example, unchanged except its description: the product banded by thresholds, an optional residual stage, a modifier and an annotation | low, medium, high, extreme (1, 2, 4, 5) |
| `generic-5x5-by-category` | Impact rated for safety, financial, operational, reputational and compliance consequences, with `max`. No residual stage | as `generic-5x5` |
| `asil` | ISO 26262: severity S0–S3, exposure E0–E4 and controllability C0–C3, read from a three-key lookup table | QM, ASIL A–D (1–5) |
| `fmea-rpn` | Severity, occurrence and detection, each from 1 to 10, with their product banded | low, medium, high, very-high (1, 2, 4, 5) |

**Every library scheme can be chosen for a risk.** Risk is the only kind with an assessment, and a scheme that no kind can use is only a fixture. So ASIL and FMEA use the keys a risk requires (`likelihood`, `impact`, `rating` and the first stage `inherent`), and keep their domains' words in labels (D21):
- **FMEA:** `impact` is labelled Severity, `likelihood` Occurrence, and `detection` is a factor of its own. These are FMEA's usual equivalences.
- **ASIL:** `impact` is labelled Severity, `likelihood` Exposure, and `controllability` is a factor of its own. The output levels are `qm` and `a` to `d`, labelled QM and ASIL A to D.

The alternative was the standards' own names, with ASIL waiting for a hazard kind.

**ASIL includes the class 0s.** Any of S0, E0 or C0 gives QM. Otherwise the table follows the standard, which matches the sum S+E+C: 10 gives D, 9 gives C, 8 gives B, 7 gives A, and less gives QM. The table has 4×5×4 = 80 entries. Leaving out the zeros would halve it, but then a person couldn't record that there's no hazard.

**FMEA uses the RPN, with illustrative bands:** low from 1, medium from 50, high from 100 and very-high from 200. No standard sets RPN bands. The AIAG-VDA handbook's Action Priority table replaced the RPN there, and it isn't reproduced. The scales' labels are short and generic.

**Review intervals only where they're generic.** The three generic matrices have `tables.review-interval`. ASIL and FMEA don't, because their standards say nothing about review timing.
- **A `scheme-table` the chosen scheme doesn't have gives no value, never an error,** just as a missing key doesn't (D27, D31). A `date-offset` whose interval gives no value gives none, so a risk under ASIL or FMEA has no default `review-date`, and a person sets it.
- **The alternative** was for a kind to list the tables it requires, in `requires`. It wasn't chosen: that's a meta-schema change for a value that's only a default.

**Each scheme says it's no organisation's policy.** Every library scheme's `description` ends: "A neutral example, not any organisation's policy: set its bands and intervals to your own appetite before you use it." Labels paraphrase the standards and copy no table.

**The checks:**
- every library scheme's description carries that sentence;
- every library scheme provides what some kind's assessment requires;
- the `valid-generic-5x5` fixture is byte-for-byte the library's `generic-5x5/1.yml`.

The `derive/` fixtures, which compute outputs under these schemes, come with RAT-255.

**What the peers must change:**
- **Sullivan's `init`:** offer these five schemes for a risk, `generic-5x5` by default, and copy the chosen one into `.schemes.yml`.
- **Whiskey Tango and the Workbench:** a risk whose scheme has no `review-interval` gets no default `review-date`. Ask for one instead.
- **Whiskey Tango:** Aurecon's heat map becomes an organisation scheme, outside the specification (D21).

### D36. The fixtures and the sample repository (RAT-255)

Writing `fixtures/` settled these, beside D10, D28 and D33.

**What's there:**

| Category | Cases | What they fix |
| -- | -- | -- |
| `project-files/`, `requests/`, `drift/` | 15, 9, 5 | Sullivan's 1.x examples, brought to 2.0 |
| `ids/`, `resolve/`, `derive/` | 10, 11, 24 | Allocating, resolving, and every operation in the catalogue, 11 of them under the library's schemes |
| `artefacts/` | 30 | `check`: one case for each code it reports, and the 1.x intent goals read as `goal@1` |
| `migrate/` | 7 | Every step, one version at a time, owner-only, and a new scheme version |
| `writer/` | 39 | Each operation's refusals, and what each writes |
| `serialise/`, `update/` | 4, 4 | The canonical form, and targeted edits |
| `graph/` | 5 | The repository's own issues, and computed values |
| `sample-repo/` | 1 | A project of every agreed kind, with requests and a reference to another project |

**Pending outputs.** A case whose expected bytes or graph only an implementation can produce says `pending: true`, and still gives `result` and `issues`, which the spec already fixes. A runner reports it as pending, never as a pass. Needs Must, the reference implementation, writes those outputs (RAT-263), a person reviews them, and the release check fails while any case is pending (RAT-256). Refusals change nothing, so none of them is pending.

**A case may bring its own definitions and schemes,** in `kinds/<kind>/<n>.yml` and `schemes/<scheme>/<n>.yml`, for a version the spec doesn't have, such as one to migrate to. They're for that case only, and CI checks them as it checks the spec's.

**`expect.value`:** the ID for `allocate-id`, the path relative to the repository's root for `resolve`, the value for `derive` (compared as a number where it's one), and for `migrate`, the fields the result lists for a person to confirm. For a scheme migration that's every factor the artefact holds, at every stage.

**Rules settled while writing them:**
- **`date-offset`** adds months and years, then weeks and days. A month too short for the day gives its last day. It may start from `created` or `updated` as well as `today` and a declared date field. They're the values before the write, and today on a create. versions.md's example already used `updated`.
- **A reference qualified with another project's ID** isn't resolved: no file, and no issue. One qualified with this project's ID resolves as if it weren't.
- **`kind` names the definition**, even when it disagrees with the code in `id` (`kind-mismatch`).
- **An unknown scheme version** leaves the fields that assessment adds unchecked.
- **`link` may resolve a placeholder** when it's given a reference and the placeholder's text together. `unlink` takes one or the other.
- **A copy reports each link field it drops,** one `link-dropped` per field.

**`examples/` is removed.** The `v1.1` tag keeps it, which is the copy Sullivan vendors (D23).

**A create at a status it can't start at is refused as a move from nothing** (`disallowed-transition`). The alternative was a code of its own.

**Every issue code is expected by some fixture**, and CI fails otherwise, with two exceptions:
- **`file-exists` is a guard, with no fixture.** Allocation counts every filename that starts with the ID, under the lock, so only a write made outside the lock reaches it.
- **`path-in-plugin-tree` is deferred** to RAT-282. No page says what a plugin's own tree is, so no case can reach it yet.

**What the peers must change:**
- **Needs Must:** write the pending outputs, as the reference implementation (RAT-263).
- **Every writer:** refuse a create at a status outside `starting-status` and `create-statuses` with `disallowed-transition`. Keep a `date-offset` to the month's last day, and accept `created` and `updated` as its start. Resolve another project's reference to nothing, without an issue. Accept a reference and a placeholder together on `link`. Report each dropped link field on `copy`.
- **Every implementation:** vendor `fixtures/` at its pin, with a runner that reports pending cases (D10).

## 2026-12-05

### D37. The core library, kind owners, and testing the spec in parts (RAT-296)

**This replaces "the reference implementation"** in D18, D22 and D36. Those decisions gave one plugin three jobs: Needs Must showed how to build a plugin, it produced the expected outputs, and 2.0 was released when it passed its fixtures. That stopped working once the spec defined every kind. The implementations are spread across the plugins, and Needs Must implements only requirements and ACDs. So it couldn't produce the 10 outputs for ADRs, risks and the sample repo (RAT-283), and it skipped `check-scheme` because it has no assessments. No one plugin can produce every output.

**Three roles, held separately:**

- **The specification defines what's correct.** An expected output is part of the specification once a person has reviewed it, whichever implementation produced it first. That's already true after review (D18). This makes it the only source of correctness: no implementation's behaviour is correct just because it's the reference.
- **Sullivan owns the core library.** This is the code the Python plugins share: the writer operations, reading definitions and schemes, serialisation and targeted edits, resolving references, the graph, the project file, and checking request files. It names no plugin and no kind. It reads each kind from its definition, as data. Each peer vendors it, pinned, with a test that fails if the copy doesn't match its pin, as it does the specification (D10). Changes to it are made in Sullivan, never in a peer's copy.
- **Each owner implements its kinds, and tests them.** An owner's writer is a thin layer over the library. It runs the fixtures for its own kinds through that writer. In its own tests, it covers what it does beyond its definition: its older forms (D11), how it handles the requests it receives, and anything it derives that no definition describes.

**Why Sullivan.** The spec holds no code (D9), so the library needs a home in some plugin. Sullivan owns no domain of its own beyond the statement of intent, and it already owns the shared things: the project file, `init`, the move to 2.0 (D22, D24) and `.schemes.yml` (D21, D27). The library starts as a copy of Needs Must's, made neutral, and Needs Must then vendors it back.

**The spec is tested in parts, and that's accepted.** Under the multi-plugin architecture, no single run proves the whole specification:

- **The core library runs every fixture,** for every kind, with the kinds' definitions as data. A case about requirements tests `create`, with `kinds/requirement/1.yml` as its input, and needs no plugin's code. That covers almost every case.
- **Each owner runs the cases about its own kinds** through its own writer. This shows that its layer over the library doesn't change what the library does.
- **Behaviour across plugins is tested as rules,** in the library: owner-only fields, another writer allocating against the owner's counter, link targets. Whether the plugins fit together in practice is checked by the sample repository: every owner's check script must pass over it.

To make this work, **each case names the kinds it's about**, in a `kinds` key in `case.yml`. A case with no `kinds` tests only the core. **Every kind has cases of its own**, for each operation that applies to it. That's RAT-297. A directory split (`core/`, `kinds/<kind>/`) was considered and rejected. The core library runs every case, so a split would either duplicate the kind cases or hide them from the core.

**Two releases, separately:**

- **A version of the specification is released when the core library passes every fixture, with none pending.** The library's runner produces the outputs that are still pending, and a person reviews them. This replaces D22's "when Needs Must passes its fixtures", and the release check in D36.
- **A plugin conforms to a version when it passes the cases for its own kinds,** on a library that implements that version. It says which library version it passed with. Releasing the spec doesn't wait on every peer.

**Showing how to build a plugin.** There's no reference implementation. Sullivan's writer for goals, quality goals and stakeholders is the worked example of a kind built on the library. Those kinds don't use types, derived values, assessments, `copy` or requests. For each of those, the fixtures and the library's documentation are the reference, and they point to a peer that uses it.

**The Workbench** is in TypeScript and can't vendor a Python library. It implements the core itself and runs every fixture, as the core library does. That keeps D9's test: an implementation in another language is built from the prose, the data and the fixtures alone.

**What testing in parts doesn't catch:**

- **Peers pinned to different library versions** can disagree. Each library version says which version of the specification it implements, and a plugin's conformance names the library version it passed with.
- **What a plugin does that the library doesn't see,** such as a skill that edits files by hand, is outside every fixture. It's the owner's to test.
- **A kind with no plugin yet** (Armageddon's, Ludgate's) is covered by the core library through its definition. Only its owner's own behaviour waits.

**What changes here:** `spec/conformance.md` (where expected outputs come from, which cases a runner chooses, and what releases a version), `README.md` (what releases 2.0), `spec/identity.md` (one shared library for the Python plugins, where it said there was none), `CLAUDE.md` (Needs Must is no longer the reference implementation), `schemas/case.schema.json` (`kinds`, RAT-297), and the change log's 2.0 row.

**What the peers must change:**

- **Sullivan:** take ownership of the core library (RAT-285), make it neutral, and release it for the peers to vendor. Run every fixture with its runner, and produce the outputs still pending, for review (RAT-283). Its intent writer is the worked example for the other peers (RAT-267).
- **Needs Must:** vendor the core library back from Sullivan, pinned (RAT-295). Keep its older forms and its request handling in its own scripts. It's no longer the reference implementation (RAT-263).
- **Chesterton, Whiskey Tango, Cerberus, Ludgate, Armageddon and Soap Dispenser:** in their 2.0 issues, vendor the core library from Sullivan, rather than building one. Run the cases for their own kinds.
- **The Workbench:** implement the core in TypeScript, and run every fixture (RAT-268).

## 2026-12-06

### D38. One assessment per kind, for now (RAT-301)

**This replaces D21's "a kind may have several assessments".** The naming rules couldn't support a second assessment. Every assessment's first stage has no prefix (D21), and every stage stores a tier beside its output. So two assessments on one kind would always clash on `tier`, and on any factor key their schemes share. Taken as written, `key-clash` made every kind with two assessments invalid.

**A kind takes at most one assessment.** The meta-schema says so (`maxProperties: 1`), and a definition with two is `definition-schema`. Only `risk` takes one today. The requirement's `priority` and `sizing` were only an example in prose, and no definition or peer plan uses two.

**The assessment keeps its bare keys for good:** `likelihood`, `rating`, `tier` and the rest. If a kind ever needs a second assessment, a later version may let that one declare a prefix for its keys (`assessments: {sizing: {prefix: sizing, …}}`), with at most one left unprefixed. Adding it then renames nothing already stored. How a declared prefix combines with a stage's prefix, and what the project file and views show, is designed when a real kind needs it.

**Alternatives considered:**

- **Prefix every assessment but the first.** The order of `assessments` would start to matter, and removing the first would rename keys.
- **Prefix every assessment when there's more than one.** Adding a second would rename the first one's keys, which needs a migration.
- **Name the tier after the output** (`rating-tier`). That renames `tier` and `residual-tier` in every risk, and in 59 fixture files, for something nothing needs yet.
- **A declared prefix now.** It would work, but it means designing and testing a feature with no user, and 2.0 is otherwise ready.

**The shapes stay as they are.** An artefact's `schemes` is still keyed by assessment, and the project file's `assessments` by `<kind>/<assessment>`, so a second assessment needs no change to either.

**What changes here:** `spec/definitions.md` and `spec/assessment-schemes.md` (at most one assessment, and `key-clash` no longer compares assessments), the definition meta-schema (`maxProperties: 1`), `key-clash`'s summary in `issues.yml`, a new fixture `definitions/two-assessments`, and the change log's 2.0 row.

**What the peers must change:**

- **Sullivan:** the core library's test that two assessments clash becomes a test that they're `definition-schema`.
- **Everyone else:** nothing. No kind takes two assessments.

### D39. Sullivan's writers check the older configs before creating a project file (RAT-286)

**This extends D24's "only Sullivan reads older plugin configs" from `sullivan init` to Sullivan's writers.** A plugin that finds no project file creates one, after checking its own config for a `project_id`. Sullivan's own config has never held one. So a Sullivan writer that ran first on an existing project would always create a new ID, even though Sullivan is the one plugin allowed to see the IDs its peers left behind.

**Before it creates a project file, a Sullivan writer checks `.needs.yml`, `.chesterton.yml`, `.cerberus.yml` and `.risks.yml`, as `sullivan init` does.** If any holds a `project_id`, it stops with `project-id-in-config`, reports every ID it found, writes nothing, and points the architect to `sullivan init`. It never adopts an ID from them. Mapping existing output folders to path overrides stays `sullivan init`'s job.

**Nothing changes for the peers.** Each still reads only its own config, and the list of older configs is still closed. The trade-off stays for a peer that runs first. It closes for Sullivan.

**Alternatives considered:**

- **Create the file after checking only `.sullivan.yml`,** as any peer does. That's simpler, but Sullivan would then create a second ID in exactly the case it already knows how to catch.
- **Refuse to write without a project file,** and point to `sullivan init`, as Sullivan's 1.1 writers did. That's stricter than the page, which says the first plugin to run creates the file.

**What changes here:** `spec/project-file.md` (step 1 and "Only Sullivan reads older plugin configs"), `spec/identity.md`, `project-id-in-config`'s summary in `issues.yml`, `fixtures/drift/README.md`, a new fixture `drift/sullivan-stops-at-any-older-project-id`, the drift check in `tests/`, and the change log's 2.0 row.

**What the peers must change:**

- **Sullivan:** its writers check the older configs before creating a project file (RAT-286). The core library's `Plugin` takes the older configs to check, and only Sullivan passes them.
- **Everyone else:** nothing.

## 2026-12-17

### D40. Required means structure, expected means complete, gates guard a status (RAT-432)

**The problem.** Every kind requires its full content at creation, but no kind checks anything when an artefact is approved. The spec is strict at capture, when little is known, and loose at approval, when it matters. The findings are on RAT-432. In short:

- **Capturing needs guesses.** A requirement can't be created without priority, owner and verification-method, or a risk without likelihood, impact and treatment.
- **`TBC` only half works.** Writers put it in text fields, but enums such as priority or treatment can't hold it, and a check can't tell it from a real answer.
- **A required `manual-review` field makes a person confirm a guess** at the moment nobody knows the answer.
- **Nothing guards a status change.** `transitions[].requires` exists, but only ADR declares transitions, and it requires nothing. A requirement can reach `approved` with an empty statement, or be created there through `create-statuses`.

**Three levels replace the single `required` list.**

| Level | What it protects | Issue | When it refuses |
| -- | -- | -- | -- |
| **Required** | The title, type and lifecycle that the folders, IDs and graph depend on, and who wrote it | `missing-field`, error | Every write |
| **Expected** | How complete an artefact is for its stage | `expected-field`, info, or `overdue-field`, warning | Never |
| **Gates** | Statuses that other people or plugins rely on | `unmet-gate`, error | Only moving to, or creating at, the gated status |

**The envelope is unchanged.** `id`, `uid`, `project-id`, `kind`, provenance and `schemes` aren't part of any definition's `required` list. Their checks stay errors on every write, as identity.md and provenance.md define them.

**Required shrinks to the structural floor:** the title field, the type field where the kind has one, the lifecycle field, and `author` where the kind has one. Everything else that's required today becomes expected. `invalid-field` still applies to any value that's present: a wrong value is worse than none, because it reads as an answer.

**`expected` is a new definition key, keyed by lifecycle category:** `expected: {proposed: [statement, source], active: [owner, priority, verification-method]}`.

- **The fields expected of an artefact** are those listed for its current category and every category before it, in the order `proposed`, `active`, `done`. A `retired` artefact expects nothing.
- **A missing field expected at the current category is `expected-field` (info).** A missing field expected at an earlier category is `overdue-field` (warning): an approved requirement with no verification method, for example.
- **Expected fields never refuse a write.** They are the to-do list for skills, and the measure of how complete an artefact is in views.
- **Risk and stakeholder start in `active`,** so everything they expect applies from creation, at info. That's accepted: neither has a draft stage to grade.

**`gates` is a new definition key, keyed by target status,** separate from `transitions`: `gates: {approved: [statement, priority, owner]}`.

- **Checked by `transition` and by `create`.** A move to a gated status, or a create at one (through `create-statuses`), is refused while a gated field is absent (`unmet-gate`).
- **Declaring a gate doesn't restrict moves.** `transitions` still decides which moves are allowed. A gate only adds a condition on arriving.
- **No kind declares a gate in 2.1.** Gates are added from evidence, when real use shows that reaching a status without a field caused a problem.
- **`transitions[].requires` stays,** for a condition that depends on where the move starts.

**"Present" is defined once, for required fields, expected fields, gates and `requires`.** A front-matter field is present when it holds a value other than `null`. A body field is present when its section holds text other than the field's `empty-text`. An empty `## Outcome` or one holding `_None._` doesn't count. Required body fields keep their weaker rule: they only need their section.

**`author` is required, and filled in for the person.** A new catalogue operation, `person`, gives the operation's `confirmed-by`. Requirement, ACD, ADR and risk declare `author` with `default: {person: confirmed-by}`. So the person who creates an artefact is its author unless the payload names someone else, and a value taken from `confirmed-by` is confirmed by definition: nobody is asked twice. Without `confirmed-by` and without an `author` in the payload, the operation gives no value, and the create is refused (`missing-field`). Goal, quality goal and stakeholder have no `author` field.

**`required` is checked after defaults are applied.** A field a default fills in counts as given, as the lifecycle field's starting status already does.

**`manual-review` is unchanged (writer rule 7).** An operation that sets one still needs `confirmed-by`. With these fields no longer required, an agent leaves out what it doesn't know rather than writing a guess for someone to confirm. "Humans decide" (principle 6) stays as it is.

**`TBC` leaves artefacts.** An unknown field is left out: `null` already means absent, and a check can see an absent field. `TBC` stays in request drafts, where it marks the fields a person decides ([requests.md](../spec/requests.md)).

**`update` checks only what it changes:** each field it sets is valid, and it doesn't remove a required field. That allows an incomplete artefact to be repaired one field at a time, and it's what ratio-core already does.

**An unrated risk is valid.** An assessment's first stage with no values gives no output and no error, as an `optional` stage does already.

**Each kind gets version 2 of its definition, except `control`.** Cerberus generates controls whole, so nothing in them is hard to capture.

| Kind | Required | Expected at `proposed` | Expected at `active` |
| -- | -- | -- | -- |
| requirement | title, type, status, author | statement, source | owner, priority, verification-method |
| acd | title, type, status, author | description, source | owner |
| adr | title, status, author | context, options, source | outcome, owner, decision-makers |
| goal | title, status | purpose, source | advantage, metric |
| quality-goal | title, status | quality, scenario, source | priority |
| risk | title, category, status, author | none | source, owner, likelihood, impact, treatment |
| stakeholder | role, status | none | topic, influence, source, expectations |

`decision-makers` is new to the ADR's list. An accepted ADR with no decision-makers is incomplete, and nothing said so before.

**A version that only loosens is reached by the next write, with no `migrate`.** A definition version with no `migration` steps, whose `required` adds nothing to the previous version's, and which removes no declared field, is reached implicitly. The next operation that writes the artefact records the new version in `updated-by.definition` and checks the artefact against it. It adds no change-log row of its own. Readers still report an unwritten artefact as `older-definition` (info). Any other new version still needs `migrate`, as D19 says. If the C4 solution model's changes give a kind's version 2 migration steps, that kind's artefacts take the explicit `migrate`.

**One release with the C4 solution model.** Both change the linking kinds. Each kind gets one version 2 holding both changes, so each plugin and the Workbench update their vendored copy once, and no artefact migrates twice.

**Alternatives considered:**

- **Make `missing-field`'s level depend on the stage.** `issues.yml` gives each code one level, and one code with two levels would make a finding's level depend on context that fixtures don't show.
- **Gates as `transitions[].requires`.** Declaring `transitions` makes it the complete list of moves, so one gate would mean listing every move of the kind. A create at a gated status would skip it.
- **Expected by status, not category.** Every kind already maps its statuses to the four categories, so one rule covers them all. A kind can get status-level expectations later if it needs them.
- **Leave `author` expected, and let each user interface pre-fill it.** Simpler for the spec, but every plugin and agent would fill it its own way, and an agent's capture would have no author.
- **Let an agent write an unconfirmed `manual-review` value at capture.** It would change principle 6 and writer rule 7, and loosening `required` removes the pressure that caused it.
- **Keep `TBC` as a recognised "unknown".** Only worth it if "asked, and nobody knows" must be told apart from "not asked". Nothing needs that yet.
- **Migrate every artefact to version 2 explicitly.** Every artefact in every project would need a `migrate` and a change-log row for a change that alters nothing in it.
- **Gate overrides with a recorded reason.** Not needed while no kind declares a gate.

**What changes here** (the implementation, which follows this decision):

- [definitions.md](../spec/definitions.md): the `expected` and `gates` keys, the `person` operation, `required` checked after defaults, what "present" means, the checking list, `TBC` out of the common-fields table, and `undeclared-field-reference` covering both keys.
- [writer-operations.md](../spec/writer-operations.md): `create` and `transition` check gates, and `update` checks only what it changes.
- [versions.md](../spec/versions.md): versions that only loosen are reached implicitly.
- [assessment-schemes.md](../spec/assessment-schemes.md): a first stage with no values gives no output and no error.
- The definition meta-schema, and `expected-field`, `overdue-field` and `unmet-gate` in `issues.yml`.
- `kinds/<kind>/2.yml` for the seven kinds, without `TBC` in their descriptions, and `_format.md` regenerated in the fixtures and the sample repo.
- New fixtures:
  - create with only the required fields, `author` filled from `confirmed-by`;
  - create refused with neither `author` nor `confirmed-by`;
  - the `person` operation, in `derive/`;
  - `expected-field` and `overdue-field` reported;
  - an empty body section failing a gate;
  - a create at a gated status refused;
  - a version that only loosens, reached by an update.
- A check in `tests/` that a version with no migration steps only loosens.
- The change log's 2.1 row.

**What the peers must change:**

- **Every writer:**
  - `create` refuses only on the new `required` list;
  - check gates on `transition` and `create`;
  - report `expected-field` and `overdue-field`;
  - record the new version on write when it only loosens;
  - stop writing `TBC` into artefacts.
- **Needs Must:** its eliciters ask for owner, priority and verification-method when they're known, and leave them out when they aren't. The ACD writer stops writing `TBC`.
- **Chesterton:** its eliciter and writer stop writing `TBC` for the owner.
- **Whiskey Tango:**
  - a risk can be written before it's assessed;
  - the review skill's ownerless-risk check reads `expected-field` and `overdue-field` instead of looking for `TBC`.
- **Cerberus:** request drafts mark the required and expected fields `TBC`, not only the required ones.
- **Sullivan:** the core library implements `expected`, `gates`, the `person` operation, implicit loosening versions and the new issue codes.
- **The Workbench:**
  - ratio-core implements the same;
  - Archway shows `author` pre-filled with the signed-in person, and status with the starting status;
  - the MCP tools return expected-field findings;
  - Archway labels only required fields "(required)", and shows how complete each artefact is;
  - **separately from this decision,** Archway's create form gives editors to fields an assessment scheme adds, without which a risk can't be created at all.

### D41. Details settled while implementing D40 (RAT-433)

**"Only loosens" means every valid artefact stays valid.** D40's test (no migration steps, no new required field, no field removed) let through versions that tighten: a narrowed enum, a new `pattern`, a removed status. Because `update` checks only what it changes, an artefact could reach such a version quietly and keep a value that's now invalid. So a version only loosens when, against the version before it:

- it has no `migration`;
- every field is still declared, with the same `type` and validation keywords, except that an `enum` may gain values, and it stays in the front matter or in the body, as it was;
- `required` adds nothing;
- derived values are unchanged, and no stored derived value is added;
- the title, type and lifecycle fields, `types`, `codes`, `folders` and `assessments` are unchanged;
- each link field keeps its relationship, its targets and its placeholders.

Labels, descriptions, defaults, new fields, `expected`, `gates`, `transitions` and `create-statuses` may change: none of them makes a stored artefact invalid. **A version with no `migration` must only loosen,** and one that tightens declares a `migration`, so its artefacts take an explicit `migrate`. CI checks every version in `kinds/`, and every case's own definition, against the version before it ([versions.md](../spec/versions.md#a-version-that-only-loosens)).

**A case's own definition replaces the spec's at the same version, for that case.** With a real version 2 of most kinds, the fixtures' own `requirement@2` and `adr@2` would otherwise break conformance.md's rule that a case keeps only "a version the spec doesn't have". Renumbering them on top of the real version 2 would tie them to files the C4 solution model is about to change. Each case's own definition's `label` now ends `(a fixture's own)`, and CI checks it.

- `writer/update-an-older-artefact` changed outcome under D40: its own version 2 changed only a label, so an update would now reach it. It now uses a version 2 with migration steps, and still tests `requires-migration`.
- `writer/update-reaches-a-loosening-version` takes the label-only version 2, as the D40 fixture for a version that only loosens. It's a case's own, so it stays stable whatever C4 does to the real `requirement@2`.

**The smaller details:**

- **`person` is used only as a field's `default`.** Anywhere else, including a migration's `set`, the definition is invalid (`invalid-operation`). Its one form is `{person: confirmed-by}`.
- **`expected` needs `categories`, and `gates` needs a lifecycle whose field declares every gated status** (`invalid-lifecycle`). `expected` takes no `retired` list. Fields named in either must be declared, or added by an assessment (`undeclared-field-reference`), so risk can expect `likelihood` and `impact`.
- **Every operation that writes returns `expected-field` and `overdue-field`** for the artefact as it would be written, dry run or not, so skills and MCP tools get the to-do list. A refused operation returns only its other issues. Fixtures at version 1 don't change, because version 1 declares no `expected`.
- **`check` doesn't report gates.** Like transitions, they bind writers on a move, and a file can't say how it reached its status. A gated field that's also expected is reported as `overdue-field` once it's late.
- **An assessment's first stage with only some values** gives no output and no error, as with none. An unrated artefact still records its scheme in `schemes`.
- **The sample repository's artefacts stay at version 1,** as written. Its `_format.md` files are regenerated at version 2, and CI checks each artefact against the version it records, not the newest.

**Order with the C4 solution model.** D40 lands first, on `main`. The C4 work then changes the same `kinds/<kind>/2.yml` files, before 2.1 is released, so each kind still gets one version 2. If C4 gives a kind's version 2 migration steps, that kind's artefacts take an explicit `migrate` (D40). The peers update their vendored copy once, after both: each peer's issue for D40 (RAT-436 to RAT-441) is blocked by the 2.1 release (RAT-435), and the C4 work adds its own changes to the same issues.

**What the peers must change,** beyond D40's list:

- **Every writer:** return `expected-field` and `overdue-field` from every operation that writes; treat a body section holding only its `empty-text` as absent for expected fields, gates and a transition's `requires`.
- **The core library and ratio-core:** reach a version that only loosens, by this rule, on the next write, and refuse the others with `requires-migration`.

### D42. Which files are artefacts, and everything else is ignored (RAT-442)

**The problem.** The repository should be open to anything a person or another tool puts in it: Obsidian bases and canvases, notes, a tool's config or state files. None of them should need permission, and none should break a check. Three things get in the way:

- **The spec never says which files are artefacts.** identity.md says a file without its identity fails validation, and graph.md defines a node for each artefact, but neither says which files those are. Readers treat every `.md` file under a kind's directory as an artefact, so a plain note there fails with `missing-id`.
- **Reserved names for materialisations exist only to work around that.** They also put people's files at risk: a materialisation "can be regenerated or deleted at any time", and `index.md` and `index.base` are names Obsidian users and other tools create for themselves.
- **Data files must sit flat at the top of a directory.** That stops the C4 solution model from keeping its LikeC4 sources in folders, and LikeC4 keeps its manual layouts in `.likec4/`.

Much is already allowed. repository.md lets files that aren't artefacts sit beside artefacts, and directories the register doesn't list are allowed. The fix is a written rule for which files are artefacts, with everything else explicitly ignored.

**A candidate artefact** is a file that:

1. is in a kind's location: its directory, the kind's subdirectory in a shared directory, or a type folder, worked out from the register and the project file;
2. ends in `.md`;
3. isn't under a dot-directory, at any level.

**A candidate is classified by two signals:** whether its name matches `<ID>-<slug>.md` (identity.md) for a code that belongs to that location, and whether its front matter has `id` or `uid`.

| Name matches | Front matter has `id` or `uid` | Result |
| -- | -- | -- |
| yes | yes | An artefact, checked as now |
| yes | no | An artefact, with `missing-id`, `missing-uid` and so on, as now |
| no | yes | An artefact, with **`misnamed-artefact`** (warning) |
| no | no | Ignored, with no issue |

- **A misnamed artefact is still read,** so its links aren't lost. Recognising by name alone would make `FR-12-foo.md`, or a slug an agent got wrong, disappear from the graph without a report.
- **The signal is `id` or `uid`, not `kind`.** `_format.md` carries `kind`, and Obsidian users may add a `kind` property of their own. Nothing outside the family writes a `uid`.

**Everything else is ignored:** other file types, subfolders the spec doesn't know and their contents, and files outside the kind locations. Readers don't report them. Sullivan's coverage report counts them, but doesn't list them by default.

**An artefact moved out of its kind's location is ignored.** Readers don't search the rest of the repository for files with an identity. A moved artefact shows up anyway, because references to it become `broken-reference`.

**Dot-directories are ignored at every level,** not only at the root. This replaces the root-only rule in D17. The dot-files at the root (`.project.yml`, each plugin's config) are unaffected.

**Registering a data file states what it means, not permission to have it.** The owner still registers its data files, so other plugins know what they are and that no tool deletes them. Two rules change:

- **A pattern may include `/` and `**`,** such as `model/**/*.c4`. Data files still never sit inside a kind's subdirectory.
- **A Markdown data file needn't be registered by its exact name.** That rule existed so it couldn't be read as an artefact. It has no `id` or `uid` and its name isn't an ID, so it's ignored anyway.

**Materialisations leave the spec.** Which generated files a plugin writes, what it calls them and where it puts them are the plugin's business. Examples are indexes, summaries, Obsidian bases, Whiskey Tango's risk register and Eero's element links. A plugin may document them in its own formats. Two rules stay:

- **A tool never overwrites or deletes a file it didn't write.** How a tool knows a file is its own is up to the tool. This is what protects people's own files.
- **A generated Markdown file carries `derived: true`, and never `id` or `uid`.** This replaces the meaning of `derived` in D11, which tied it to materialisations.

**`_format.md` stays in the spec,** because it's a contract between plugins: Soap Dispenser and Sullivan's coverage read definitions from it. formats.md describes it as a file the owner publishes, no longer as a materialisation.

**The project file's `materialisations` key is deprecated.** Readers already ignore keys they don't recognise, so existing project files stay valid. It leaves the schema at the next major version.

**ID allocation is unchanged.** It scans file names for `<CODE>-<number>`, so a note named like an ID only makes the allocator skip a number.

**Settled while implementing (RAT-442):**

- **A kind with type folders has only those as its locations,** the folders the path rule gives. A `.md` file directly in `requirements/`, beside the type folders, isn't a candidate, and nor is one in a subfolder of a location.
- **The name matches only with the ID in its full form,** `<CODE>-<NNNN>`, zero-padded to four digits or more. `FR-2-rerun.md` with an `id` is a misnamed artefact.
- **A tool doesn't give a generated file a name of the form `<ID>-<slug>.md`,** or it would be read as an artefact with `missing-id`.
- **The fixtures' expected graphs are pending,** to come from the core library's runner as conformance.md says. Each case's `issues` are fixed now.

**This only loosens what readers accept.** Files that failed before are now ignored, and one new code is added. It fits a minor version. The C4 solution model depends on it, so it goes in the same release (RAT-435).

**Alternatives considered:**

- **Recognise artefacts by name alone.** It's cheap, and it matches ID allocation, which scans names only. But a misnamed artefact would drop out of the graph with no report, and losing an artefact silently is worse than a note being flagged.
- **Use `kind` as the identity signal.** `_format.md` and people's own notes may carry it.
- **Look for misplaced artefacts across the whole repository.** It means reading every `.md` file, and `broken-reference` already shows a moved artefact.
- **Keep reserved names, and protect people's files with a marker or the `_` prefix (`_index.base`).** Once readers recognise artefacts by rule, reserved names do nothing for reading. The only remaining need is not to overwrite other people's files, which the general rule covers.

**What changes here** (the implementation, which follows this decision):

- [repository.md](../spec/repository.md):
  - a new section saying which files are artefacts;
  - rule 4 says "plus any other files";
  - "Local materialisations" is replaced by a short section on files tools generate;
  - data-file patterns may include folders;
  - dot-directories are ignored at every level.
- [identity.md](../spec/identity.md): its check on identity fields applies to recognised artefacts.
- [formats.md](../spec/formats.md): `_format.md` described on its own terms.
- [project-file.md](../spec/project-file.md) and its schema: `materialisations` deprecated.
- [definitions.md](../spec/definitions.md): `derived` redefined.
- `issues.yml`: `misnamed-artefact`, warning.
- New fixtures:
  - a repository with Obsidian files;
  - a plain note in a type folder;
  - an artefact under the wrong name;
  - a dot-directory below the root;
  - a person's own `index.md`;
  - a data file in a subfolder.
- The test that compares `materialisations` lists goes.
- The change log's row.

**What the peers must change:**

- **Every reader** (Sullivan's core library and ratio-core): find artefacts by this rule, report `misnamed-artefact`, and ignore dot-directories at every level (RAT-436, RAT-441).
- **Every writer:** never overwrite or delete a file it didn't write (RAT-436, RAT-441).
- **Sullivan:** its coverage report counts ignored files without listing them, and stops listing materialisation names (RAT-436).
- **Plugins that write generated files** (Sullivan, Whiskey Tango, Eero): nothing they write changes. They stop relying on reserved names to protect their files (RAT-436, RAT-439, RAT-447).

### D43. A version that widens a field's limits still only loosens (RAT-443)

**The problem.** D41 lets a new version be reached on the next write, with no `migrate`, only if it only loosens. Its test is strict: every field keeps its validation keywords exactly, except that an `enum` may gain values. So raising a list's `maxItems` from 1 to 3 needs a `migrate` of every artefact, and a change-log row in each, although no stored value can become invalid.

The C4 solution model needs this. `architecture-view` declares `diagrams` as a list limited to one entry (`maxItems: 1`), because Eero and Archway support one diagram for now. The shape is a list from the start, so that allowing more later doesn't change the field's type. The limit is in the definition, so an implementation that reads one diagram is complete, not partial. A later version raises the limit.

**A version still only loosens when a field's keywords change like this.** D41's other conditions are unchanged.

| Keyword | Allowed change |
| -- | -- |
| `maxItems`, `maxLength`, `maximum` | raised, or removed |
| `minItems`, `minLength`, `minimum` | lowered, or removed |
| `uniqueItems` | `true` to `false`, or removed |
| `format` | removed |
| a map's `required` | entries removed |
| a map's `properties` | new properties added, only where the version before has `additionalProperties: false` |
| a map's `additionalProperties` | `false` to `true`, or removed |
| `items` | the same rules, applied to the items |
| `enum` | gains values, as D41 says |
| `type`, `pattern` | unchanged |

`items` and `properties` are compared one level deep, as deep as the schema subset allows.

**A new property needs `additionalProperties: false` before it.** Without it, a stored map may already hold that key with any value, and the new property's schema could make it invalid. Every map in the definitions sets it to `false` today. This was narrowed while implementing (RAT-443).

**Alternatives considered:**

- **Allow a `pattern` to change.** There's no reliable way to tell whether one regular expression accepts everything another does. A changed `pattern` still needs a `migrate`.
- **Make `diagrams` one map now, and a list later.** The change of type would migrate every view artefact.
- **Leave `diagrams` unlimited, and let Eero and Archway read only the first entry.** An artefact with two would be valid, and they'd show half of it. They'd no longer conform.

**What changes here** (the implementation, which follows this decision):

- [versions.md](../spec/versions.md): the rule for a version that only loosens.
- The check in `tests/` that compares each version in `kinds/`, and each case's own definitions, with the version before.
- New fixtures:
  - a version that raises a limit, reached on the next write;
  - a version that tightens a limit, refused with `requires-migration`.
- The change log's row.

**What the peers must change:**

- **The core library and ratio-core:** apply the same comparison when deciding whether to reach a version on the next write.

### D44. Attachments: files that sit beside their artefact (RAT-444)

**The problem.** People want to show images in artefacts: a diagram in an architecture view, a mockup in a requirement, a screenshot in a risk. repository.md lets files that aren't artefacts sit beside artefacts, and D42 makes sure readers ignore them. But nothing says where an image goes, how an artefact refers to it, or how Archway and the plugins add one. The C4 solution model needs this too: an `architecture-view`'s `diagrams` may name an image instead of a LikeC4 view.

Two facts make it simple:
- **Artefacts never move.** No writer operation renames or moves a file, and a change of title rewrites only the top heading. A link from an artefact to a file beside it stays valid.
- **The body is kept as written.** An update replaces one section and leaves every other byte alone, so an image link in the body already survives updates.

**An attachment sits beside its artefact, named `<ID>-<name>.<ext>`.** For example, `BBV-0001-legacy-estate.png` beside `BBV-0001-breeze-reporting-platform.md`.

- **The ID prefix says which artefact owns it,** whoever else links to it. An artefact's attachments are found with one directory listing.
- **Its path can be worked out from the artefact's,** as repository rule 1 asks of artefacts.
- **It's never a `.md` file,** so it's never a candidate artefact (D42). ID allocation counts its name as the ID it repeats, which is already taken, so that's harmless.
- **It works unchanged in GitHub, Obsidian and VS Code,** because a link to a file in the same folder resolves everywhere.

This refines D42: an attachment in a kind's location is no longer simply ignored. Readers know it by its name, and the graph lists it. **An attachment is a file in a kind's location, not under a dot-directory, not ending in `.md`, named `<ID>-<name>.<ext>`** for a code that belongs to that location. Its owner is the artefact with that ID in the same folder.

**In the body, an image is standard Markdown with a relative path:** `![Legacy estate](BBV-0001-legacy-estate.png)`. Writers never write Obsidian's `![[…]]` form, which GitHub and Archway don't read. A person using Obsidian turns wikilinks off, and has new links written as a path relative to the file. **The spec doesn't check links in the body, for now.**

**In a field, a file entry names one of the artefact's own attachments,** as a bare file name: in the same folder, and starting with the artefact's own ID. Anything else is `invalid-field`. A bare name can't break when a project relocates a directory, because the file moves with its folder. `architecture-view`'s `diagrams` is the first such field.

- **A definition marks a file entry with `attachment: image`.** It goes on a string field, on a list's items when they're strings, or on a string property of a map, the field's own or its items'. The last lets a list of maps hold an image in one property and something else, such as a LikeC4 view, in another. It never goes on a body field or a derived value.
- **`image` is the only value for now.** A value, rather than `true`, leaves room for another later without changing what `image` means.
- **Adding `attachment` to a field, or changing it, doesn't only loosen** (D41, D43): a value valid before may not be a file entry. Removing it does.
- **`copy` leaves out a field that holds a file entry,** and reports it (`attachment-dropped`, info), as it does a link field. The copy has a new ID, so the source's attachments aren't its own, and an operation changes one artefact, so it can't copy them too.

**Existing kinds get no attachment fields here.** Every artefact can already own attachments, link them from its body and have them listed in the graph, with no change to its definition. A field is needed only when a tool must find an image by what it means, as Archway and Eero must find a view's diagram, and no existing kind has that need yet. When one does, its owner adds the field in a new version: a new field only loosens (D41), so it's reached on the next write. An opt-in key on a definition (`attachments: true`) would withhold from other kinds something that costs nothing.

**An image that several artefacts use should be an artefact itself.** A diagram that a building-block view shows, an ADR cites and a risk refers to is knowledge, with a status, a change log and an explanation. The others refer to that artefact, not to the image. This is the recommended pattern.

- **Linking to another artefact's attachment from the body is allowed,** as a plain relative path (`../../requirements/functional/FR-0002-error-screen-mockup.webp`). It isn't checked, and it breaks if a project relocates a directory.
- **A folder of shared assets with no owner,** such as `assets/` for logos, is allowed by D42 and outside the spec's model.
- **Copying a file to each artefact** works, but the copies drift. Nothing stops it, and nothing recommends it.

**New codes.** Two for readers:

| Code | Level | When |
| -- | -- | -- |
| `broken-attachment` | warning | A file entry in a field names a file that doesn't exist. A warning, like `broken-reference`, because the file may still be on its way |
| `orphaned-attachment` | info | An attachment whose ID matches no artefact, such as one left behind after a deletion |

And five for writers, settled while implementing (RAT-444):

| Code | Level | When |
| -- | -- | -- |
| `invalid-attachment-name` | error | `attach` is given a name ending in `.md`, with no extension, or whose slug is empty |
| `not-an-attachment` | error | `detach` names a file that isn't one of the artefact's own attachments |
| `attachment-in-use` | error | `detach` names a file a field of the artefact still names |
| `missing-artefact` | error | An operation on an existing artefact is given a file that doesn't exist, or isn't an artefact. No code covered this before, for any operation |
| `attachment-dropped` | info | `copy` left out a field holding a file entry |

**Formats.** Any file may be an attachment. A field that shows an image accepts PNG, JPEG, SVG, WebP and PDF, judged by the file's extension. Another type in such a field is `invalid-field`. The list is in the spec, not a `pattern` in the definition, so adding a format later changes no definition and migrates nothing (D43).

**What a reader that displays an artefact must do with them:**

- **PNG, JPEG, SVG and WebP:** show the image. **An SVG is shown only as an image** (an `<img>` element), never inline in the page, so any script in it can't run.
- **PDF:** show it, or offer it to open or download. A link is enough. When it's shown, it's in the browser's own sandboxed viewer.

This minimum lets Archway conform from its first release with a link for PDFs, and display them whenever it's worth building.

**The graph gives each artefact node `attachments`:** the paths of the files it owns, sorted, worked out from their names. Attachments aren't nodes, because nothing links to an attachment except its owner. **The key is left out when there are none,** as `category` is, so no graph already reviewed changes. An orphaned attachment is an issue of the repository's, with its path.

**Two writer operations:**

| Operation | Does | Refuses |
| -- | -- | -- |
| `attach` | Writes `<ID>-<name>.<ext>` beside the artefact. `<name>` is made a slug, and the extension is lower case. Adds a change-log row to the artefact, and sets `updated` and `updated-by`. With `replace: true`, overwrites one of the artefact's existing attachments: that's how a diagram gets a new version | A file that exists, without `replace` (`file-exists`). A name that would end in `.md` (`invalid-attachment-name`). An artefact that doesn't exist (`missing-artefact`) |
| `detach` | Deletes one of the artefact's attachments. Adds a change-log row, and sets `updated` and `updated-by` | A file that isn't the artefact's own attachment (`not-an-attachment`). One that a field still names (`attachment-in-use`) |

Settled while implementing (RAT-444):

- **The name `attach` is given** is split at its last `.`. The extension is lower-cased, and must be letters and digits. The rest is made a slug. A name that already starts with the artefact's ID doesn't get it twice, so `attach` with `replace` can be given the existing file's name.
- **Two files, in order.** The contract says one operation changes one artefact file. `attach` and `detach` also change one of its attachments. Each checks everything first, the artefact's guard included, then writes or deletes the attachment, then updates the artefact. If the second step fails, the attachment still names its owner, so nothing is lost: only the change-log row is missing.
- **`detach` is the only operation that deletes a file.** Deleting an artefact stays a person's act, in git.
- **The change log** says `Attached: <file>`, `Replaced: <file>` or `Detached: <file>`.
- **The fixtures' format** gains the operations `attach` and `detach`, their inputs (`source`, the file to attach, relative to the case; `name`; `replace`; `attachment`), and `expect.removed`, the files an operation deletes.

**How a slug is made,** for artefacts and attachments alike, settled while implementing (RAT-444). identity.md gave only the form `<ID>-<slug>.md`, and Sullivan and ratio-core already disagreed: Sullivan kept non-ASCII letters and deleted punctuation (`a/b` → `ab`), and ratio-core folded accents and turned punctuation into hyphens (`a/b` → `a-b`). The rule: decompose (NFKD) and drop combining marks; lower-case; delete apostrophes (`'` and `’`); replace each run of anything but `a–z` and `0–9` with one `-`; trim `-` from both ends; cut to 128 characters, and trim any `-` left at the end. An artefact whose slug is empty is named `<ID>.md`, which resolving already accepts. An attachment's is refused.

- **ASCII only,** so a name is the same on every file system and in every URL.
- **128 characters, not Sullivan's 60.** Titles are often longer, and 128 still leaves a deep path well inside Windows' 260-character limit.
- **A slug is made once,** when the file is written. A change of title doesn't rename the file.

Setting a field such as `diagrams` stays an ordinary `update`, so uploading a diagram in Archway is `attach`, then `update`. D42's rule that a tool never overwrites or deletes a file it didn't write still holds: `replace` and `detach` are explicit requests from a person or a skill.

**Alternatives considered:**

- **A folder per artefact** (`BBV-0001/`). It doubles the folders, and GitHub and Obsidian show one beside every artefact.
- **A shared attachments folder,** per directory or for the whole repository. Links need `../`, ownership is lost, and deleting an artefact leaves its files behind.
- **An `attachments` list in the front matter.** The name already says which artefact owns a file, so a list only repeats it, and it could drift.
- **A qualified form for file entries in fields** (`requirement/FR-0002/error-screen-mockup.webp`), which would survive a directory being relocated. Neither Obsidian nor any other plain viewer can follow it. And once a field may name only the artefact's own attachments, a bare name never breaks.
- **Checking image links in the body, and an `embeds` list in the graph.** That's the main way images are used, but it adds Markdown parsing to every reader. It can be added later, from evidence.
- **The formats as a `pattern` on `file`.** Under D43 a changed `pattern` doesn't only loosen, so adding PDF or GIF later would migrate every artefact.
- **Leaving PDF out until an implementation displays it.** The "show or link" minimum costs nothing to implement, and adding PDF later would mean another spec change.
- **No writer operations, with attachments as plain files each tool writes its own way.** Each writer would work out the folder, the name and the record differently. D3 has parallel writers agree through operations the spec defines and fixtures test.

**What changes here** (the implementation, which follows this decision):

- [repository.md](../spec/repository.md): a section on attachments, and `<ID>.md` as an artefact's name when its slug is empty.
- [identity.md](../spec/identity.md): how a slug is made.
- [definitions.md](../spec/definitions.md) and the definition meta-schema: `attachment: image`, and the formats it accepts.
- [versions.md](../spec/versions.md) and the check that compares versions: adding or changing `attachment` doesn't only loosen.
- [writer-operations.md](../spec/writer-operations.md): `attach` and `detach`, `missing-artefact`, and `copy` leaving out file entries.
- [graph.md](../spec/graph.md) and the graph schema: `attachments` on artefact nodes.
- [conformance.md](../spec/conformance.md) and the case schema: the new operations, inputs and `expect.removed`.
- `issues.yml`: the seven new codes.
- New fixtures:
  - attaching, and attaching with `replace`;
  - a refused overwrite, so `file-exists` now has a fixture;
  - a refused `.md` name;
  - attaching to an artefact that doesn't exist;
  - detaching, a refused detach of a file a field still names, and of another artefact's file;
  - a valid file entry, a broken one, one in a format a field doesn't show, and one naming another artefact's file;
  - a copy that leaves out a file entry;
  - a slug made from a title with accents, punctuation and an apostrophe;
  - the graph's `attachments`, and an orphaned attachment;
  - a valid definition with file entries, and one with `attachment` on a number.
- The link check skips inline code, so a page can show a Markdown link as an example.
- `.gitattributes` marks the fixtures' images as binary.
- The change log's row.

**What the peers must change:**

- **The core library (RAT-448) and ratio-core (RAT-449):**
  - recognise attachments by name;
  - check file entries in fields;
  - report the new codes;
  - list `attachments` in the graph;
  - implement `attach` and `detach`, and leave file entries out of a copy;
  - make slugs by the rule above. Both differ from it today: Sullivan in its non-ASCII letters, punctuation and length, ratio-core in its length;
  - name an artefact `<ID>.md` when its slug is empty.
- **Sullivan:** its coverage report lists orphaned attachments (RAT-448).
- **The Workbench (RAT-449):**
  - Archway uploads through `attach`, and shows attachments by the minimum above;
  - the MCP tools offer `attach` and `detach`;
  - **separately from this decision,** a project that keeps images in Git LFS needs Archway to fetch them, because GitHub's tarball snapshots hold only LFS pointer files.
- **Plugins that write images** (Eero, when it exports a diagram): write them through `attach` (RAT-450).

### D45. The C4 solution model (RAT-451)

**Where this comes from.** The Workbench's "C4 solution model for Archway", settled in review on 11 December 2026, designed the solution model with the Project Breeze example. "C4 solution model in the Workbench" (16 December) followed with how Archway would read it. This decision takes that design into the spec, and changes it where the spec's rules or later decisions required. **Where the two documents differ from this decision, this decision wins.** The differences are listed at the end.

The shape, from the proposal:
- the solution design is a model in the project repository, kept as text, with LikeC4 as the first binding;
- a new plugin, **Eero**, owns it, along with the kind that explains its views;
- artefacts link to the model's elements, and Archway derives everything an element page shows;
- elements themselves aren't artefacts: a file per element would bury the model.

**The spec defines model nodes; a binding defines LikeC4.** No implementation can resolve `element/breeze.ingestion` from the spec without parsing LikeC4, and CLAUDE.md's test is that a third implementation can be built from the prose, the data and the fixtures alone. So the spec defines **the model-node format**, a JSON document with its own schema, as the interface between a binding and a reader:

- **Elements and deployment nodes,** each with:
  - `uid`;
  - `fqn`;
  - `node` (`element` or `deployment`);
  - `parent`;
  - `c4-kind`;
  - `title`;
  - `tags`;
  - `lifecycle` (`proposed`, `current`, `retiring` or `retired`, or absent);
  - `option` (`true` or `false`).
- **Views,** each with `id`, `title` and its kind: `element`, `dynamic` or `deployment`. The view checks below need them.

A **binding** turns a model into that format. Eero is the binding for LikeC4: the LikeC4 version it pins, `metadata { uid }`, the lifecycle tags (`#proposed`, `#current`, `#retiring`, `#retired`, `#option`) and how they map onto `lifecycle` and `option`. **Readers resolve references against the nodes.** Fixtures supply the nodes as a file beside the repository. How a reader gets them in practice (an MCP tool, the CLI, a cache) is up to the implementation. LikeC4 stays entirely outside conformance. That also answers, for the spec, the proposal's deferred question of how the Python plugins read the model.

**Model references** are `element/<fqn>` and `deployment/<fqn>`. A deployment reference means a deployment node, not an instance.

- **`element` and `deployment` are reserved:** no kind may take either name, because `<kind>/<id>` and `element/<fqn>` share one form.
- **A model reference stays within its project.** Nothing needs a reference to another project's model.
- **A reference that resolves to no node is `broken-reference`** (warning), as for an artefact. Repairing a moved element, by its uid's earlier FQNs, is the binding's job (Eero's `element-moved`), not the spec's.
- **In the graph,** an element or deployment node is a node keyed by its `uid`, or `element:<fqn>` or `deployment:<fqn>` when it has none, as an artefact without a uid is keyed by its path. Link fields become edges to them, with inverses derived. Rolling links up to parent elements is for views, not the graph. Views aren't graph nodes.

**An `elements` link field on six kinds,** each with its own relationship:

| Kind | Relationship | Inverse |
| -- | -- | -- |
| requirement | `allocated-to` | `allocated` |
| risk | `materialises-in` | `exposed-to` |
| control | `implemented-by` | `implements` |
| adr | `affects` | `affected-by` |
| acd | `concerns` | `concerned-by` |
| stakeholder | `represented-by` | `represents` |

- **Stakeholder is new to the list.** A context diagram's actors are often the project's stakeholders, and `represented-by` records which actor stands for which stakeholder.
- **`targets` may name `element` and `deployment`,** as well as kinds. A model reference in a field that doesn't allow it is `disallowed-target`.
- **Placeholders are allowed (`elements-pending`).** The Breeze example found requirements with nowhere to land, such as FR-0004 and RR-0006, because the model didn't have the part yet. A placeholder records that, as a stakeholder placeholder records an unidentified stakeholder.
- **Not expected, for now.** Coverage rules are deferred, so an unallocated requirement raises nothing.
- **No migration.** A new optional field only loosens (D41), so each kind's version 2 is still reached on the next write. This settles D40's "if C4 gives migration steps": it doesn't. `control`, which kept version 1 under D40, gets its first version 2, holding only this field.

**A new kind, `architecture-view`,** with four types:

| Code | Type | Expected kind of view |
| -- | -- | -- |
| `CTX` | context | any |
| `BBV` | building-block | any |
| `RTV` | runtime | `dynamic` |
| `DPV` | deployment | `deployment` |

- **One kind with four types,** because they share fields and lifecycle. They differ only in which view each expects, and in the arc42 headings that suit them.
- **The name is `architecture-view`, not the proposal's `view`.** "View" already means presentation outside the repository (Sullivan's arc42 view, the Workbench view config), and `view/BBV-0001` would collide with a reference to a model view.
- **A project may have any number of each type.**

**Its first definition, `architecture-view@1`:**

| Part | Content |
| -- | -- |
| Required | `title`, `type`, `status`, `author` (D40's structural floor) |
| Lifecycle | `draft` → `proposed` → `accepted` → `superseded`. Categories: draft and proposed are `proposed`, accepted is `active`, superseded is `retired` |
| Expected at `proposed` | `overview`, `scope` |
| Expected at `active` | `diagrams`, `motivation` |
| Links | `scope` (one element, `scoped-to`, inverse `scope-of`), `related`, `supersedes` |
| `diagrams` | A list of at most one entry (`maxItems: 1`): `{view: <id>}`, a view in the project's model, or `{file: <name>}`, one of the artefact's own attachments (`attachment: image`, D44) |
| `level` | An integer, `owner-only`. Eero sets it from the `scope` element's depth |
| Body fields | `overview` and `motivation` |

- **One diagram per artefact for now, but a list.** Allowing more later raises `maxItems`, which only loosens (D43). Leaving the list unlimited would have let Eero and Archway show half of a valid artefact.
- **`view:`, not `likec4:`.** An entry names a view in the project's model, whatever the binding.
- **Mermaid is deferred.** A Mermaid diagram isn't tied to the model, so Archway can't show links or findings on it, and it can drift from the model. A Mermaid block in the body is ordinary prose that the spec ignores. Adding a `mermaid` entry later only loosens.
- **Body sections are generic.** The spec has no fields per type, so the arc42 headings (Business context, Interfaces, Scenario, Notable aspects and so on) are guidance in Eero's skills and templates. They're written as free text, or as headings inside the two sections.
- **The proposal's `quality-goals` field is dropped in favour of `related`,** until there's evidence a dedicated link is needed.
- **Each keeps its own fields.** The model view holds the diagram's title, the artefact holds the explanation, and each element's responsibility stays in its own description. What the owner copies from the model, such as `level`, goes in `owner-only` fields.
- **Navigation stays in the model.** LikeC4's drill-down (`navigateTo`, scoped views) isn't mirrored by the artefacts.

**New checks:**

| Code | Level | When |
| -- | -- | -- |
| `view-not-in-model` | warning | A `view` entry names a view the model doesn't have |
| `view-kind-mismatch` | info | An `RTV` presents a view that isn't `dynamic`, or a `DPV` one that isn't `deployment`. It's a convention, so it's info |
| `view-presented-twice` | warning | Two artefacts present the same view, so two explanations of one picture may contradict each other |
| `view-without-artefact` | info | A model view no artefact presents: a working view, which is allowed |
| `link-to-retired-element` | warning | A link field points at a node whose `lifecycle` is `retired` |

What the binding checks about its own syntax isn't the spec's. For LikeC4 that's exactly one lifecycle tag, `#option` only with `#proposed`, and uids on linked elements.

**The directory.** `solution-model/` is a **shared** directory owned by Eero. `architecture-view` lives in its subdirectory, `architecture-views/`, with no type folders (rule 4), so a later kind can sit beside it without anything moving. A `component` kind wrapping elements, with instance data, is one candidate. It would reverse the proposal's rule that elements aren't artefacts, so it waits for evidence. The model's sources sit beside the kind subdirectory, in any folders, as data files with patterns that may include folders (D42). LikeC4's `.likec4/` layouts are ignored as a dot-directory. The register declares where the model's root is and which binding reads it. The exact keys are settled in the implementation.

**The register:** `context-scope`, `building-block-view`, `runtime-view` and `deployment-view` leave it, and `solution-model` comes in. None of the four registered a kind. Under D42 a project's existing directories of those names stay allowed. Sullivan's arc42 view maps §3, §5, §6 and §7 to the four types, and `init` stops creating the four directories.

**Deferred:**
- **Coverage rules,** such as which requirement types should be allocated: many requirements are unallocated only because the model has gaps.
- **IcePanel:** too big for now. The proposal's options are on file.
- **Mermaid,** as above.

**Alternatives considered:**

- **The model's grammar in the spec.** Every implementation would need LikeC4, and a change to LikeC4 would change the spec.
- **A file per element.** It would bury the model, and the model already holds each element's description.
- **The four arc42 directories, one per view type.** A LikeC4 model is one graph, and its tools expect one workspace. The split is a view over the repository, which is Sullivan's arc42 view.
- **Four kinds instead of four types.** They share fields and lifecycle.
- **Type folders under `solution-model/`.** Adding a second kind would then move every view artefact.
- **One `view` field holding one LikeC4 view.** It couldn't hold an image, and allowing more later would change the field's type.
- **Fields per type in the spec,** for the arc42 sections. A large change to definitions for one kind.
- **Every type's sections as optional fields.** About nine fields, most irrelevant to any one artefact.
- **An error when the kind of view doesn't match the type.** It's a convention: an exported sequence diagram, or a static view of a runtime, is a legitimate choice.
- **`quality-goals` with a new relationship.** The obvious name, `addresses`, has Cerberus's `addressed-by` as its inverse, with the opposite meaning.

**Where this differs from "C4 solution model for Archway":**
- the kind's name, `architecture-view`, and its folder, with no type folders;
- `diagrams` in place of `view`, with `view:` and `file:` entries;
- body sections that are generic;
- `view-kind-mismatch` as info, not error, and `view-without-artefact` as info, not warning;
- `scoped-to`, and `related` in place of `quality-goals`;
- stakeholder's `elements`;
- the model-node format, with views, defined by the spec;
- Mermaid, unchanged: still deferred.

The Workbench doc's open questions (a read-only model in the first release, manual layouts, Design or Discover, the assistant's tools) are the Workbench's.

### D46. Details settled while implementing D45 (RAT-451)

**Placeholders where the targets are only the model's.** D45 gives `elements` two targets, `element` and `deployment` (11 of Breeze's 91 links are to deployment nodes), and allows placeholders, but only a link field with one target kind could allow them. The rule now allows placeholders when the targets are one kind, or only `element`, `deployment` or both. A model placeholder is a part the model doesn't have yet, and nobody knows whether it's an element or a deployment node until it's modelled, so its graph node has `model: true` and no `kind`. `resolvable-placeholder` matches its text against model nodes' `title`. A field that names a kind beside the model's targets still may not allow placeholders.

**`any` means any kind.** It never allows a model reference, so `related` can't become a back door around the six named relationships.

**Stakeholder's `elements` targets only `element`.** An actor is an element. `architecture-view.scope` targets both, because a deployment view's scope is a deployment node (Breeze's DPV-0001 is scoped to `deployment/ashwood`).

**The register's keys.** The directory that holds the model has `model: {root, binding}`: the root relative to the directory, `.` for Breeze's layout, and the binding's name, `likec4`. Its sources are data files, `**/*.c4` and `likec4.config.json`. The project file takes the same key. A project has one model.

**No model, and a model a reader can't read.** A project with no model has no nodes, so every model reference in it is `broken-reference`. A reader that doesn't implement the project's binding says so, and checks no model reference and runs none of the view checks, rather than reporting each one broken.

**A model reference is never qualified.** One with a project ID, even this project's, is `malformed-reference`.

**Broken model references reuse the `missing` node,** `missing:element/<fqn>`, with `kind: element` and `id: <fqn>`. Edges to model nodes are in the `artefact` layer.

**The model-node format's details.** A view's kind of view is `view-kind` (`element`, `dynamic`, `deployment`), because "kind" means a class of artefact in the spec. Nodes are sorted by `node`, then `fqn`, views by `id`. `parent` is the parent's FQN, absent at the top level; `tags` is sorted and absent when empty; `option` is always present. The document has `spec-version` and `binding`. In a case, the nodes are `input.model`, a file beside the repository, and a case without one has no model.

**Where the view checks are reported.** `view-not-in-model`, `view-kind-mismatch` and `link-to-retired-element` are on the artefact. `view-presented-twice` and `view-without-artefact` concern several files or none, so they're issues of the repository's, in the graph, with a new `view` key naming the model view. A superseded architecture view presents nothing, so its replacement can present the same view without `view-presented-twice`.

**A `diagrams` entry holds exactly one of `view` and `file`.** The schema subset has no `oneOf`, so the rule is in prose on solution-model.md, and an entry with both, or neither, is `invalid-field`.

**`level`** is an integer of at least 1, the top level being 1.

**The sample repository** gains a model, in `solution-model/` with its nodes in `fixtures/sample-repo/model.json`; an architecture view, CTX-0001; and links from FR-0001, FR-0002 (a placeholder), STK-0002 and ADR-0003, which reached version 2 of their definitions by the update that added them. CI requires every kind with a definition to be in the sample, so `architecture-view` had to be.

**What the peers must change,** beyond D45's list: every reader treats a model placeholder (no kind) and the graph's `view` key; the core library and ratio-core implement the placeholder rule and `any` as above.

**What changes here** (the implementation, which follows this decision):

- [identity.md](../spec/identity.md): model references, and the reserved names.
- A page and a schema for the model-node format.
- [graph.md](../spec/graph.md) and the graph schema: model nodes and edges to them.
- [definitions.md](../spec/definitions.md): `targets` naming `element` and `deployment`.
- `relationships.yml`: the six relationships above, and `scoped-to`.
- `kinds/architecture-view/1.yml`, and `elements` in version 2 of requirement, risk, adr, acd and stakeholder, and in a new version 2 of control.
- `register.yml` and `register.md`: `solution-model`, and the four directories removed.
- `issues.yml`: the five codes.
- New fixtures:
  - resolving model references, and a broken one;
  - `disallowed-target` for a model reference;
  - placeholders;
  - each view check;
  - `link-to-retired-element`;
  - an element without a uid;
  - the graph with model nodes;
  - creating an `architecture-view`.
- The fixtures RAT-435 lists, regenerated where version 2 changed.
- The change log's 2.1 row.

**What the peers must change** (added to each peer's issue for 2.1):

- **Eero (RAT-452):**
  - the LikeC4 binding into the model-node format;
  - the lifecycle tags and uids;
  - `level`;
  - the `architecture-view` writer and skills, with the arc42 headings;
  - its register entry;
  - writing exported images through `attach`;
  - deciding whether `_index/element-links.md` is derived or a data file. It's a data file if it keeps each uid's earlier FQNs for repairing moves.
- **The core library (RAT-436):**
  - resolving model references against model nodes;
  - `targets` naming `element` and `deployment`;
  - the five checks;
  - model nodes in the graph.
- **Sullivan (RAT-436):**
  - the arc42 view maps §3, §5, §6 and §7 to `architecture-view` types;
  - `init` writes `solution-model` and stops creating the four directories;
  - stakeholder's `elements`.
- **Needs Must (RAT-437):** `elements` on requirements and ACDs, asked for when the model has the element, and left as a placeholder when it doesn't.
- **Chesterton (RAT-438):** `elements` on ADRs, including an option's element tagged `#option`.
- **Whiskey Tango (RAT-439):** `elements` on risks.
- **Cerberus (RAT-440):** `control@2`, with `elements`. A control with a response should say where it's implemented, once coverage rules exist.
- **The Workbench (RAT-441):**
  - ratio-core takes model providers, and resolves, checks and graphs model nodes;
  - the LikeC4 binding package, shared with Eero;
  - Archway's element pages, the `elements` picker and the view renderer, as "C4 solution model in the Workbench" plans them;
  - the MCP tools.

## 2026-12-21

### Eero's uid history is a data file of `solution-model/` (RAT-466)

Repairing a link to an element that moved needs the references its uid has had before (D45). Eero keeps them in `uid-history.yml`, and the register now lists it, so other plugins know what it is and that no tool deletes it. This only loosens the register.

**It sits in the model's root folder** (`model.root`), beside the sources it describes, rather than always at the directory's top. The two are the same while `root` is `.`, as in the default register and every project so far. A project that moves the root gives its own `data-files` patterns, for the history as for `likec4.config.json`.

**Eero must** re-vendor once a version with this is released, and drop the note in its CLAUDE.md that the file isn't registered.

## 2026-12-22

### An architecture view has a `source` (RAT-478)

A writer answers a request by creating the artefact with the request's `raised-for` records in its `source`, then marking the request completed. `architecture-view@1` had no `source`, so an architecture view couldn't answer a request in one step: Eero cited the records in `related` and completed the request separately.

**Version 2 of the definition adds an optional `source` field,** a string, like the other kinds'. It only loosens, so it needs no `migration`, and the next write reaches it. Two other options were considered: having the library cite the records in `related` for a kind with no `source`, which would change the core library and turn the records into typed links; and keeping the two steps, written into `requests.md`. Both leave `architecture-view` the only kind that can't answer a request the usual way.

The sample repository's architecture view is migrated to version 2, as its other artefacts are.

**Eero must** re-vendor once a version with this is released, write `source` when it answers a request, and drop the workaround from its `/eero:view` skill and CLAUDE.md. **The core library** needs no change: it writes `source` for any kind that has one.

### Every kind declares `source` (RAT-309)

`requests.md` said the artefact a handler creates cites the request's `raised-for` records, but not where. Every writer puts them in `source`, and after RAT-478 `control` was the only kind without one, so a control couldn't answer a request in one step.

**Every kind declares `source`,** where a writer cites a request's records. **Version 3 of `control`** adds it, optional, so it only loosens, and the sample's control is migrated to it. Nobody requests a control yet, so Cerberus needn't write the field until someone does. `requests.md` now names the field, `definitions.md` states the rule, and CI checks that each kind's newest definition declares `source` as text. The rule is for the definitions in `kinds/`, not a check a reader makes, so it has no issue code.

Two other options were considered: marking in the register which kinds can be requested, and letting a definition name the field that cites a request's records. Both add machinery, and the first refuses a request for a control by design.

**Cerberus,** which owns `control`, approves the new version. It must re-vendor once a version with this is released. **The core library** needs no change.

### D47. Business workflows as runtime views, owned by Robinson (RAT-500)

**Where this comes from.** The Workbench's "Workflow runtime views in the Ratio spec" (22 December 2026) proposed BPMN 2.0 workflows as a second kind of runtime view, with their steps as model nodes that artefacts can link to. Two prototype workflows from a client engagement, Opportunity and Initialize Project, were drawn with coloured badges for the requirements, risks and controls on each step. The badges were the links, held in the wrong place. This decision takes the proposal into the spec, as changed in review: workflows get their own plugin and directory, and a workflow view's scope comes from its lanes. **Where the two documents differ, this decision wins.**

It adds to D45, which has runtime views as dynamic views only, and changes D45's "Eero owns the model": Eero owns the C4 model, and Robinson owns the workflows.

**BPMN 2.0 is the notation for business workflows.** LikeC4 dynamic views stay the notation for technical interactions. Both are runtime views, arc42 §6:

- **arc42 puts BPMN in §6.** Its guidance for runtime views names BPMN and EPCs beside sequence and activity diagrams, and takes scenarios from important use cases and features, not only technical interactions.
- **A workflow isn't a cross-cutting concept (§8).** A concept is a rule or solution idea that applies across many building blocks. A workflow is one path through some of them. Spanning several systems makes it a large scenario, not a cross-cutting one.
- **A process pattern is a concept,** such as how approvals and delegation work everywhere. It belongs in §8, as prose citing the steps where it applies, once Sullivan's concept kind exists (RAT-190).
- **`architecture-view` keeps its four types.** A view's kind already separates business from technical: an `RTV` presents a `dynamic` view or a `workflow` view.

**Robinson, a new plugin, owns the workflows.** BPMN is a different expertise from LikeC4, and a different audience: business analysts as much as architects.

- **`workflows/` is Robinson's directory,** at the top level beside `solution-model/`. It declares `model` with the `bpmn` binding, holds the BPMN files as its data files, and has no kinds. `principles-concepts/` already has an owner and no kinds.
- **Not inside `solution-model/`.** Ownership is by kind, data files sit with their owner, and only Eero writes the model's sources there.
- **Eero keeps owning `architecture-view`.** Every runtime view stays in `solution-model/architecture-views/`, whichever diagram it presents. Robinson writes the views that present workflows, as a writer that isn't the kind's owner, which provenance already records (`writer`). It leaves `level`, which is `owner-only`, to Eero.
- **Robinson reads Eero's files and never writes them:** the C4 elements its lanes point at, and `uid-history.yml` to repair a lane whose element moved.

**The project still has one model, read from several directories.** The model is read from every directory whose entry has `model`, each with its own binding: `solution-model/` with `likec4`, `workflows/` with `bpmn`. Each binding gives its own model-node document, and a reader combines them.

- **A binding names a directory once.** Two directories with the same binding are an error in the project file.
- **A reader that implements only some of the bindings** resolves and checks the references to the nodes it can read. References to a binding it can't read are left unchecked, not reported broken, and their checks don't run. This extends D46's rule for a model a reader can't read to each binding.
- **A project with no directory declaring a binding** has no nodes of that binding, so its references are broken, as D46 has it for a project with no model.

**Data files gain two rules,** in `repository.md`:

- **A data file may sit in a directory whose owner owns no kind there.**
- **A writer that keeps the owner's published rules for a data file may write it,** as a writer that isn't a kind's owner may write its artefacts. For workflows the rules are Robinson's, published with its binding and tested by its fixtures: every existing id is kept, a new id is usable, each lane's `ratio:element` is kept, and the file passes the binding's checks before it's saved. This is how the Workbench edits workflows, with bpmn-js.

**Workflow nodes in the model-node format.** `node` gains `workflow`:

- **The workflow itself is a node,** with the id of the file's `definitions` element as its `fqn`. Renaming or moving the file changes nothing.
- **A step is a node** with `fqn` `<workflow id>.<step id>`. BPMN ids are unique within a file, so sub-processes add no levels, and moving a step into a sub-process or another lane keeps its reference. Its `parent` is the workflow.
- **Named activities, events and gateways are steps.** A business rule often belongs to a decision, such as "Linked to an Opportunity?". One with no name isn't a node, because a node needs a `title`.
- **Pools, lanes and message flows aren't nodes.** They stand for things the C4 model already holds.
- **`c4-kind` is required only of elements and deployment nodes.** A workflow node has `workflow-kind` instead, the binding's name for the BPMN element (`process`, `task`, `user-task`, `sub-process`, `event`, `gateway` and so on), and `elements`, the C4 elements of the lanes and pools it sits in, outermost first.
- **No `uid`.** The BPMN id does that job, and the graph keys a node without one by `workflow:<fqn>`. A writer must therefore keep every existing id when it changes or regenerates a workflow.
- **No `lifecycle`, and `option` is always `false`,** for now (deferred below).
- **A file holds one workflow and one diagram,** so a workflow is also a view: `view-kind` gains `workflow`, and the view's `id` is the workflow's.

A small binding read both prototypes: 46 nodes for Opportunity and 37 for Initialize Project, counting each workflow. Every reference was unique and fitted the existing pattern. Six unnamed gateways were left out.

**Model references gain `workflow/<fqn>`.** `workflow` is reserved, like `element` and `deployment`, so no kind may take the name. A reference that resolves to no node is `broken-reference`, and its graph node is `missing:workflow/<fqn>`, as D46 has for elements.

**Lanes point at the C4 model.** A lane or pool names the element it stands for in one attribute in Ratio's namespace, which Robinson's format names:

```xml
<bpmn:lane id="Lane_Pro" name="Procore" ratio:element="element/procore">
```

- **BPMN allows it.** A file may carry attributes from another namespace, and tools that don't know them ignore them. Both prototypes still pass the BPMN 2.0 schema and lint with it, and bpmn.io's library keeps it when it saves.
- **The outer lane is the system, an inner lane the performer.** "Approve request" carries `element/dynamics` and `element/delegate`. A lane with no attribute adds nothing.
- **It's a property of the step, not an edge,** like `parent`. Which workflows involve a system is a query over the steps' `elements`.

**Artefacts link to steps through `elements`.** The five kinds that link to the model's structure, `requirement`, `risk`, `control`, `adr` and `acd`, add `workflow` to the field's `targets`. The relationships read correctly for a step: a requirement is `allocated-to` it, a risk `materialises-in` it, a control is `implemented-by` it, an ADR `affects` it, and an ACD `concerns` it. Each kind gets a new version that only loosens. `stakeholder` doesn't change: a stakeholder is represented by an actor, not a step. Artefacts hold the links, and a BPMN file never names an artefact.

**Placeholders:** a field whose targets are only the model's, now `element`, `deployment`, `workflow` or any of them, may allow placeholders. D46's rule otherwise stands.

**Architecture views.**

- **An `RTV` expects a `dynamic` or a `workflow` view.** `view-kind-mismatch` is unchanged otherwise.
- **A workflow view's `scope` is derived, not chosen:** the nearest element that contains every element the workflow's lanes and pools point at. When there's none, as for Opportunity, which crosses Microsoft Dynamics and Procore, the view has no scope. Choosing where the workflow starts would put a false claim in the graph.
- **`architecture-view@3` drops `scope` from `expected`.** A definition can't expect a field of some views and not others, so Eero's check script asks for a scope on views of the C4 model instead. It only loosens, so no view is migrated.
- **Robinson keeps the scope right.** It sets it when it writes the view, and its check script reports a scope that no longer matches the lanes, fixing it with `--fix`. A writer that changes a workflow's lanes updates its view's scope too. `level` follows when Eero next runs.

**New checks:**

| Code | Level | When | Reported |
| -- | -- | -- | -- |
| `workflow-element-not-in-model` | warning | A lane or pool points at an element the C4 model doesn't have | In the graph's issues, with the workflow's `fqn` and the reference |
| `duplicate-view-id` | error | Two views in the combined model have the same `id`, such as a workflow and a LikeC4 view. Only a reader that combines the bindings can see it | In the graph's issues, with the `view` |

`broken-reference`, `view-not-in-model`, `view-presented-twice` and `view-without-artefact` apply unchanged. `link-to-retired-element` can't fire for a step, which has no `lifecycle`.

**What the binding checks about its own syntax isn't the spec's.** For BPMN that's Robinson's: the file is valid BPMN 2.0 and passes bpmnlint's recommended rules; ids are usable (no `.`, which would read as another level, and no leading `_`, which a name in a reference can't have; ASCII only, as an FQN requires); two files' `definitions` don't share an id; and a file holds one process diagram.

**Versioning.** Everything here adds or loosens, so it's a minor version, 2.3 if nothing else goes first, and no artefact needs migrating. A reader of 2.2 reports `workflow/` references as `disallowed-target`, so the peers should re-vendor together.

**Deferred:**
- **Lifecycle for workflows,** such as current and target versions of one workflow, or one an ADR weighs as an option.
- **Navigation between workflows,** through BPMN's call activities.
- **Executable workflows,** such as CNCF Serverless Workflow. Where a system runs one, its definition is the source of truth and could be a further binding with the same `workflow/` references. Not as a notation for documentation: it has no standard diagram, and its tasks are calls to endpoints rather than C4 elements.
- **Data models,** such as LinkML: a cross-cutting concept (§8), whose classes and slots artefacts might link to through another binding. A separate decision, which should reuse this one's rules for combining bindings.

**Alternatives considered:**
- **Workflows as cross-cutting concepts (§8).** arc42 puts them in §6, a concept needs a kind of its own, and requirements would still need links to steps.
- **A `workflow` kind of artefact.** `architecture-view` already holds the explanation, status and author. A second kind would split runtime views in two.
- **Eero owning BPMN beside LikeC4.** A different expertise and audience. It would have kept one model directory, with `more-bindings: [bpmn]` on its `model`.
- **Robinson owning the `RTV`s that present a workflow.** Ownership is by kind. Owning by type, or by the diagram a view presents, would be new, and a view's owner would change whenever its diagram did.
- **Workflows in `solution-model/workflows/`.** Only Eero writes there, and data files sit with their owner.
- **A separate file mapping lanes to elements.** It leaves the BPMN untouched, but can drift from it.
- **A `steps` field beside `elements`.** The relationships mean the same thing, and one field keeps five kinds simple. The cost is that a step isn't strictly an element.
- **Activities only, not events and gateways.** Business rules often belong to a decision.
- **Links from the BPMN file to artefacts.** The same link would be in two places, and the model holds no links today.
- **Attaching the BPMN file to the view.** The field takes images only, and an attached file's steps couldn't be linked to.
- **Scoping a workflow view to where it starts,** or to the workflow itself. The first is arbitrary; the second repeats `diagrams` and gives `level` nothing to measure.

**What the peers must change:**
- **Robinson (new):** the `workflows/` directory, the BPMN binding and its checks, the published rules for writing a workflow with fixtures that test a writer against them, a skill that writes and changes workflows from a conversation or an existing diagram keeping ids stable, the automatic layout, the runtime views that present workflows with their derived scope, and repairing lane links from Eero's `uid-history.yml`.
- **Eero:** `architecture-view@3`; asking for a scope only on views of the C4 model; setting `level` on views Robinson writes.
- **Needs Must, Whiskey Tango, Cerberus, Chesterton:** the new versions of their kinds, and offering steps as well as elements when linking.
- **Sullivan:** the register's `workflows` directory, created by `init` when Robinson is installed; the core library reads the model from several directories, combines bindings, skips references to a binding it can't read, and runs the two new checks. The arc42 view doesn't change: workflows are §6.
- **The Workbench:** the same in ratio-core, and its own BPMN binding; viewing and editing workflows with bpmn-js as Robinson's writer; linked artefacts on each step, a "Link artefact" action, and a warning before deleting a linked step.

**What changes here** (the implementation, which follows this decision):
- [solution-model.md](../spec/solution-model.md): bindings and where the model is, workflow nodes, the scope rule, the checks.
- `schemas/model.schema.json`: `workflow` nodes, `workflow-kind`, `elements`, and the `workflow` view kind.
- [identity.md](../spec/identity.md): `workflow/<fqn>` and the reserved name.
- [repository.md](../spec/repository.md): the two data-file rules.
- [definitions.md](../spec/definitions.md): placeholders for the model's three node types.
- [graph.md](../spec/graph.md) and the graph schema: workflow nodes and their `missing` form.
- `register.yml` and `register.md`: `workflows`, owned by Robinson.
- `kinds/architecture-view/3.yml`, and new versions of requirement, risk, control, adr and acd.
- `issues.yml`: the two codes.
- Fixtures: a workflow in the sample repository, and cases for a resolved step, a broken step, a lane pointing outside the model, a shared view id, and a reader that can't read one binding.

**Settled while implementing it** (RAT-500):
- **Two directories with the same binding** are `invalid-project-file`, a rule the schema can't check.
- **The workflow's own node** has `workflow-kind` `process` and no `elements`: only a step sits in lanes.
- **`workflow-element-not-in-model`** is reported once per workflow and reference. The graph's issues gain `fqn` and `reference` for it.
- **While two views share an id,** a `view` entry naming it presents each of them, so neither is `view-without-artefact`.
- **Version numbers:** `requirement@3`, `risk@3`, `adr@3`, `acd@3`, `control@4` and `architecture-view@3`.
- **A case gives one model document per binding,** as a list in `input.model`, and `input.unreadable-bindings` stands for a reader that doesn't implement a binding. A runner gives it none of their nodes.
- **What a graph holds for a binding a reader can't read** stays with RAT-456, as for a whole model.

## 2026-12-24

### D48. Writing the C4 model: Eero's published rules (RAT-550)

**Where this comes from.** The Workbench's plan for C4 diagrams, Phase 2 (23 December 2026), lets a person edit the C4 model directly in Archway's panels. That makes the Workbench a writer of Eero's data files that isn't their owner, which `repository.md` allows only under rules the owner publishes, with fixtures that test a writer against them. Eero published none. The rules here are the ones Eero's `/eero:model` skill and its uid edit already keep, and the Workbench's `@ratioworks/likec4` follows (RAT-549).

**Eero's rules for writing the C4 model are in the spec, as "Writing the C4 model"** in [solution-model.md](../spec/solution-model.md#writing-the-c4-model): every uid is kept, never changed or copied; a node with a uid keeps its reference, so only Eero renames one, once `uid-history.yml` records the old name; a uid only when an artefact first links to a node, through the uid edit; one lifecycle tag on every node the change adds or changes, and `#option` only with `#proposed`; only the model's `.c4` files, outside `.likec4/`; and the model reads after the change. What a change removes is reported, for the writer to match against links. The uid edit, `ensure-uid`, is defined as Eero makes it, down to where the block goes.

- **The codes are Eero's,** as the binding's are, and aren't in `issues.yml`. `lifecycle-tag` and `option-not-proposed` are warnings when the binding reads a model and errors on a change that brings them, and `issues.yml` gives a code one level.
- **The writer fixtures are in the spec,** in `fixtures/model-writer/`, as each case's `model.c4` is: the spec's CI checks they're well-formed, and Eero and the Workbench run them. Each has a `writer.yml`, not a `case.yml`, so a core's runner never finds one, and neither the core library nor the Workbench's core changes.
- **Two operations:** `check-write`, a change from `before/` to `after/` as a writer or as the owner, and `ensure-uid`, whose files after are compared byte for byte. The Workbench's own edits (`set-element`, `add-element` and the rest) aren't fixtures: how they lay out new text is the Workbench's.
- **Issues match as found,** each expected one found and each found one expected, so LikeC4 may report `model-invalid` once for each error in the text.

**Considered:**
- **The fixtures in Eero's repository,** as "Writing a workflow" says of Robinson's. One place for both writers to pin is simpler, and the spec already holds LikeC4 sources in its cases.
- **A `case.yml` for each,** with a key that tells a core's runner to skip it. The core library and the Workbench's runner would both have changed, and every Python plugin re-vendored, for cases none of them runs.
- **The codes in `issues.yml`.** One code can't be a warning in one place and an error in another, and the binding's codes have never been there.
- **Checking a uid's first link.** It needs the artefacts, not the model's files, so it's a rule for the writer with no code.

**What the peers must change:**
- **Eero:** check a change against the rules (`binding/check-model-write.mjs`), give uids in the order the nodes are named, and run the writer fixtures.
- **The Workbench:** run the writer fixtures against `@ratioworks/likec4`, and extend its uid rules and its uid edit to deployment nodes.
- **The other peers:** nothing. The fixtures reach them at their next re-vendor, and no runner of theirs reads them.

### D49. Writing a workflow: Robinson's published rules (RAT-515)

**Where this comes from.** D47 let a writer that keeps Robinson's published rules write business workflows, "published with its binding and tested by its fixtures". Robinson has published neither yet, and the Workbench now edits workflows (its BPMN workflows plan, Phase 2, December 2026), keeping the rules D47 names through `@ratioworks/bpmn` and testing them with its own cases.

**Robinson's rules for writing a workflow are in the spec,** in "Writing a workflow" in [solution-model.md](../spec/solution-model.md#writing-a-workflow), as Eero's are (D48): every existing id kept, the workflow's own too; a new id usable; each lane's and pool's `ratio:element` kept unless the person chose another; the binding's checks and bpmnlint's recommended rules passed; only the problems a change brings counted; and the steps a change removes reported.

- **The writer fixtures are in the spec,** in `fixtures/workflow-writer/`, 19 cases, each a `writer.yml`, not a `case.yml`, with the file before and after. The spec's CI checks they're well-formed and cover every code; Robinson and the Workbench run them.
- **One operation, `check-write`.** The Workbench's own edits (renaming a step, changing its type, choosing a lane's element) aren't fixtures, as D48 left out its edits to the C4 model: how a writer makes a change is its own. Several cases are the files those edits give, checked, so they show a step keeps its id through a change of type.
- **The codes are Robinson's,** in a table on the page, not in `issues.yml`. `lint` has its rule's level, error or warning, as bpmnlint gives it; the codes `issues.yml` holds have one level each.
- **bpmnlint's recommended rules, as bpmnlint 12 has them.** A later version may add a rule, and the cases change with it.

**Considered:**
- **The fixtures in Robinson's repository,** as D47 said. D48 put Eero's in the spec, so that both writers pin one place, and the same holds for Robinson's. D47's "published with its binding" now means here.
- **The Workbench's edits as fixtures,** each an edit and the file it gives. A peer that edits workflows differently would have to implement the Workbench's operations to pass them.

**What the peers must change:**
- **Robinson:** check a change against the rules, and run the writer fixtures, when it has a binding.
- **The Workbench:** run `fixtures/workflow-writer/` from the pin, in place of its own copies, once the pin has them.
- **The other peers:** nothing.

## Open

Each has an issue in Linear (P-RAT-14).

None. Every topic from the reconciliation is settled (D11–D37). The work that follows is tracked under the two milestones in P-RAT-14, and in each peer's project.
