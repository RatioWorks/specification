---
derived: true
kind: control
owner: cerberus
definition: control@4
---

# Format: Control

A control record says how one security control from the catalogue is met by this solution. Cerberus creates one for each control that applies, or whose applicability is still undetermined, from the solution's facts, and the record is the source of truth for that control. A good response says what in the design meets the control, who is responsible, and how sure you are (verified, stated or assumed). An alternative needs an ADR, and a gap needs a risk. A requirement, risk, ADR or ACD raised because of a control cites the control record. A request to Cerberus says in plain words what's needed: that a component should be assessed against a control, say, or that a response looks wrong.

```yaml
kind: control
version: 4
owner: cerberus
label: Control
label-plural: Controls
description: >-
  A control record says how one security control from the catalogue is met by
  this solution. Cerberus creates one for each control that applies, or whose
  applicability is still undetermined, from the solution's facts, and the
  record is the source of truth for that control. A good response says what in
  the design meets the control, who is responsible, and how sure you are
  (verified, stated or assumed). An alternative needs an ADR, and a gap needs a
  risk. A requirement, risk, ADR or ACD raised because of a control cites the
  control record. A request to Cerberus says in plain words what's needed: that
  a component should be assessed against a control, say, or that a response
  looks wrong.

codes: [CTL]
summary-fields: [implementation-status, applicability, responsibility]
change-log: true

required: [title, domain, catalogue, applicability, applies-because, status, implementation-status]
fields:
  title:
    type: string
    title: Title
    description: The catalogue label and title, such as "AUT-1 Single sign-on".
    owner-only: true
  domain:
    type: string
    title: Domain
    description: The title of the catalogue domain the control belongs to.
    owner-only: true
  catalogue:
    type: object
    title: Catalogue
    description: >-
      The catalogue control the record comes from, and the catalogue and
      overlay versions and parameter values in force when it was last checked.
    properties:
      control:
        type: string
        description: The catalogue control ID, with no version, such as aut-1.
      version: {type: string}
      overlay: {type: string}
      overlay-version: {type: string}
      parameters:
        type: object
        description: Each parameter's label and values, by parameter ID.
      digest: {type: string}
    required: [control, version]
    additionalProperties: false
    owner-only: true
  applicability:
    type: string
    title: Applicability
    enum: [applies, undetermined, no-longer-applies]
    labels: {applies: Applies, undetermined: Undetermined, no-longer-applies: No longer applies}
    owner-only: true
  applies-because:
    type: array
    title: Applies because
    description: The facts that decided its applicability.
    items: {type: string}
    owner-only: true
  status:
    type: string
    title: Status
    enum: [draft, confirmed]
    manual-review: true
  implementation-status:
    type: string
    title: Implementation status
    enum: [unassessed, implemented, partial, planned, alternative, not-applicable, gap]
    labels:
      unassessed: Unassessed
      implemented: Implemented
      partial: Partial
      planned: Planned
      alternative: Alternative
      not-applicable: Not applicable
      gap: Gap
    default: unassessed
  responsibility:
    type: string
    title: Responsibility
    enum: [solution, provider, dependency, shared]
  met-by:
    type: string
    title: Met by
    description: What meets the control, in free text, such as a component, a provider, or a reference such as acd/DEP-0004.
  confidence:
    type: string
    title: Confidence
    description: How sure the response is.
    enum: [verified, stated, assumed]
  to-verify:
    type: array
    title: To verify
    items: {type: string}
  to-do:
    type: array
    title: To do
    description: "Actions, each as 'text (owner: X, by: YYYY-MM-DD)'."
    items: {type: string}
  addressed-by:
    type: array
    title: Addressed by
    description: The artefacts raised to address the control, such as an ADR for an alternative or a risk for a gap.
    items: {type: string}
    uniqueItems: true
  elements:
    type: array
    title: Elements
    description: The parts of the solution model that implement it, elements, deployment nodes or workflow steps, as element/<fqn>, deployment/<fqn> or workflow/<fqn>. A part the model doesn't have yet goes in elements-pending.
    items: {type: string}
    uniqueItems: true
  source:
    type: string
    title: Source
    description: Where the record came from, such as a workshop, or the records a request was raised for. The catalogue control it answers is in catalogue.
  declined:
    type: array
    title: Declined requests
    description: Requests Cerberus raised for the control that their owners declined.
    items:
      type: object
      properties:
        request: {type: string, description: The kind of artefact requested.}
        title: {type: string}
        by: {type: string}
        "on": {type: string, format: date}
        reason: {type: string}
      required: [request, title, by, "on", reason]
      additionalProperties: false
  requirement:
    type: string
    title: Requirement
    description: The control's requirement, from the catalogue, with its parameter values in force.
    body: Requirement
  response:
    type: string
    title: Response
    body: Response
  evidence:
    type: string
    title: Evidence
    body: Evidence

links:
  addressed-by:
    targets: [adr, risk, requirement, acd]
  elements:
    relationship: implemented-by
    targets: [element, deployment, workflow]
    placeholders: true

lifecycle:
  starting-status: draft
  categories:
    draft: proposed
    confirmed: active
```
