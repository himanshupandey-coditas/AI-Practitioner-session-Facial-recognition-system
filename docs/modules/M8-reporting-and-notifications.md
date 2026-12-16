# M8: Reporting and notifications

Shows how the drive is going and tells recruiters who has arrived.

**Workstream:** D. User screens · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Provide the drive dashboard, entry log and exceptions views
- Export CSV
- Notify recruiters of arrivals and list no-shows

**Handled elsewhere**

- Live override actions (M6)

## Requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-12 | Reports and export | Daily summary, entry log and exceptions, exportable as CSV | P0 |
| FR-13 | Candidate arrival notice | Recruiter is notified when a candidate enters | P1 |
| FR-14 | No-show list | Candidates not arrived 30 minutes after their slot are listed | P1 |

## User stories

### US-8.1 (P0)

As a recruitment lead, I want a dashboard of today's arrivals and refusals, so that I can see how the drive is going.

**Acceptance criteria**

- It shows admitted counts, candidate arrivals, refusals by reason and hourly volume.

### US-8.2 (P0)

As an admin, I want to filter the entry log and export it as CSV, so that I can answer questions about a given time.

**Acceptance criteria**

- The export contains the filtered rows.
- Each export is logged.

### US-8.3 (P1)

As a recruiter, I want to be notified when my candidate enters, so that the panel can get ready.

**Acceptance criteria**

- A notice is sent when the candidate is admitted.
- Recruiters see candidate data only.

### US-8.4 (P1)

As a recruiter, I want a list of candidates who have not arrived, so that I can follow up with them.

**Acceptance criteria**

- Candidates not arrived 30 minutes after their slot are listed.

## Rules and constraints

- Recruiters see candidate data only.
- Admins see the full log.
- Every report export is logged.

## Interfaces

Field names are a starting proposal.

**Receives**

- Event records (M7)
- Interview slots (M1)

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Event | M7 | report export, notice sent |

## Building it independently

Use this stand-in until the neighbouring modules are ready: a seeded log for one drive day.

## Done when

- [ ] Daily totals match the seeded log.
- [ ] A recruiter cannot see employee records.
- [ ] CSV export contains the filtered rows.
- [ ] A candidate not arrived 30 minutes after the slot is listed.
- [ ] A recruiter is notified when a candidate enters.

## Risks

- If time runs short, FR-13 and FR-14 (P1) can follow during the pilot or drive.

## Open questions

- Which channel should arrival notices use?
