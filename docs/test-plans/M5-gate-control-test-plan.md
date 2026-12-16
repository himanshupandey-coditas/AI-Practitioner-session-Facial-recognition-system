# M5: Gate control: test plan and test cases

[All test plans](README.md) · Workstream: B. Gate

## Test plan

### Objective

Confirm that gate control meets its user stories before it joins the other modules.

### Scope

**In scope:** user stories US-5.1, US-5.2, US-5.3.

**Out of scope:** the internal behaviour of other modules, which stand-ins replace.

### Approach and schedule (proposed)

| Stage | When | What |
| --- | --- | --- |
| Module testing | 11 to 22 January 2027 | Run these cases against stand-ins |
| Integration | 25 to 29 January 2027 | Rerun with real neighbouring modules |
| Pilot check | 1 to 12 February 2027 | Repeat P0 cases that apply on site |

### Environment

One barrier or a simulator, with gate screen and simulated fire alarm and power signals.

### Test data

Scripted open and refuse commands; two testers for tailgating. No real employee or candidate data is used.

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

- Fire and power tests need building safety approval and supervision.

## Test cases

Priority follows the user story. Status starts as Not run.

### US-5.1 (P0)

As a security head, I want each decision to admit only one person, so that nobody can follow someone in.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-5.1.1 | Positive | Single passage | Send one open command; one person walks through. | Barrier opens and closes after passage. | Not run |
| TC-5.1.2 | Security | Tailgating | A second person follows closely. | Alert is raised and logged. | Not run |
| TC-5.1.3 | Negative | Open but nobody passes | Send open and do not walk through. | Barrier closes after a set wait (value to be agreed). | Not run |
| TC-5.1.4 | Performance | Response time | Time 100 commands (proposed sample). | Gate acts within 0.5 seconds. | Not run |

### US-5.2 (P0)

As a person at the gate, I want a plain message telling me to enter or see the guard, so that I know what to do without my details being shown.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-5.2.1 | Positive | Admitted message | Send an open command. | Screen shows Enter only. | Not run |
| TC-5.2.2 | Positive | Refused message | Send a refuse command. | Screen shows See the guard only. | Not run |
| TC-5.2.3 | Security | No personal data | Check the screen for every command type. | No name, ID, photo or reason is shown. | Not run |

### US-5.3 (P0)

As a building safety officer, I want the barrier to release on a fire alarm or power loss, so that people can always get out.

| ID | Type | Scenario | Steps | Expected result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-5.3.1 | Resilience | Fire alarm | Trigger the alarm signal. | Barrier releases. | Not run |
| TC-5.3.2 | Resilience | Power loss | Cut power. | Barrier releases. | Not run |
| TC-5.3.3 | Positive | Exit | Leave through the barrier with FaceGate stopped. | Exit is possible without face recognition. | Not run |
| TC-5.3.4 | Resilience | Return to normal | Clear the alarm and restore power. | Barrier returns to closed. | Not run |
