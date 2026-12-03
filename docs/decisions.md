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

## Open

Each has an issue in Linear (P-RAT-14).

- **Type definitions: links.** Link fields declared as a map (`rel`, `inverse`, target kinds), and a core vocabulary in `relationships.yml`. Back-links (Needs Must's `children`). Links that aren't references to artefacts: Needs Must's free-text `stakeholders`, and Cerberus's catalogue IDs in `derived-from`. Requests as an overlay of transient edges.
- **Type definitions: field roles.** What's left of the roles after D11 (the title field) and D12 (the lifecycle field): `priority` and `person`, and whether views need roles at all, or can group by any field.
- **Derived values.** The three operations, and whether Whiskey Tango keeps storing `band` (and the review date computed from it) or the index computes them.
- **Display hints.** These are proposed for a Workbench view config, not the type definitions.
- **The index cache.** `.ratio-index/graph.json` in the repo, versus a tool cache outside it.
- **Fixtures.** Aligning the Workbench's `fixtures/sample-repo` with this spec's fixtures. It currently names kinds the register doesn't have (`debt`, `dr-plan`).
- **Version skew.** What a writer does with an artefact written against a newer definition than it knows. The proposal is: read it, don't write it.
- **The writer operations.** Create, update, transition, link, unlink and validate: their meaning, and their fixtures.
- **Migrating from Sullivan**, and what it means for the peers: updating paths that cite `sullivan/spec/`, where fixtures come from, Cerberus's `kind`, and the Workbench architecture doc pointing here instead of at the proposal.
