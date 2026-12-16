# M3: Face recognition

Checks that a real person is at the camera and finds the best match among enrolled faces.

**Workstream:** B. Gate · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Detect one face in the camera frame
- Run the liveness check
- Create templates and return the best match with a score

**Handled elsewhere**

- Applying date, time or status rules (M4)
- Opening the gate (M5)

## Requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-04 | Detect and match a face at the gate | Decision shown within the 2-second target | P0 |
| FR-05 | Liveness and anti-spoofing | Printed photos and phone screens are refused in testing | P0 |

## User stories

### US-3.1 (P0)

As an employee, I want to be recognised quickly as I walk up, so that I enter without stopping or carrying anything new.

**Acceptance criteria**

- Capture to match result takes 1.4 seconds or less for 95% of attempts (proposed).

### US-3.2 (P0)

As a security guard, I want printed photos and phone screens to be rejected, so that nobody gets in by impersonating someone.

**Acceptance criteria**

- A spoof attempt fails the liveness check.
- The guard is alerted to a possible spoof.

### US-3.3 (P0)

As a product manager, I want accuracy tested across different groups of people, so that nobody is refused unfairly.

**Acceptance criteria**

- Results are reported by skin tone, gender, age, glasses, beard, mask and head covering.
- Gaps are reviewed before launch.

## Rules and constraints

- A close match between two records is not a match; the guard decides.
- Matching runs on the gate server and works without internet.

## Interfaces

Field names are a starting proposal.

**Receives**

- Camera feed at the gate
- Enrolled templates and the daily list (M4)

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Template and match | M2, M4 | template ID, liveness result, match score, gate, time |
| Event | M7 | liveness failures, processing errors |

## Building it independently

Use this stand-in until the neighbouring modules are ready: consented test faces and recorded camera clips.

## Done when

- [ ] Printed photos and phone screens are refused.
- [ ] False accept rate is 0.01% or less (proposed target).
- [ ] Capture to match result takes 1.4 seconds or less for 95% of attempts (proposed share of the 2-second target).
- [ ] Accuracy is compared across skin tones, genders, ages, glasses, beards, masks and head coverings.

## Risks

- Uneven accuracy across groups.
- Spoofing.
- The build window assumes buying a proven product.

## Open questions

- Which vendor products can run on a local server?
- What match threshold meets both the false accept and first-pass targets?
