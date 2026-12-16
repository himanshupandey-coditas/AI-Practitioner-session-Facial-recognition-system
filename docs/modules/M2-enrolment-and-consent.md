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

## User stories

### US-2.1 (P0)

As a candidate, I want to receive a clear notice and give or refuse consent before my visit, so that I know how my face data will be used.

**Acceptance criteria**

- The notice states purpose, retention and the non-face alternative.
- No template is created without recorded consent.

### US-2.2 (P0)

As a candidate, I want to be told if my photo is unusable and why, so that I can send a better one before the interview day.

**Acceptance criteria**

- Blurred, multi-face or covered-face photos are rejected with a reason.
- I can submit a replacement photo.

### US-2.3 (P0)

As an employee, I want to withdraw consent at any time, so that I can stop using face entry.

**Acceptance criteria**

- Withdrawing is as easy as giving consent.
- My template is deleted and I can still enter through the guard.

### US-2.4 (P0)

As a privacy officer, I want candidate templates deleted after the visit, so that we do not keep face data longer than needed.

**Acceptance criteria**

- Templates are deleted within 24 hours of the visit ending (proposed).
- Each deletion is logged.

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
