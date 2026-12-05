# Serialisation

An artefact is a Markdown file with YAML front matter. Python writers use PyYAML (YAML 1.1) and TypeScript writers use eemeli's `yaml` (YAML 1.2), and they write the same files. This page says what every writer must do so that they agree, at three levels:

1. **Every file, always:** front matter that parses the same under both.
2. **On update:** everything not being changed stays byte for byte as it was.
3. **On create:** one canonical form.

The fixtures pin these down: `serialise/` (a payload and a definition, giving the bytes of a new file) and `update/` (a file and a change, giving the bytes after it).

## The file

```markdown
---
provenance:
  plugin: needs v0.2.0
  definition: requirement@1
id: FR-0042
uid: 3f0e9a54-6c1d-4b7e-8a25-91d4c7e0b362
project-id: 7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13
kind: requirement
created: '2026-12-03'
title: Approve purchase requisition
type: functional
---

# FR-0042 — Approve purchase requisition

## Description

A buyer submits a purchase requisition for approval…
```

- **The front matter** sits between a `---` line at the very start of the file and the next `---` line. It's a YAML mapping.
- **The body** is everything after it: the top heading, then the body fields and any free text ([body fields](#body-fields)).

## Level 1: parse the same in YAML 1.1 and 1.2

**Front matter must parse to the same values under YAML 1.1 and YAML 1.2.** A writer quotes any string that one of them would read as something else:

- dates and times (`'2026-12-03'`);
- `yes`, `no`, `on`, `off`, `y`, `n` and their capitalised forms;
- strings that look like numbers (`'1.0'`, `'0042'`, `'1e3'`);
- `null`, `~` and an empty value, when the string is meant.

**`null` means absent.** A reader treats a key whose value is `null` exactly like a missing key.

**Dates** in the front matter (`created`, `updated`, and any date field) are quoted ISO 8601 dates, `'YYYY-MM-DD'`, not datetimes.

## Level 2: on update, change only what's changing

**An update must leave every byte it isn't changing as it was**: comments, blank lines, key order, quoting style, flow lists, line endings, keys the writer doesn't recognise, and anything a person wrote.

- **Python makes targeted text edits.** It never loads the front matter and dumps it back whole.
- **TypeScript edits through the `yaml` Document API**, which keeps comments and formatting.
- **A changed value** keeps its key's place. A new key goes where the canonical order would put it, among the keys that are there. A key set to `null` is removed, with its line.
- **Keys the definition doesn't declare** are kept where they are. A check reports them as warnings, never errors.
- **Body fields** are updated the same way: only the section being changed is rewritten ([body fields](#body-fields)).

## Level 3: on create, the canonical form

A new file **should** be written in this form, PyYAML's own style:

- **Block style**, with a 2-space indent. List items aren't indented under their key:

  ```yaml
  stakeholders:
  - stakeholder/STK-0001
  - stakeholder/STK-0002
  ```
- **Single quotes** where quoting is needed, and no quotes otherwise.
- **No line folding:** a long string stays on one line, however long.
- **UTF-8, LF line endings,** and a trailing newline.
- **One blank line** after the closing `---`, then the top heading.
- **Keys in order:** `provenance`, the identity fields (`id`, `uid`, `project-id`, `derived-from`), `kind`, `created`, `updated`, `updated-by`, `schemes`, then the kind's fields in the order its definition declares them, then the fields its assessments add, in the order [assessment-schemes.md](assessment-schemes.md#what-an-artefact-holds) gives. Keys the writer doesn't recognise keep their place.
- **Empty optional fields are left out,** unless the kind's definition says otherwise.

Byte-identical output isn't required beyond the `serialise/` fixtures: a writer that differs elsewhere still conforms, as long as it parses the same (level 1).

## The top heading

The first line of the body is the top heading:

```markdown
# FR-0042 — Approve purchase requisition
```

- **On create**, it's `# <id> — <title>`, with an em dash (U+2014) between spaces. The title is the value of the kind's title field (`title`, unless the definition names another).
- **It's presentation, never a field.** Readers ignore it.
- **When the title changes**, a writer rewrites the heading only if it still matches what it would have generated from the old title. A heading a person has changed stays as they left it.

## Body fields

A kind's definition may declare fields held in the body, each under a level-2 heading (`body: Description`). [definitions.md](definitions.md#body-fields) says how they're declared. Here is how they're read and written:

- **Where:** a level-2 heading whose text matches exactly. The field's value is the Markdown from that heading up to the next level-1 or level-2 heading, trimmed. Lower-level headings inside belong to the field.
- **The value is always a Markdown string.**
- **Empty:** an empty section is an empty value. A definition may also declare a placeholder that reads as empty, such as `_None._`.
- **Updating** a body field replaces only that section's text. Every other byte of the body stays the same.
- **On create**, body fields are written in the order the definition declares them, each as `## <heading>`, a blank line, the value, and a blank line.
- **Headings the definition doesn't declare**, and any text before the first heading after the top heading, are free text. They're kept, and never validated or edited by any operation.
- **A kind that declares no body fields** has one implicit body field: the whole body except the top heading.
- **The change log**, `## Change log`, isn't a body field. Its rows are written by the writer operations ([writer-operations.md](writer-operations.md)).
