# Loosening Ratio’s required fields

Dec 17, 2026 · @Brett Gullan

The goal fits the spec with a small, targeted change: shrink `required` to what keeps the repository and graph sound, move the rest into stage-aware *expected* fields reported as warnings, and block only on a few named transitions. Today the spec does the opposite: it is strict at capture, when little is known, and enforces nothing at approval, when it matters.

## What the spec enforces today

Every kind’s `required` list is checked as `missing-field`, an error, and `create` refuses on it. Body fields are already soft: a required body field only needs its section, which may be empty. The hard part is front matter, and much of it is unknowable at capture.

| Kind | Required front-matter fields | Often unknown at capture | Of those, `manual-review` |
| --- | --- | --- | --- |
| requirement | title, type, status, author, owner, priority, source, verification-method | owner, priority, verification-method | owner, priority, author, status |
| risk | title, category, status, author, owner, source, treatment, likelihood, impact, plus a recorded scheme | owner, treatment, likelihood, impact | owner, treatment, author, status |
| adr | title, status, author, owner, source | owner | owner, author, status |
| acd | title, type, status, author, owner, source | owner | owner, author |
| goal | title, source, status | none | status |
| quality-goal | title, quality, priority, source, status | priority | priority, status |
| stakeholder | role, topic, influence, source, status | influence | influence, status |
| control | title, domain, catalogue, applicability, applies-because, status, implementation-status | none: Cerberus generates it | status |

Source: `kinds/*/1.yml` in the specification repo at v2.0 (plus RAT-297 fixtures). I couldn’t read RAT-432: this session’s Linear connector has no tool to read issues, so the doc works from the code and your message.

## Where the strictness bites

Five things make capture hard, and one thing makes approval unchecked.

1. **`create` refuses an incomplete artefact.** ratio-core’s `create` (`write/operations.ts`) refuses on any missing required field. An agent capturing a risk mentioned in a workshop must invent a likelihood, impact and treatment, or not record it.
2. **`TBC` is a workaround, and only half works.** The spec tells writers to put `TBC` in owner and author when unknown. That works for text, but not for enums: priority, verification-method, treatment, likelihood and influence have no `TBC` value. And a check can’t tell `TBC` from a real answer, so it hides the gap it stands for.
3. **Required and `manual-review` together force a person to confirm a guess.** A required `manual-review` field needs `confirmed-by` on create. So capturing a requirement means a person confirming its priority and owner at the moment nobody knows them.
4. **`update`’s rule is stricter on paper than in code.** The spec says the result of an update must be valid. ratio-core only refuses when the update itself removes a required field. Read literally, the spec stops anyone repairing a hand-written, incomplete artefact one field at a time.
5. **Every incomplete artefact is an error.** In `check` and the graph, a draft with no priority reads the same as a malformed ID. That’s noise an agent has to filter before it can find real problems.
6. **Nothing gates a stage change.** `transitions[].requires` exists in the definition format, but no kind uses it. Requirement, risk and ACD declare no transitions at all, so a requirement can move from draft to approved with an empty statement.

So the spec is strict where you want it loose (capture) and loose where you may want it strict (approval). Fixing the first doesn’t need new machinery. Fixing the second uses machinery that’s already there.

## The proposed model: structure, completeness and gates

Split today’s single `required` into three levels, each with its own job and severity. The ideal schema stays where it is, in `fields` and each kind’s `description`, as the target agents work towards.

| Level | What it protects | Severity | When it blocks | Example (requirement) |
| --- | --- | --- | --- | --- |
| Structure | The repository, IDs, paths and the graph | error | Every write | id, uid, project-id, kind, title, type (it picks the ID code and folder), a declared status, well-formed references, values that match their schema when present |
| Completeness | How close an artefact is to the ideal for its stage | warning or info | Never | proposed: statement, source. active: owner, priority, verification-method, acceptance criteria. done: verified-by |
| Gates | Moves that other people or plugins rely on | error, on `transition` only | Only the named move | draft or proposed to approved: statement not empty, priority and owner confirmed |

- **Structure stays strict** because “making sense of the chaos” needs a sound skeleton. An agent can repair a missing priority; it can’t easily repair two files with one ID.
- **Completeness is graded by lifecycle category**, not by status. Every kind already maps statuses to `proposed`, `active`, `done` and `retired`, so one rule set covers all kinds. An artefact is checked against what’s expected for its current category and those before it.
- **Completeness findings are the agents’ to-do list.** They feed skills that ask the user for the missing pieces, and views that show readiness (for example, “7 of 9 expected fields”). They never refuse a write.
- **Gates start almost empty.** Add one only when a real project shows the move was problematic without it. That’s how “problematic” gets discovered rather than guessed.
- **Absent means unknown.** `null` already means absent, so drop `TBC`. A gap an agent can see is better than a sentinel that reads as an answer.

## Concrete changes

All of these are additive or loosening, so no existing artefact becomes invalid and no migration steps are needed.

**Specification (a 2.1 release)**

1. **Shrink `required`** in each definition to the structural floor: the title field, the type field where the kind has types, and the lifecycle field. Release each as version 2 of its kind. Leave `control` alone: Cerberus generates it whole.
2. **Add an `expected` key** to the definition format, keyed by lifecycle category: `expected: {proposed: [statement, source], active: [owner, priority, verification-method, acceptance-criteria]}`. Add it to the meta-schema and to the `undeclared-field-reference` rule.
3. **Add an issue code, `expected-field`, at level warning**, for an expected field that’s absent or whose body section is empty. Keep `missing-field` as an error for the smaller `required` list. `issues.yml` gives each code one level, so a new code is cleaner than making `missing-field`’s level depend on the stage.
4. **Define “present” for gates and expectations:** a body section holding only its `empty-text` (`_None._`) doesn’t count. Today `requires` only checks presence, so an empty `## Outcome` would pass a gate.
5. **Make gates mean confirmed.** Let a transition’s `requires` name a `manual-review` field, meaning it has a confirmed value. That keeps “humans decide” at the gate rather than at capture.
6. **Say what `update` checks:** only that the fields it changes are valid, and that it doesn’t remove a required field. That matches ratio-core and allows repair one field at a time.
7. **Retire `TBC`** from the common-fields table, `requests.md` and the requirement and ACD descriptions. Writers leave unknown fields out.
8. **Add fixtures** for `expected-field`, for an empty body section failing a gate, and for create succeeding with only the structural floor.

**ratio-core and the Workbench**

- `create` refuses only on the new `required` list. `check` reports `expected-field` warnings, and the MCP tools return them so skills can ask for the gaps.
- Show readiness per artefact (expected fields present for its category) instead of red errors.

## What should not change

The loosening belongs in field completeness only. These rules are what let agents reason over a messy repository at all, so they stay errors.

- **Identity and references:** `id`, `uid`, `project-id`, `kind`, qualified references, `duplicate-id`, `ambiguous-reference`, `disallowed-target`, and `cycle` on acyclic links.
- **Shape when a value is present:** `invalid-field` stays an error. A wrong value is worse than no value, because it looks like an answer.
- **Declared statuses** (`undeclared-status`), and `transition` as the only way to change the lifecycle field.
- **Owner-only fields and moves**, and derived values never taken from a payload.
- **The tolerant parts already in place:** `broken-reference`, `undeclared-field` and `stored-value-mismatch` are already warnings, and placeholders (`-pending`) already let a link point at something that doesn’t exist yet. They are the pattern the rest should follow.

## Decisions for Brett

Each has a recommendation. The first three shape the spec change; the rest can follow.

1. **How low is the floor?** Recommended: title, type (where the kind has types) and status. Alternative: allow an untitled capture, with the title expected rather than required. That would need a generated top heading and slug.
2. **Retire `TBC`, or keep it as a recognised “unknown”?** Recommended: retire it, since `null` already means absent and checks can see an absent field. Keep it only if people need to record “asked, nobody knows yet” as different from “not asked”.
3. **Where do gates live?** Recommended: a small default set in each definition, with a project-level file able to add gates later. Definitions are versioned and global, so tuning “problematic” through them means a new definition version each time.
4. **Can a person override a gate?** Recommended: yes, with a recorded reason in the change log. That matches “only block when problematic” while gates are still being learned.
5. **Can an agent write an unconfirmed `manual-review` value at capture?** Recommended: yes, as a proposal marked unconfirmed, confirmed at the gate. This changes writer contract rule 7, so it touches principle 6 (“humans decide”) and needs your call.
6. **Expected by lifecycle category or by status?** Recommended: by category, since all kinds share the four categories. Status-level expectations can be added later where a kind needs them.
7. **Which gates to start with?** Recommended: at most one per kind, such as requirement to approved, ADR to accepted (outcome and decision-makers) and risk to accepted (owner, treatment and rating). Or start with none and add from real use.
