# M6: Guard console: test plan and test cases

[All test plans](README.md) · Workstream: D. User screens

## Test plan

### Objective

Confirm that guard console meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-6.1, US-6.2, US-6.3.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

Guard console in a test environment with a stand-in refusal stream.

### Test data

Refusals of each reason type; people in the HRMS, the applicant database and neither. No real employee or candidate data is used.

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

- Test with real guards to find usability problems.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-6.1 (P0)

As a security guard, I want to see who was refused and why, so that I can resolve it quickly.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-6.1.1 | Positive | Refusal appears | Send a refusal. | Console shows reason, gate and time. | Not run |
| TC-6.1.2 | Boundary | Several refusals together | Send refusals from two lanes at once. | All appear, oldest first. | Not run |
| TC-6.1.3 | Security | Access control | Sign in as a recruiter and open the console. | Access is denied. | Not run |

### US-6.2 (P0)

As a security guard, I want to override after verifying identity, so that a genuine person is not turned away.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-6.2.1 | Positive | Valid override | Verify identity, choose a reason, confirm. | Gate opens; override stored with reason and guard ID. | Not run |
| TC-6.2.2 | Negative | Missing reason | Confirm without a reason. | Override cannot be saved. | Not run |
| TC-6.2.3 | Security | Person in neither database | Try to override for an unknown person. | Override is not available. | Not run |

### US-6.3 (P0)

As a person who has not consented to face scanning, I want to enter with a QR invite or employee ID, so that I am not disadvantaged.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-6.3.1 | Positive | QR invite | Present a valid QR invite. | Record is found; guard admits; entry logged. | Not run |
| TC-6.3.2 | Positive | Employee ID | Present an active employee ID. | Record is found; guard admits; entry logged. | Not run |
| TC-6.3.3 | Negative | Invalid or old invite | Present an invite for another date. | Guard sees it is not valid today; no entry. | Not run |
