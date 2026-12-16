# M2: Enrolment and consent: test plan and test cases

[All test plans](README.md) · Workstream: A. People data

## Test plan

### Objective

Confirm that enrolment and consent meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-2.1, US-2.2, US-2.3, US-2.4.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

Enrolment pages and service in a test environment; stand-in template function.

### Test data

Photos of consenting test volunteers: good, blurred, covered face and two faces. No real employee or candidate data is used.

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

- Consent wording must be approved by legal before testing with real people.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-2.1 (P0)

As a candidate, I want to receive a clear notice and give or refuse consent before my visit, so that I know how my face data will be used.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-2.1.1 | Positive | Candidate gives consent | Open the notice, read it, accept. | Consent is stored with date and notice version; enrolment continues. | Not run |
| TC-2.1.2 | Negative | Candidate refuses | Open the notice and refuse. | No template is created; the candidate is told about the non-face alternative. | Not run |
| TC-2.1.3 | Positive | Notice content | Review the notice shown. | It states purpose, retention and the non-face alternative. | Not run |
| TC-2.1.4 | Negative | No response | Leave the notice unanswered. | No template is created. | Not run |

### US-2.2 (P0)

As a candidate, I want to be told if my photo is unusable and why, so that I can send a better one before the interview day.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-2.2.1 | Negative | Blurred photo | Submit a blurred photo. | Rejected with the reason "blurred". | Not run |
| TC-2.2.2 | Negative | Two faces or covered face | Submit each in turn. | Each is rejected with a matching reason. | Not run |
| TC-2.2.3 | Positive | Replacement photo | After a rejection, submit a good photo. | Photo accepted and template created. | Not run |

### US-2.3 (P0)

As an employee, I want to withdraw consent at any time, so that I can stop using face entry.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-2.3.1 | Positive | Employee withdraws consent | Withdraw from the same place consent was given. | Template is deleted; withdrawal is logged. | Not run |
| TC-2.3.2 | Positive | Entry after withdrawal | Present at the gate, then at the guard desk with employee ID. | No face match; guard admits after the ID check. | Not run |
| TC-2.3.3 | Boundary | Effect on the daily list | Withdraw during entry hours, then present at the gate. | Template is no longer used for matching. | Not run |

### US-2.4 (P0)

As a privacy officer, I want candidate templates deleted after the visit, so that we do not keep face data longer than needed.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-2.4.1 | Positive | Expired template is deleted | Set a visit as ended; advance the test clock 24 hours. | Template is gone and the deletion is logged. | Not run |
| TC-2.4.2 | Boundary | Before expiry | Check 23 hours after the visit ends. | Deletion happens no later than 24 hours; record the actual time. | Not run |
| TC-2.4.3 | Negative | Deleted template cannot match | Present the same face after deletion. | No match is returned. | Not run |
| TC-2.4.4 | Resilience | Gate server copies | Delete while a gate server is offline, then reconnect it. | Its copy is removed on reconnection. | Not run |
