# M1: Data sync

Keeps FaceGate's person records in step with the HRMS and the applicant database.

**Workstream:** A. People data · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Read both sources and map them to one person record
- Publish additions, changes and removals within 15 minutes
- Report failed or partial sync runs

**Handled elsewhere**

- Photo quality checks or consent (M2)
- Deciding who may enter (M4)

## Requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-01 | Sync employees from HRMS | Joiners and leavers reflected within 15 minutes | P0 |
| FR-02 | Sync candidates from the applicant database | New, moved and cancelled interviews reflected within 15 minutes | P0 |

## User stories

### US-1.1 (P0)

As an HR administrator, I want new joiners and leavers to reach FaceGate automatically, so that only current employees can enter.

**Acceptance criteria**

- A joiner or leaver in the HRMS is reflected within 15 minutes.
- A leaver is marked inactive and no longer admitted.

### US-1.2 (P0)

As a recruiter, I want new, moved and cancelled interviews to sync automatically, so that candidates are admitted on the right day without manual work.

**Acceptance criteria**

- A change in the applicant database is reflected within 15 minutes.
- A cancelled interview removes entry access for that slot.

### US-1.3 (P0)

As a system administrator, I want to be alerted when a sync fails, so that I can fix it before people are refused at the gate.

**Acceptance criteria**

- A failed or partial run raises an alert with the source and reason.
- The last good data stays in use.

## Rules and constraints

- A person in both sources is treated as an employee.
- Keep only the fields the other modules need.

## Interfaces

Field names are a starting proposal.

**Receives**

- Employee record, status and photo from the HRMS
- Candidate record, photo and interview slot from the applicant database

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Person record | M2, M4, M8 | person ID, type, status, photo, interview slot |
| Event | M7 | sync run, records changed, failures |

## Building it independently

Use this stand-in until the neighbouring modules are ready: sample export files in place of the HRMS and applicant database.

## Done when

- [ ] A new joiner appears within 15 minutes.
- [ ] A leaver is marked inactive within 15 minutes.
- [ ] A moved or cancelled interview updates the slot within 15 minutes.
- [ ] A person present in both sources produces one record, of type employee.
- [ ] A source outage keeps the last good data and raises an alert.

## Risks

- Source system APIs may not exist or may be slow to get access to.

## Open questions

- Does the applicant database already hold photos, and with what consent?
- Do the source systems send change notices, or must this module poll them?
