# M4: Access decision

Decides whether the person at the gate may enter now, and records why not.

**Workstream:** C. Core services · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Hold the daily authorised list on the gate server
- Apply the business rules to each match result
- Send the gate command and pass refusals to the guard

**Handled elsewhere**

- Face matching (M3)
- Barrier hardware (M5)

## Requirements

No numbered requirement in the product spec maps here alone. This module delivers the business rules below.

## Rules and constraints

- An employee is authorised while HRMS status is active.
- A candidate is authorised only on the interview date, from 60 minutes before the slot until the session ends.
- A person in both databases is treated as an employee.
- Overrides apply only to people found in HRMS or the applicant database.
- If FaceGate fails, the gate stays closed and guards check identity manually.

## Interfaces

Field names are a starting proposal.

**Receives**

- Person record (M1)
- Enrolment status (M2)
- Template and match (M3)
- Guard override (M6)
- Settings (M9)

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Gate command | M5 | gate, open or refuse, message, request ID |
| Exception and override | M6 | request ID, reason, guard ID, action |
| Event | M7 | every attempt with result and reason |

## Building it independently

Use this stand-in until the neighbouring modules are ready: a table of made-up match results and the expected answer for each.

## Done when

- [ ] An active employee is admitted; an inactive one is refused.
- [ ] A candidate is admitted 60 minutes before the slot and refused 61 minutes before.
- [ ] A candidate on the wrong date is refused with that reason.
- [ ] An unknown face is refused.
- [ ] A decision takes 0.1 seconds or less (proposed).
- [ ] The daily list still works when the link to the source systems is down.

## Risks

- A wrong rule lets in or blocks many people at once.
- System or network outage.

## Open questions

- When does an interview session count as ended?
