# M4: Access decision: test plan and test cases

[All test plans](README.md) · Workstream: C. Core services

## Test plan

### Objective

Confirm that access decision meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-4.1, US-4.2, US-4.3.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

Decision service with a controllable clock; stand-ins for match results, gate and source systems.

### Test data

A daily list with active and inactive employees and candidates on different dates and slots. No real employee or candidate data is used.

### Entry criteria

- Interface contracts are agreed.
- The build is deployed to the test environment with its stand-ins.
- Test data is loaded.

### Exit criteria (proposed)

- Every P0 case has passed.
- No open critical or high defect.
- P1 failures have an owner and a fix date.

### Responsibilities

Workstream C writes and runs the module tests. A tester outside the workstream reviews the results.

### Risks

- Test clock and time zone must match the gate server.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-4.1 (P0)

As a candidate, I want to be admitted from 60 minutes before my interview slot, so that I can arrive early without queuing at the guard desk.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-4.1.1 | Boundary | Exactly 60 minutes early | Set the clock to slot minus 60 minutes; send a match. | Gate command is open. | Not run |
| TC-4.1.2 | Boundary | 61 minutes early | Set the clock to slot minus 61 minutes. | Refused with a time reason; exception sent to the guard. | Not run |
| TC-4.1.3 | Negative | Wrong date | Send a match on the day before the interview. | Refused with a wrong-date reason. | Not run |
| TC-4.1.4 | Boundary | After the session ends | Send a match after the session end. | Refused and sent to the guard. | Not run |

### US-4.2 (P0)

As a security head, I want only active employees and candidates due that day to be admitted, so that strangers cannot enter.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-4.2.1 | Negative | Unknown face | Send a no-match result. | Refused. | Not run |
| TC-4.2.2 | Negative | Inactive employee | Send a match for an inactive employee. | Refused. | Not run |
| TC-4.2.3 | Boundary | Close match between two records | Send two near-equal scores. | Not admitted automatically; sent to the guard. | Not run |
| TC-4.2.4 | Positive | Active employee | Send a confident match. | Open command with request ID; event is logged. | Not run |
| TC-4.2.5 | Performance | Decision time | Run 500 decisions (proposed sample). | Each takes 0.1 seconds or less. | Not run |

### US-4.3 (P0)

As an employee, I want the gate to keep working when the source systems are unreachable, so that an outage does not leave me outside.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-4.3.1 | Resilience | Source systems unreachable | Disconnect the HRMS and applicant database; send matches. | Decisions continue from the local list. | Not run |
| TC-4.3.2 | Resilience | One working day offline | Keep the server offline for a working day. | Listed people are still admitted correctly. | Not run |
| TC-4.3.3 | Negative | Decision service fails | Stop the service and attempt entry. | Gate stays closed; guards check identity manually. | Not run |
