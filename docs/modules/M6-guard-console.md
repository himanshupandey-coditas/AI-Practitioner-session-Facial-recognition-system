# M6: Guard console

Lets the guard resolve refusals quickly and admit people without face scanning.

**Workstream:** D. User screens · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Show the refused attempt and its reason
- Check a QR invite or employee ID against the same records
- Record an override with a reason and guard ID

**Handled elsewhere**

- Admitting anyone who is in neither database
- Reports for recruiters or admins (M8)

## Requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-09 | Guard console | Guard sees the refusal reason, verifies identity and records an override | P0 |
| FR-11 | Non-face alternative | Guard checks a QR invite or employee ID against the same records | P0 |

## User stories

### US-6.1 (P0)

As a security guard, I want to see who was refused and why, so that I can resolve it quickly.

**Acceptance criteria**

- A refusal appears with its reason, gate and time.

### US-6.2 (P0)

As a security guard, I want to override after verifying identity, so that a genuine person is not turned away.

**Acceptance criteria**

- Override is available only for people in the HRMS or applicant database.
- A reason and guard ID are required.

### US-6.3 (P0)

As a person who has not consented to face scanning, I want to enter with a QR invite or employee ID, so that I am not disadvantaged.

**Acceptance criteria**

- The guard checks the QR invite or ID against the same records.
- The entry is logged.

## Rules and constraints

- Every override needs a reason.
- Overrides apply only to people found in HRMS or the applicant database.

## Interfaces

Field names are a starting proposal.

**Receives**

- Exception (M4)
- Person lookup (M4)

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Exception and override | M4 | request ID, reason, guard ID, action |
| Event | M7 | override or refusal by the guard |

## Building it independently

Use this stand-in until the neighbouring modules are ready: a stand-in stream of refusals and a small person list.

## Done when

- [ ] The guard sees the refusal reason.
- [ ] An override without a reason cannot be saved.
- [ ] A person in neither database cannot be admitted.
- [ ] A QR invite or employee ID works for someone without a face template.

## Risks

- A slow console adds to peak-hour queues.

## Open questions

- Should a second person approve some overrides?
