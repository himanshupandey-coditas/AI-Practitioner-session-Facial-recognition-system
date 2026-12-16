# M8: Reporting and notifications: test plan and test cases

[All test plans](README.md) · Workstream: D. User screens

## Test plan

### Objective

Confirm that reporting and notifications meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-8.1, US-8.2, US-8.3, US-8.4.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

Reporting screens and notification service with a seeded log.

### Test data

One drive day of events with known totals; candidates with past and future slots. No real employee or candidate data is used.

### Entry criteria

- Interface contracts are agreed.
- The build is deployed to the test environment with its stand-ins.
- Test data is loaded.

### Exit criteria (proposed)

- Every P0 case has passed.
- No open critical or high defect.
- P1 failures have an owner and a fix date.

### Responsibilities

Workstream D writes and runs the module tests. A tester outside the workstream reviews the results.

### Risks

- Arrival notice channel is still to be chosen.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-8.1 (P0)

As a recruitment lead, I want a dashboard of today's arrivals and refusals, so that I can see how the drive is going.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-8.1.1 | Positive | Dashboard totals | Load the seeded day. | Admitted, arrivals, refusals by reason and hourly volume match the seed. | Not run |
| TC-8.1.2 | Boundary | Day with no events | Open the dashboard for an empty day. | Zero values shown, with no error. | Not run |

### US-8.2 (P0)

As an admin, I want to filter the entry log and export it as CSV, so that I can answer questions about a given time.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-8.2.1 | Positive | Filter and export | Filter by date, type and result; export CSV. | File contains exactly the filtered rows. | Not run |
| TC-8.2.2 | Positive | Export is logged | Export once, then check the audit log. | The export is recorded with user and time. | Not run |
| TC-8.2.3 | Security | Formula injection | Put a value starting with = in a text field; export and open in a spreadsheet. | The value shows as text and does not run. | Not run |

### US-8.3 (P1)

As a recruiter, I want to be notified when my candidate enters, so that the panel can get ready.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-8.3.1 | Positive | Arrival notice | Admit a candidate. | The recruiter is notified. | Not run |
| TC-8.3.2 | Negative | Refused candidate | Refuse the candidate. | No arrival notice is sent. | Not run |
| TC-8.3.3 | Security | Recruiter view | Sign in as a recruiter. | Only candidate data is visible. | Not run |

### US-8.4 (P1)

As a recruiter, I want a list of candidates who have not arrived, so that I can follow up with them.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-8.4.1 | Boundary | 30 minutes after slot | Leave a candidate unarrived; check at slot plus 30 minutes. | Candidate is on the no-show list. | Not run |
| TC-8.4.2 | Boundary | 29 minutes after slot | Check at slot plus 29 minutes. | Candidate is not listed. | Not run |
| TC-8.4.3 | Positive | Late arrival | Admit a listed candidate. | Candidate leaves the list. | Not run |
