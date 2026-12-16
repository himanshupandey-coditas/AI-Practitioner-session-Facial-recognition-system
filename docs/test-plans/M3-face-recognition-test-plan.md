# M3: Face recognition: test plan and test cases

[All test plans](README.md) · Workstream: B. Gate

## Test plan

### Objective

Confirm that face recognition meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-3.1, US-3.2, US-3.3.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

Camera and gate server in lighting like the entrance.

### Test data

Consenting volunteers across skin tones, genders and ages, with glasses, beards, masks and head coverings; printed photos and phone screens. No real employee or candidate data is used.

### Entry criteria

- Interface contracts are agreed.
- The build is deployed to the test environment with its stand-ins.
- Test data is loaded.

### Exit criteria (proposed)

- Every P0 case has passed.
- No open critical or high defect.
- P1 failures have an owner and a fix date.

### Responsibilities

Workstream B writes and runs the module tests. A tester outside the workstream reviews the results.

### Risks

- Lab lighting may not match the entrance; repeat key tests on site.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-3.1 (P0)

As an employee, I want to be recognised quickly as I walk up, so that I enter without stopping or carrying anything new.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-3.1.1 | Positive | Enrolled employee is matched | Walk up to the camera. | Correct template ID and a score above threshold are returned. | Not run |
| TC-3.1.2 | Performance | Response time | Run at least 500 attempts (proposed sample). | 95% return in 1.4 seconds or less. | Not run |
| TC-3.1.3 | Negative | Person not enrolled | Present an unenrolled volunteer. | No confident match. | Not run |
| TC-3.1.4 | Performance | False accept rate | Compare unenrolled faces against the list; use at least 30,000 comparisons. | False accept rate is 0.01% or less. | Not run |
| TC-3.1.5 | Performance | First-attempt pass rate | Record first-attempt results for enrolled volunteers. | 97% or more pass first time. | Not run |

### US-3.2 (P0)

As a security guard, I want printed photos and phone screens to be rejected, so that nobody gets in by impersonating someone.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-3.2.1 | Security | Printed photo | Hold a printed photo of an enrolled person to the camera. | Liveness fails; guard is alerted. | Not run |
| TC-3.2.2 | Security | Phone screen photo | Show a photo on a phone. | Liveness fails; guard is alerted. | Not run |
| TC-3.2.3 | Security | Phone screen video | Play a video of an enrolled person. | Liveness fails; guard is alerted. | Not run |
| TC-3.2.4 | Positive | Real person with glasses | Present a genuine person wearing glasses. | Liveness passes. | Not run |

### US-3.3 (P0)

As a product manager, I want accuracy tested across different groups of people, so that nobody is refused unfairly.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-3.3.1 | Positive | Results by group | Run the match set and split results by each listed attribute. | Report shows pass and false accept rates for each group. | Not run |
| TC-3.3.2 | Boundary | Masks and head coverings | Test with and without each. | Difference is recorded and reviewed before launch. | Not run |
| TC-3.3.3 | Boundary | Lighting | Repeat at morning, midday and evening light. | Difference is recorded and reviewed before launch. | Not run |
