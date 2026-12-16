# M2: Enrolment and consent

Gets written consent, checks photo quality, and manages the life of each face template.

**Workstream:** A. People data · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Send the notice and record consent
- Reject poor photos with a reason and request a retake
- Create templates through M3
- Delete templates on expiry or withdrawal of consent

**Handled elsewhere**

- Face matching (M3)
- Non-face entry at the gate (M6)

## Requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-03 | Validate enrolment photos | Blurred, multi-face or covered-face photos flagged with a reason | P0 |

## Rules and constraints

- No consent means no template.
- Consent must be as easy to withdraw as to give.
- Delete candidate templates within 24 hours of the drive visit ending (proposed).

## Interfaces

Field names are a starting proposal.

**Receives**

- Person record (M1)
- Template creation (M3)

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Enrolment status | M4 | person ID, consent state, template ID, expiry |
| Event | M7 | consent given or withdrawn, photo rejected, template deleted |

## Building it independently

Use this stand-in until the neighbouring modules are ready: a stand-in template function, and a folder of good and bad photos.

## Done when

- [ ] A blurred, multi-face or covered-face photo is flagged with a reason.
- [ ] No template is created without recorded consent.
- [ ] Withdrawing consent deletes the template.
- [ ] An expired candidate template is deleted and the deletion is logged.

## Risks

- Old or poor candidate photos lead to refusals at the gate.
- Consent may be refused; the guard route must cover this.

## Open questions

- Has legal approved the consent wording?
- Are candidates under 18 possible? They need a separate consent route.
