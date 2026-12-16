# M9: Admin and security: test plan and test cases

[All test plans](README.md) · Workstream: C. Core services

## Test plan

### Objective

Confirm that admin and security meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-9.1, US-9.2, US-9.3.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

Admin screens with test accounts for each role; stand-in modules sending health signals.

### Test data

Test users: guard, recruiter, admin, and one with no role. No real employee or candidate data is used.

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

- A choice of identity provider may change sign-in tests.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-9.1 (P0)

As an administrator, I want to assign roles to users, so that each person sees only what their job needs.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-9.1.1 | Positive | Each role sees its screens | Sign in as guard, recruiter and admin. | Guard sees gate screens, recruiter sees candidate data, admin sees the full log. | Not run |
| TC-9.1.2 | Security | No role | Sign in as a user with no role. | No data is accessible. | Not run |
| TC-9.1.3 | Security | Direct address | As a guard, open an admin page by its address. | Access is denied. | Not run |

### US-9.2 (P0)

As an administrator, I want to manage gates and match thresholds, so that I can tune entry without a code change.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-9.2.1 | Positive | Change a threshold | Change the match threshold. | New value applies; record shows who and when. | Not run |
| TC-9.2.2 | Negative | Out-of-range value | Enter an impossible threshold. | Rejected with a message. | Not run |
| TC-9.2.3 | Security | Unauthorised change | Attempt the change as a guard. | Denied. | Not run |

### US-9.3 (P0)

As an IT operator, I want health alerts for every module, so that I can act before entry is blocked.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-9.3.1 | Resilience | Module outage | Stop one module's health signal. | Alert names the module. | Not run |
| TC-9.3.2 | Positive | Recovery | Restore the signal. | Alert clears. | Not run |
| TC-9.3.3 | Performance | Availability report | Generate the report for a test period with a known outage. | Availability matches the known value and is compared with 99.5%. | Not run |
