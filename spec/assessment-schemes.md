# Assessment schemes

An **assessment scheme** is versioned data that says how an artefact is assessed: its scales, its factors, its stages, and how they combine into an output. Schemes are pluggable: a kind says what an assessment requires ([definitions.md](definitions.md#assessments)), and each project chooses the scheme it uses. Risk is the first use. Maturity, criticality, technical debt, vendor scoring, requirement priority and sizing can use the same model.

## An example

From the spec's library, `schemes/generic-5x5/1.yml` (abridged). The library file holds it in full, and the `schemes/` fixtures hold the same file:

```yaml
scheme: generic-5x5
version: 1
label: Generic 5×5 risk matrix
description: >-
  A five-by-five likelihood and impact matrix, banded by their product, with
  an optional residual stage. A neutral example, not any organisation's
  policy: set its bands and intervals to your own appetite before you use it.

scales:
  five:
    levels:
    - {value: 1, label: Rare,           measure: [0, 0.05]}
    - {value: 2, label: Unlikely,       measure: [0.05, 0.25]}
    - {value: 3, label: Possible,       measure: [0.25, 0.5]}
    - {value: 4, label: Likely,         measure: [0.5, 0.8]}
    - {value: 5, label: Almost certain, measure: [0.8, 1]}
  impact-5:
    levels: […]
  rating:
    levels:
    - {value: low,     label: Low,     tier: 1, guidance: Accept and monitor}
    - {value: medium,  label: Medium,  tier: 2, guidance: Manage within the project}
    - {value: high,    label: High,    tier: 4, guidance: Escalate to the steering group}
    - {value: extreme, label: Extreme, tier: 5, guidance: Stop and escalate now}
  effectiveness: {levels: […]}
  confidence:    {levels: […]}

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

What it stores in a risk:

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

## A scheme's keys

| Key | Required | Meaning |
| -- | -- | -- |
| `scheme` | **yes** | The scheme's name, lower-kebab-case |
| `version` | **yes** | Its version, an integer. A released version never changes |
| `label` | **yes** | Its name for people |
| `description` | **yes** | What it's for, and where it comes from |
| `scales` | **yes** | The scales its factors and output use |
| `factors` | **yes** | What's rated |
| `stages` | **yes** | The order in which it's rated |
| `output` | **yes** | The field it produces, and how |
| `tables` | no | Other tables, which a kind's defaults may read (`review-interval`, say). Each is keyed by the output's levels, with an entry for every one. A scheme may leave a table out: a default that reads it then gives no value |
| `migration` | no | Value mappings from the version before, which suggest values when an artefact moves: under `map`, each factor or the output, mapping old values to this version's |

The meta-schema, `schemas/scheme.schema.json`, says what a valid scheme is.

## Scales

A scale is an ordered list of levels. Each level has:

- **`value`**: what's stored in the artefact, a number or a kebab-case string;
- **`label`**: its name for people;
- optionally **`measure`**: a number, or a range `[low, high]`, that says what the level means.

**The order of the levels is the rank.** A factor's scale becomes that field's enum, in that order, with its labels ([definitions.md](definitions.md#enumerated-fields)).

**Scales are defined inside the scheme,** so a scheme stands on its own once it's copied into a project. Reuse happens when someone writes a scheme, by copying from a library, not by references between files.

## Factors

Each factor's key is the field it's stored in. It has a `scale`, an optional `label`, and a `role`:

| Role | Meaning |
| -- | -- |
| `input` | Rated by a person, and feeds the output |
| `modifier` | An input that only adjusts a later stage, such as control effectiveness |
| `annotation` | Rated, but never used in a calculation. A method that uses one is invalid |

- **`label`** lets a scheme use its domain's word ("Consequence") while the key stays stable (`impact`).
- **Every factor is `manual-review`**: a person confirms each rating, even when a request or a model suggests one.
- **A factor may be assessed per category:** `per-category: [safety, financial, …]` with `aggregate: max`. Each category is stored as its own field (`impact-safety`, `impact-financial`), and the factor itself (`impact`) is a stored derived value, aggregated from them.

## Stages

Stages are ordered. Each one names the factors assessed in it.

- **The first stage has no prefix.** Each later stage prefixes its keys with its name: `residual-likelihood`, `residual-rating`.
- **Values carry over.** When a stage's method uses a factor the stage didn't assess, it reads the previous stage's value. Nothing is stored twice.
- **An `optional` stage** with no values gives no output and no error.
- **The first stage, with no values, gives no output and no error too.** An unrated artefact is valid: a risk can be written before it's assessed. A stage with only some of its factors rated gives no output either, as an operation with a missing input does. Whether the factors are expected is up to the kind's definition ([definitions.md](definitions.md#expected-fields)).

## The output

The output is one field, rated on its own scale, and computed by a method from the operations catalogue ([definitions.md](definitions.md#derived-values)).

- **The method applies to every stage**, unless a stage gives its own `method`.
- **Each output level carries a `tier`.** It may also carry `guidance`: descriptive text for views and `_format.md`, such as the appetite, the escalation or the action required. Guidance is never computed.
- **The output and its tier are stored derived values,** for each stage: `rating` and `tier`, `residual-rating` and `residual-tier`. Every write recomputes them when their inputs change.

### Tiers

**The tier is a fixed scale defined by the specification: the integers 1 to 5**, where 1 is the lowest. Each scheme maps its output levels onto it, so "tier 4 or above" means the same in every scheme and every project. Views that compare artefacts across schemes use tiers: the organisation declares the mapping, and nothing is invented.

A project may give the tiers labels, in `.schemes.yml` (below).

## Operations for schemes

Schemes use the operations catalogue ([definitions.md](definitions.md#derived-values)). Two points apply to them in particular:

- **`lookup` takes any number of keys,** for tables such as ASIL's and the AIAG Action Priority table. A lookup table is nested maps, one level per key, in the order of the keys, and **it must cover every combination** of the keys' levels. A table that doesn't is invalid.
- **`product`, `sum`, `weighted`, `max` and `thresholds`** cover the rest. `quotient` waits until a scheme needs it.
- **A scheme's methods use only these six.** `count`, `via` and `date-offset` read other artefacts or dates, and a scheme rates one artefact. A `lookup` in a scheme takes a `table`, never a `scheme-table`.
- **Operands are factor keys**, without a stage's prefix: the stage applies it.

## What an artefact holds

- **`schemes`**, in the envelope, records each assessment's scheme and version: `schemes: {risk: generic-5x5@1}`. It's present only on kinds that have assessments.
- **The assessment's fields are flat keys**, named by stage, so their shape is the same under every scheme.
- **Their order in the file:** after the kind's own fields, one assessment after another in the order the definition declares them. Within an assessment, stage by stage: the factors in the order the stage's `assess` lists them, then the output, then the tier. A factor assessed per category has its categories first, in the order `per-category` lists them, then the factor itself. The example above is in this order.
- **The current assessment lives on the artefact,** and git keeps the history.

**An artefact is checked against its kind and its recorded scheme version together.** The fields an assessment adds come from the scheme. A stored output or tier that disagrees with what the recorded scheme computes is reported (`stored-value-mismatch`), and is checked against that scheme, never the newest one, so nothing is quietly re-rated. An artefact that records no scheme for one of its kind's assessments, or a scheme version the project's `.schemes.yml` doesn't hold, is an error (`unknown-scheme`), and the fields that assessment adds aren't checked.

**What a kind requires.** Every scheme used for an assessment must provide the factor and output IDs the kind's definition requires, so they're stable keys across schemes. For risk, they're `likelihood`, `impact` and `rating`. A scheme may add factors, stages and annotations. The keys of a kind's assessment must not clash with the kind's own fields or with the envelope. A kind takes at most one assessment ([definitions.md](definitions.md#assessments)).

## Choosing a scheme

- **The spec's library** is `schemes/<name>/<n>.yml` in this repository. It holds neutral schemes only, never one organisation's policy, and ships in `@ratioworks/spec`. Each one's `description` says so, and asks you to set its bands and intervals to your own appetite. An organisation keeps its own library wherever it likes.

  | Scheme | What it is | Output |
  | -- | -- | -- |
  | `generic-3x3` | Likelihood and impact on three levels each, with the rating read from a table | low, medium, high |
  | `generic-5x5` | Likelihood and impact on five levels each, banded by their product, with an optional residual stage. The example above | low, medium, high, extreme |
  | `generic-5x5-by-category` | As `generic-5x5`, with impact rated for each category of consequence and the worst taken (`max`). No residual stage | low, medium, high, extreme |
  | `asil` | ISO 26262's classification: severity, exposure and controllability, read from a table. Any class 0 gives QM | QM, ASIL A–D |
  | `fmea-rpn` | FMEA's severity, occurrence and detection, each from 1 to 10, with their product (the RPN) banded. No standard sets the bands, so they're illustrative | low, medium, high, very high |

  **Each one can be chosen for a risk.** They all provide `likelihood`, `impact`, `rating` and a first stage named `inherent`. ASIL and FMEA keep their own words in labels: `impact` is labelled Severity in both, and `likelihood` is labelled Exposure in ASIL and Occurrence in FMEA. ASIL and FMEA have no review intervals, so a risk assessed under either has no default `review-date`, and a person sets it.
- **The project file says which scheme each assessment uses** ([project-file.md](project-file.md#assessments)):

  ```yaml
  assessments:
    risk/risk: generic-5x5
  ```
- **`.schemes.yml`**, at the root, holds the content of the schemes the project uses, in every version some artefact still records. It's separate from the project file, so the project file stays small, and only the owners of kinds with assessments and the Workbench read it.

  ```yaml
  tier-labels: {1: Low, 2: Moderate, 3: Significant, 4: High, 5: Critical}   # optional
  schemes:
  - scheme: generic-5x5
    version: 1
    label: Generic 5×5 risk matrix
    …
  ```
- **`sullivan init` writes `.schemes.yml`**, copying each chosen scheme in from a library, and records the choice under `assessments`. Each owner's check script reports scheme versions that no artefact records any more (`unused-scheme-version`).

- **Its schema is `schemas/schemes-file.schema.json`.** Each scheme in it matches the scheme meta-schema, and each scheme and version appears once. A file that breaks either is invalid (`invalid-schemes-file`).

## When a scheme is invalid

**A scheme that doesn't match the meta-schema**, `schemas/scheme.schema.json`, is invalid (`scheme-schema`). The meta-schema checks its shape: the keys, each level's `value` and `label`, tiers from 1 to 5, factors' roles, `per-category` together with `aggregate`, and the operations' forms.

**A scheme that matches it** is still invalid when one part disagrees with another:

| Rule | Issue |
| -- | -- |
| Every scale a factor or the output names, every factor a stage assesses, every factor a method reads, and every field a migration maps, is declared | `undeclared-scheme-reference` |
| A scale's values don't repeat. Every output level has a `tier`, and no other scale's levels have a `tier` or `guidance` | `invalid-scale` |
| Stage names don't repeat. The first stage isn't `optional`, and assesses no modifier. Every factor is assessed in some stage. A stage's method reads only factors assessed in that stage or an earlier one | `invalid-stage` |
| A method uses no factor whose role is `annotation` | `annotation-in-method` |
| A method uses only the six operations above, and `thresholds` gives its bounds in ascending order | `invalid-operation` |
| A `lookup` table covers every combination of its keys' levels. A table in `tables` has an entry for every output level | `incomplete-table` |
| Every band in `thresholds`, and every value a `lookup` table gives, is an output level. Every value a migration maps to is a level of that factor's scale, or the output's | `undeclared-value` |

A scheme is checked against the meta-schema first, because only a valid shape can be checked further. The `schemes/` fixtures hold valid schemes, and an invalid one for each rule.

## Moving to a new version, or another scheme

Moving an artefact to a new scheme version, or to a different scheme, is a `migrate` ([versions.md](versions.md)).

- **A person confirms every rating.** A new version may declare value mappings from the old one (from a 5-step scale to a 4-step one, say), but they only suggest values.
- **Moving to a different scheme** works the same way, with or without a mapping.
- **Until it's migrated,** an artefact stays valid under the scheme version it recorded.

## Fixtures

The library's schemes double as fixtures (`derive/`): a 3×3 lookup (`generic-3x3`), a 5×5 with a residual stage (`generic-5x5`), ASIL (three inputs, giving QM or A–D), FMEA (S×O×D, banded by thresholds), and impact assessed per category, with `max` (`generic-5x5-by-category`). The `schemes/` fixtures check the schemes themselves: valid ones, `generic-5x5` among them, and an invalid one for each rule above.
