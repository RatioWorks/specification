# The kinds and how they connect

An overview of the kinds the specification defines, their fields, and the relationships between them. It describes the 2.1 draft on `main`.

**This page isn't normative.** It summarises:

- each kind's newest definition (`kinds/<kind>/<n>.yml`);
- the relationship vocabulary (`relationships.yml`);
- the register (`register.yml`);
- the envelope and link-field rules ([spec/definitions.md](../spec/definitions.md)).

Where this page and those files differ, the files win. When a definition changes, update this page as well.

## The kinds at a glance

| Kind | Label | Owner | Codes (types) | Type field | Directory | Change log |
| -- | -- | -- | -- | -- | -- | -- |
| `goal` | Goal | Sullivan | `GOAL` | — | `introduction-goals/goals` | no |
| `quality-goal` | Quality goal | Sullivan | `QG` | — | `introduction-goals/quality-goals` | no |
| `stakeholder` | Stakeholder | Sullivan | `STK` | — | `introduction-goals/stakeholders` | no |
| `requirement` | Requirement | Needs Must | `FR` `UR` `RR` `PR` `SR` `SEC` `DR` `IR` `CR` `BR` (FURPS+) | `type` | `requirements` | yes |
| `acd` | Assumption, constraint or dependency | Needs Must | `ASM` `CON` `DEP` | `type` | `assumptions-constraints-dependencies` | yes |
| `adr` | Architecture decision | Chesterton | `ADR` | — | `architecture-decisions` | yes |
| `risk` | Risk | Whiskey Tango | `TECH` `INTG` `SEC` `COMP` `VND` `OPS` `DEL` | `category` | `risks` | yes |
| `control` | Control | Cerberus | `CTL` | — | `security/controls` | yes |
| `architecture-view` | Architecture view | Eero | `CTX` `BBV` `RTV` `DPV` | `type` | `solution-model/architecture-views` | yes |

The register names some kinds that have no definition yet:

| Kind | Owner | State |
| -- | -- | -- |
| `threat` | Cerberus | Agreed in the register. Code and fields still to be settled (`THR` proposed) |
| `technical-debt` | Ludgate | Proposed. RAT-192 settles the name, the code and the type folders |
| `business-impact-assessment` | — | Undecided |
| `quality-scenario` | — | Parked in RAT-191 |

**The solution model isn't a kind.** Its elements and deployment nodes live in a model in `solution-model/` (LikeC4), its business workflows and their steps in BPMN files in `workflows/` (Robinson, D47), and artefacts link to them with model references, `element/<fqn>`, `deployment/<fqn>` and `workflow/<fqn>` ([solution-model.md](../spec/solution-model.md)). `element`, `deployment` and `workflow` are reserved, so no kind may take any of them.

`SEC` is a code in both `requirement` and `risk`. A reference is always qualified with its kind, such as `risk/SEC-0001`, so the shared code is unambiguous.

## How the kinds connect

Each arrow is a **link field**: an artefact holds it, and it points at its targets. Only the holder stores the link. The inverse (`children`, `superseded-by`, `threatened-by`, `addresses`, `stakeholder-of`, and for the model `allocated`, `exposed-to`, `implements`, `affected-by`, `concerned-by`, `represents` and `scope-of`) is derived for graphs and views, and no artefact stores it.

```mermaid
flowchart LR
    subgraph sullivan["Sullivan"]
        goal["<b>goal</b><br/>GOAL"]
        qg["<b>quality-goal</b><br/>QG"]
        stk["<b>stakeholder</b><br/>STK"]
    end
    subgraph needs["Needs Must"]
        req["<b>requirement</b><br/>FR UR RR PR SR SEC DR IR CR BR"]
        acd["<b>acd</b><br/>ASM CON DEP"]
    end
    subgraph chesterton["Chesterton"]
        adr["<b>adr</b><br/>ADR"]
    end
    subgraph wt["Whiskey Tango"]
        risk["<b>risk</b><br/>TECH INTG SEC COMP VND OPS DEL"]
    end
    subgraph cerberus["Cerberus"]
        ctl["<b>control</b><br/>CTL"]
        thr["<b>threat</b><br/>no definition yet"]
    end
    subgraph ludgate["Ludgate"]
        td["<b>technical-debt</b><br/>TD, proposed"]
    end
    subgraph eero["Eero"]
        av["<b>architecture-view</b><br/>CTX BBV RTV DPV"]
        model[("<b>solution model</b><br/>element/&lt;fqn&gt;<br/>deployment/&lt;fqn&gt;")]
    end

    req -- parents --> req
    req -- parents --> goal
    adr -- supersedes --> adr
    risk -- threatens --> req
    ctl -- addressed-by --> adr
    ctl -- addressed-by --> risk
    ctl -- addressed-by --> req
    ctl -- addressed-by --> acd
    goal -- stakeholders --> stk
    qg -- stakeholders --> stk
    req -- stakeholders --> stk
    acd -- stakeholders --> stk
    req -. "related, by convention" .-> qg
    adr -. "related, by convention" .-> goal
    req -- allocated-to --> model
    risk -- materialises-in --> model
    ctl -- implemented-by --> model
    adr -- affects --> model
    acd -- concerns --> model
    stk -- represented-by --> model
    av -- scoped-to --> model
    av -- supersedes --> av

    classDef planned stroke-dasharray: 5 5,color:#888
    class thr,td planned
```

**Solid arrows** are typed link fields: the definition restricts the field's targets to the kinds shown.

**Dotted arrows** are conventions the kinds' descriptions ask for, and an artefact records them in `related`. A quality requirement refines its quality goal through `related`, and an ADR can cite the goal behind it there too.

**The solution model** is drawn as one node. Each `elements` field, and `architecture-view.scope`, points at its elements or deployment nodes (a stakeholder's only at elements), and allows placeholders in `elements-pending`.

**`related` isn't drawn.** Every kind except `control` has a `related` field whose targets are `any`. `any` means any kind: it never points at the model. It's symmetric, so it could join any two kinds. That's how a requirement, risk, ADR or ACD raised because of a control cites the control record.

### The relationship vocabulary

| Relationship | Held in | From → to | Inverse | Acyclic | Owner |
| -- | -- | -- | -- | -- | -- |
| `parents` | `requirement.parents` | requirement → requirement, goal | `children` | yes | core |
| `related` | `related` in every kind except control | any → any | symmetric | no | core |
| `supersedes` | `adr.supersedes` | adr → adr | `superseded-by` | yes | core |
| `stakeholders` | `stakeholders` in goal, quality-goal, requirement and acd | → stakeholder | `stakeholder-of` | no | core |
| `addressed-by` | `control.addressed-by` | control → adr, risk, requirement, acd | `addresses` | no | Cerberus |
| `threatens` | `risk.requirements` | risk → requirement | `threatened-by` | no | Whiskey Tango |
| `allocated-to` | `requirement.elements` | requirement → element, deployment | `allocated` | no | Needs Must |
| `concerns` | `acd.elements` | acd → element, deployment | `concerned-by` | no | Needs Must |
| `affects` | `adr.elements` | adr → element, deployment | `affected-by` | no | Chesterton |
| `materialises-in` | `risk.elements` | risk → element, deployment | `exposed-to` | no | Whiskey Tango |
| `implemented-by` | `control.elements` | control → element, deployment | `implements` | no | Cerberus |
| `represented-by` | `stakeholder.elements` | stakeholder → element | `represents` | no | Sullivan |
| `scoped-to` | `architecture-view.scope` | architecture-view → element, deployment | `scope-of` | no | Eero |

Every link field but `architecture-view.scope`, which holds one, holds a list of qualified references, such as `goal/GOAL-0001`, so nearly every relationship is zero-or-more at both ends.

**Placeholders.** A `stakeholders` field and an `elements` field allow placeholders. A part of the model that doesn't exist yet goes in `elements-pending`. A role that isn't recorded yet goes in `stakeholders-pending` as plain text, and a graph shows it as an unresolved stakeholder node.

## The kinds and their fields

The diagram shows every field of every kind, in the order the definition gives.

```mermaid
erDiagram
    ANY_ARTEFACT["any artefact (envelope)"] {
        map provenance "req"
        string id UK "req, e.g. FR-0042"
        string uid PK "req, UUID"
        string project-id "req"
        string kind "req"
        string[] derived-from "copy only"
        date created
        date updated
        map updated-by
        map schemes "assessed kinds only"
    }
    GOAL["goal"] {
        string title "req"
        int priority
        string owner
        string source "exp proposed"
        ref[] stakeholders FK
        string[] stakeholders-pending
        ref[] related FK
        string[] tags
        enum status "req, draft|agreed|achieved|dropped"
        string[] open-questions
        text purpose "exp proposed, body"
        text advantage "exp active, body"
        text metric "exp active, body"
        text notes "body"
    }
    QUALITY_GOAL["quality-goal"] {
        string title "req"
        enum quality "exp proposed, ISO/IEC 25010"
        int priority "exp active"
        string source "exp proposed"
        ref[] stakeholders FK
        string[] stakeholders-pending
        ref[] related FK
        string[] tags
        enum status "req, draft|agreed|dropped"
        string[] open-questions
        text scenario "exp proposed, body"
        text motivation "body"
        text notes "body"
    }
    STAKEHOLDER["stakeholder"] {
        string role "req, title field"
        string person
        string topic "exp active"
        enum influence "exp active, high|medium|low"
        enum interest "high|medium|low"
        string contact
        string source "exp active"
        ref[] related FK
        ref[] elements FK "element, represented-by"
        string[] elements-pending
        string[] tags
        enum status "req, active|inactive"
        string[] open-questions
        text expectations "exp active, body"
        text notes "body"
    }
    REQUIREMENT["requirement"] {
        string title "req"
        enum type "req, FURPS+ (10 types)"
        string subtype
        enum status "req, draft|proposed|approved|implemented|verified|deferred|rejected|obsolete"
        string author "req, default confirmed-by"
        string owner "exp active"
        ref[] stakeholders FK
        string[] stakeholders-pending
        enum priority "exp active, must|should|could|wont"
        enum criticality "high|medium|low"
        enum risk "high|medium|low"
        string source "exp proposed"
        ref[] parents FK "requirement, goal"
        ref[] related FK
        ref[] elements FK "element, deployment; allocated-to"
        string[] elements-pending
        string[] satisfies "free text"
        string[] verified-by "free text"
        enum verification-method "exp active, inspection|analysis|demonstration|test"
        enum verification-status "not-started|in-progress|passed|failed"
        string acceptance-criteria-ref
        string release
        string component
        string[] tags
        map[] compliance "framework + control"
        text statement "exp proposed, body"
        text rationale "body"
        text acceptance-criteria "body"
        text assumptions "body"
        text open-questions "body"
    }
    ACD["acd"] {
        string title "req"
        enum type "req, assumption|constraint|dependency"
        enum status "req, draft|confirmed|validated|superseded|resolved"
        string author "req, default confirmed-by"
        string owner "exp active"
        ref[] stakeholders FK
        string[] stakeholders-pending
        string source "exp proposed"
        enum impact-severity "low|medium|high|critical"
        ref[] related FK
        ref[] elements FK "element, deployment; concerns"
        string[] elements-pending
        string[] tags
        enum validation-status "unvalidated|in-progress|validated"
        string validation-owner
        text description "exp proposed, body"
        text rationale "body"
        text impact "body"
        text validation-notes "body"
        text open-questions "body"
    }
    ADR["adr"] {
        string title "req"
        enum status "req, proposed|accepted|rejected|deprecated|superseded"
        ref[] supersedes FK "adr"
        string author "req, default confirmed-by"
        string owner "exp active"
        string[] decision-makers "exp active"
        string[] consulted
        string[] informed
        string source "exp proposed"
        ref[] related FK
        ref[] elements FK "element, deployment; affects"
        string[] elements-pending
        string[] tags
        text context "exp proposed, body"
        text drivers "body"
        text options "exp proposed, body"
        text outcome "exp active, body"
        text pros-and-cons "body"
        text more-information "body"
    }
    RISK["risk"] {
        string title "req"
        enum category "req, TECH|INTG|SEC|COMP|VND|OPS|DEL"
        enum status "req, open|mitigated|accepted|closed|retired"
        string author "req, default confirmed-by"
        string owner "exp active"
        string source "exp active"
        enum treatment "exp active, avoid|reduce|transfer|accept"
        date review-date "default from rating"
        ref[] requirements FK "threatens"
        ref[] related FK
        ref[] elements FK "element, deployment; materialises-in"
        string[] elements-pending
        string component
        string release
        string[] tags
        map[] compliance "framework + control"
        scheme likelihood "exp active, from the scheme"
        scheme impact "exp active, from the scheme"
        scheme rating "derived, from the scheme"
        text description "body"
        text treatment-plan "body"
        text residual-risk "body"
        text triggers "body"
        text assumptions "body"
        text open-questions "body"
    }
    CONTROL["control"] {
        string title "req, owner-only"
        string domain "req, owner-only"
        map catalogue "req, owner-only"
        enum applicability "req, applies|undetermined|no-longer-applies"
        string[] applies-because "req, owner-only"
        enum status "req, draft|confirmed"
        enum implementation-status "req, unassessed|implemented|partial|planned|alternative|not-applicable|gap"
        enum responsibility "solution|provider|dependency|shared"
        string met-by "free text"
        enum confidence "verified|stated|assumed"
        string[] to-verify
        string[] to-do
        ref[] addressed-by FK "adr, risk, requirement, acd"
        ref[] elements FK "element, deployment; implemented-by"
        string[] elements-pending
        map[] declined
        text requirement "body"
        text response "body"
        text evidence "body"
    }
    ARCHITECTURE_VIEW["architecture-view"] {
        string title "req"
        enum type "req, context|building-block|runtime|deployment"
        enum status "req, draft|proposed|accepted|superseded"
        string author "req, default confirmed-by"
        map[] diagrams "exp active, at most one: view or file"
        ref scope FK "exp proposed, element, deployment; scoped-to"
        int level "owner-only"
        ref[] related FK
        ref[] supersedes FK "architecture-view"
        string[] tags
        text overview "exp proposed, body"
        text motivation "exp active, body"
    }
    SOLUTION_MODEL["solution model (not a kind)"] {
        string fqn PK "element/<fqn>, deployment/<fqn>"
        uuid uid
        enum lifecycle "proposed|current|retiring|retired"
    }

    ANY_ARTEFACT }o--o{ ANY_ARTEFACT : "related"
    REQUIREMENT }o--o{ REQUIREMENT : "parents"
    REQUIREMENT }o--o{ GOAL : "parents"
    ADR }o--o{ ADR : "supersedes"
    RISK }o--o{ REQUIREMENT : "threatens"
    CONTROL }o--o{ ADR : "addressed-by"
    CONTROL }o--o{ RISK : "addressed-by"
    CONTROL }o--o{ REQUIREMENT : "addressed-by"
    CONTROL }o--o{ ACD : "addressed-by"
    GOAL }o--o{ STAKEHOLDER : "stakeholders"
    QUALITY_GOAL }o--o{ STAKEHOLDER : "stakeholders"
    REQUIREMENT }o--o{ STAKEHOLDER : "stakeholders"
    ACD }o--o{ STAKEHOLDER : "stakeholders"
    REQUIREMENT }o--o{ SOLUTION_MODEL : "allocated-to"
    RISK }o--o{ SOLUTION_MODEL : "materialises-in"
    CONTROL }o--o{ SOLUTION_MODEL : "implemented-by"
    ADR }o--o{ SOLUTION_MODEL : "affects"
    ACD }o--o{ SOLUTION_MODEL : "concerns"
    STAKEHOLDER }o--o{ SOLUTION_MODEL : "represented-by"
    ARCHITECTURE_VIEW }o--o| SOLUTION_MODEL : "scoped-to"
    ARCHITECTURE_VIEW }o--o{ ARCHITECTURE_VIEW : "supersedes"
```

**Reading the diagram:**

- **The envelope** (`any artefact`) holds the keys every artefact carries, whatever its kind ([definitions.md](../spec/definitions.md#the-envelope), [identity.md](../spec/identity.md), [provenance.md](../spec/provenance.md)). It isn't a kind. Every kind's front matter starts with it, and a kind can't declare a field with an envelope key's name. `uid` is the artefact's permanent identity and the key a graph uses. `id` is the label people use, unique for one kind within a project.
- **The types** are simplified. `ref[]` is a link field: a list of qualified references, which go into the graph. `text` is a body field: Markdown under a level-2 heading in the body. `scheme` is a field added by the project's assessment scheme (below). Everything else is front matter.
- **`req`** means the definition lists the field in `required`: every write refuses an artefact without it. **`exp proposed`** and **`exp active`** mean the field is in `expected` at that lifecycle category: a missing one is reported, never refused ([definitions.md](../spec/definitions.md#required-expected-and-gates)). No kind declares a gate yet.
- **`ref`** is a link field holding one reference, `ref[]` a list of them. **`FK`** marks a link field. Its comment names the targets, or the relationship when that differs from the field's name.
- **The enums** show their values. `requirement.type` takes the ten FURPS+ categories, and `quality-goal.quality` takes the nine ISO/IEC 25010:2023 characteristics.

**Risk's assessment fields.** `likelihood`, `impact` and `rating` aren't declared in the risk definition. The definition requires every scheme to provide them, and the scheme the project chooses supplies their scales. A scheme may add factors and stages: `generic-5x5`, for example, adds `confidence` and a residual stage (`residual-likelihood`, `residual-rating` and so on). See [assessment-schemes.md](../spec/assessment-schemes.md).

**Free-text references aren't in the graph.** Only link fields hold qualified references. These fields name other things in plain text, and a graph doesn't show them:

| Kind | Fields |
| -- | -- |
| requirement | `satisfies`, `verified-by`, `component`, `compliance` |
| risk | `component`, `compliance` |
| control | `met-by`, `applies-because`, `catalogue` |
| adr | `decision-makers`, `consulted`, `informed` (people are text) |
| every kind | `owner`, `author`, `source` |

## Lifecycles

Each kind has its own statuses. Each status maps to one of four shared categories, so views can group artefacts across kinds.

| Kind | Starts as | proposed | active | done | retired |
| -- | -- | -- | -- | -- | -- |
| goal | `draft` | `draft` | `agreed` | `achieved` | `dropped` |
| quality-goal | `draft` | `draft` | `agreed` | — | `dropped` |
| stakeholder | `active` | — | `active` | — | `inactive` |
| requirement | `draft` | `draft`, `proposed`, `deferred` | `approved`, `implemented` | `verified` | `rejected`, `obsolete` |
| acd | `draft` | `draft` | `confirmed`, `validated` | `resolved` | `superseded` |
| adr | `proposed` | `proposed` | `accepted` | — | `rejected`, `deprecated`, `superseded` |
| risk | `open` | — | `open`, `mitigated`, `accepted` | `closed` | `retired` |
| control | `draft` | `draft` | `confirmed` | — | — |
| architecture-view | `draft` | `draft`, `proposed` | `accepted` | — | `superseded` |

Only `adr` limits its transitions: `proposed` → `accepted` or `rejected`, then `accepted` → `deprecated` or `superseded`. Only the owner can move a `superseded` ADR back to `accepted`.

`control.status` records whether a person has confirmed the response. The control's state against the catalogue is in `applicability` and `implementation-status`.
