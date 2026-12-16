# M1: Data sync: test plan and test cases

[All test plans](README.md) · Workstream: A. People data

## Test plan

### Objective

Confirm that data sync meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-1.1, US-1.2, US-1.3.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

Test instance of the sync service; sample exports or sandbox APIs for the HRMS and applicant database.

### Test data

Synthetic employee and candidate records: joiners, leavers, moved and cancelled interviews, one person present in both sources. No real employee or candidate data is used.

### Entry criteria

- Interface contracts are agreed.
- The build is deployed to the test environment with its stand-ins.
- Test data is loaded.

### Exit criteria (proposed)

- Every P0 case has passed.
- No open critical or high defect.
- P1 failures have an owner and a fix date.

### Responsibilities

Workstream A writes and runs the module tests. A tester outside the workstream reviews the results.

### Risks

- Sandbox access to source systems may be late; sample exports then stand in.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-1.1 (P0)

As an HR administrator, I want new joiners and leavers to reach FaceGate automatically, so that only current employees can enter.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-1.1.1 | Positive | New joiner syncs | Add an active employee in the HRMS; note the time; watch the person records. | Record appears with type employee within 15 minutes. | Not run |
| TC-1.1.2 | Positive | Leaver is deactivated | Mark an employee as left; wait for the sync. | Record is inactive within 15 minutes and is no longer on the daily list. | Not run |
| TC-1.1.3 | Boundary | Person in both sources | Load the same person as employee and candidate. | One record results, of type employee. | Not run |

### US-1.2 (P0)

As a recruiter, I want new, moved and cancelled interviews to sync automatically, so that candidates are admitted on the right day without manual work.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-1.2.1 | Positive | New interview syncs | Add a candidate with an interview slot. | Record with slot appears within 15 minutes. | Not run |
| TC-1.2.2 | Positive | Interview is moved | Change the slot to another day. | Slot updates within 15 minutes; old day no longer grants entry. | Not run |
| TC-1.2.3 | Negative | Interview is cancelled | Cancel the slot. | Entry access for that slot is removed within 15 minutes. | Not run |

### US-1.3 (P0)

As a system administrator, I want to be alerted when a sync fails, so that I can fix it before people are refused at the gate.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-1.3.1 | Resilience | Source is unavailable | Stop the HRMS stand-in and run a sync. | Alert names the source and reason; last good data stays in use. | Not run |
| TC-1.3.2 | Negative | Partial run | Feed an export with some malformed rows. | Valid rows load; alert lists the failed rows. | Not run |
| TC-1.3.3 | Resilience | Recovery | Restore the source and run again. | Sync completes and pending changes are applied once, without duplicates. | Not run |
