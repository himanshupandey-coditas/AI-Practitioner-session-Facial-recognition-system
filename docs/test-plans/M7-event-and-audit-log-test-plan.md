# M7: Event and audit log: test plan and test cases

[All test plans](README.md) · Workstream: C. Core services

## Test plan

### Objective

Confirm that event and audit log meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-7.1, US-7.2, US-7.3.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

Log store in a test environment with an event replay tool and controllable clock.

### Test data

Sample events of every type, including duplicates and late arrivals. No real employee or candidate data is used.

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

- Retention periods for audit records are still open.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-7.1 (P0)

As an auditor, I want every attempt recorded with its result and reason, so that I can reconstruct what happened.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-7.1.1 | Positive | Attempt is stored | Send one admitted and one refused attempt. | Time, gate, result, reason, match score and any override are stored. | Not run |
| TC-7.1.2 | Boundary | Duplicate event | Send the same event twice. | Stored once. | Not run |
| TC-7.1.3 | Resilience | Late event | Send an event after a network outage. | Stored with its original time; nothing lost. | Not run |

### US-7.2 (P0)

As an auditor, I want overrides, data changes and exports recorded, so that actions by staff are accountable.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-7.2.1 | Positive | Override recorded | Perform an override. | Record names the guard and time. | Not run |
| TC-7.2.2 | Positive | Data change and export | Change a setting and export a report. | Both records name who acted and when. | Not run |
| TC-7.2.3 | Security | Tampering | Try to edit or delete an audit record as an admin. | Not permitted (proposed control). | Not run |

### US-7.3 (P0)

As a privacy officer, I want logs and images protected and removed on schedule, so that a breach exposes as little as possible.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-7.3.1 | Security | Encryption | Inspect stored data and network traffic. | Logs are encrypted in transit and at rest. | Not run |
| TC-7.3.2 | Positive | Image retention | Advance the clock past 7 days. | Images of refused people are deleted. | Not run |
| TC-7.3.3 | Security | Role access | Request logs with a guard or recruiter role. | Full log is not returned. | Not run |
