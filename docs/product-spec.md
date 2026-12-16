# FaceGate: Product Spec for Recruitment Drive Entry Access

Dec 8, 2026 · Himanshu

## Product summary

FaceGate opens the shared office entrance only for current employees and for candidates with an interview that day. A camera captures a face, the system matches it against enrolled photos, and the gate opens or stays shut. It removes the need to issue temporary IDs or access cards during a month-long recruitment drive.

**Problem.** Employees and a large daily volume of candidates use one entrance. Manual ID and temporary access provisioning cannot keep up, so queues build and unauthorised people can slip in.

**Solution.** Photos of employees come from the HRMS. Photos of candidates come from the applicant database. Both feed one daily list of authorised faces used at the gate.

| User | What they need |
| --- | --- |
| Employee | Walk in without delay or a new step |
| Candidate | Enter on the interview day with nothing to collect |
| Security guard | See who was refused and why, and resolve it quickly |
| Recruitment team | Know who has arrived and who has not |
| Admin and IT | Manage gates, data, access rules and audit records |

**Value.** Faster entry, no temporary badges, a complete entry record, and live arrival data for recruiters.

## Goals, metrics and scope

The release succeeds if authorised people enter in about 2 seconds and unauthorised people do not enter. All targets below are proposals to confirm in the pilot.

| Metric | Proposed target |
| --- | --- |
| Time from face capture to gate decision | 2 seconds or less for 95% of attempts |
| Authorised people passing on the first attempt | 97% or more |
| False accept rate (wrong person let in) | 0.01% or less |
| Attempts needing a guard | Under 3% |
| Gate service availability in entry hours | 99.5% or more |
| Candidates with a usable photo before interview day | 98% or more |

**In scope**

- Face match, liveness check and gate control at the shared entrance
- Daily sync from HRMS and the applicant database
- Guard console for exceptions
- Reports and audit log

**Out of scope for the first release**

- Visitors, vendors, delivery staff and contractors not held in the HRMS
- Attendance or payroll calculation
- Internal doors and floor-level access
- Interview scheduling

**Assumptions**

- The applicant database holds one recent, clear photo and an interview date for each candidate.
- The entrance can take a turnstile or flap barrier that admits one person per decision.
- A guard is present throughout entry hours.
- Exit is never controlled by face recognition.

## Flow diagrams

Three flows describe the product: where data moves, how the gate decides, and how a candidate is enrolled.

### System and data flow

```mermaid
flowchart TD
  H[HRMS<br/>Employee photo and status] --> S[Sync and enrolment service<br/>Checks consent and photo quality, creates face templates]
  A[Applicant database<br/>Photo and interview slot] --> S
  C[Door camera<br/>Captures one face] --> L[Liveness check<br/>Rejects photos and screens]
  S --> D[Daily authorised list<br/>Employees and today's candidates]
  L --> M[Match and rules engine<br/>Runs on a server at the gate]
  D --> M
  M --> G[Gate controller<br/>Opens for one person]
  M --> E[Event and audit log<br/>Every attempt and override]
  E --> R[Console and reports<br/>Guard, recruiter, admin]
```

The gate server holds its own copy of the daily list, so entry continues if the link to HRMS or the applicant database drops.

### Entry decision

```mermaid
flowchart TD
  A[Camera captures a face] --> B{Live person?}
  B -- no --> X[Stay closed<br/>Alert guard: possible spoof]
  B -- yes --> C{Confident match?}
  C -- no --> Y[Stay closed, allow 2 retries<br/>Then go to the guard desk]
  C -- yes --> D{Active employee?}
  D -- yes --> O[Open gate for one person]
  D -- no --> F{Candidate due now?}
  F -- yes --> O
  F -- no --> Z[Stay closed<br/>Wrong day, time or status]
  O --> G[Log result, reason and time]
  X --> G
  Y --> G
  Z --> G
```

Any failed check leaves the gate closed. Only a guard can override, and each override needs a reason.

### Candidate enrolment

```mermaid
sequenceDiagram
  participant R as Recruiter
  participant C as Candidate
  participant F as FaceGate
  R->>F: Schedule interview
  F->>C: Send notice and consent
  C->>F: Consent and confirm photo
  F->>F: Check photo, retake if poor
  F->>F: Enrol for interview date
  C->>F: Enter at gate on the day
  F->>F: Delete face data on expiry
  Note over R,F: No consent or no usable photo: the guard checks the invite and a photo ID instead.
```

Enrolment happens before the interview day, so photo problems surface early rather than in the queue.

## Functional requirements

P0 items are needed before the drive starts; P1 items can follow during the pilot or the drive.

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-01 | Sync employees from HRMS | Joiners and leavers reflected within 15 minutes | P0 |
| FR-02 | Sync candidates from the applicant database | New, moved and cancelled interviews reflected within 15 minutes | P0 |
| FR-03 | Validate enrolment photos | Blurred, multi-face or covered-face photos flagged with a reason | P0 |
| FR-04 | Detect and match a face at the gate | Decision shown within the 2-second target | P0 |
| FR-05 | Liveness and anti-spoofing | Printed photos and phone screens are refused in testing | P0 |
| FR-06 | Control the gate | One decision admits one person; the barrier closes after passage | P0 |
| FR-07 | Detect tailgating | A second person following raises an alert | P0 |
| FR-08 | Show feedback at the gate | Screen shows Enter or See the guard, with no other personal data | P0 |
| FR-09 | Guard console | Guard sees the refusal reason, verifies identity and records an override | P0 |
| FR-10 | Log every attempt | Time, gate, result, reason, match score and any override stored | P0 |
| FR-11 | Non-face alternative | Guard checks a QR invite or employee ID against the same records | P0 |
| FR-12 | Reports and export | Daily summary, entry log and exceptions, exportable as CSV | P0 |
| FR-13 | Candidate arrival notice | Recruiter is notified when a candidate enters | P1 |
| FR-14 | No-show list | Candidates not arrived 30 minutes after their slot are listed | P1 |

### Business rules

- An employee is authorised while HRMS status is active.
- A candidate is authorised only on the interview date, from 60 minutes before the slot until the session ends.
- A person in both databases is treated as an employee.
- A close match between two records is not a match; the guard decides.
- Overrides apply only to people found in HRMS or the applicant database. Nobody else is admitted.
- If FaceGate fails, the gate stays closed and guards check identity manually.
- A fire alarm or power loss releases the barrier so people can always get out.

## Non-functional requirements and privacy

Face data is the main risk in this product, so consent, retention and a non-face alternative are launch conditions.

| Area | Requirement |
| --- | --- |
| Throughput | Size lanes from peak arrivals. At an assumed 4 seconds per person, one lane passes about 900 people an hour |
| Resilience | Gate server works without internet for at least one working day |
| Security | Encrypt face templates and logs in transit and at rest; role-based access |
| Data minimisation | Gate list holds only active employees and candidates due that day |
| Images of refused people | Keep only for incident review, for 7 days (proposed) |
| Candidate retention | Delete templates within 24 hours of the drive visit ending (proposed) |
| Fairness | Test accuracy across skin tones, genders, ages, glasses, beards, masks and head coverings |
| Audit | Record every override, data change and report export |

### Legal position in India

This assumes the office is in India; it is not legal advice. Source: [K&S Partners guide to facial recognition compliance](https://ksandk.com/data-protection-and-data-privacy/facial-recognition-technology-india-business-compliance/).

- Until 13 May 2027, the IT Act's SPDI Rules treat biometrics as sensitive data and require written consent before collection.
- Core duties under the Digital Personal Data Protection (DPDP) Act on consent, notice, security, individual rights and erasure are scheduled to start on 13 May 2027.
- Under DPDP, consent must be specific, informed and as easy to withdraw as to give.
- Employee processing may qualify as an employment-related legitimate use, but this is untested. The source does not address job applicants.
- The source recommends a non-face alternative where practicable, and human review where a match affects access.

Plan for written consent from both groups and design to DPDP from the start. Legal must confirm this before any photo is processed.

## Reporting screens

Four screens cover live operations and reporting: see the [FaceGate reporting screen mockups](../screens/README.md), which use sample data.

| Screen | Main user | Question it answers | Key content |
| --- | --- | --- | --- |
| Drive dashboard | Recruitment lead, admin | How is today going? | Admitted, candidate arrivals, refusals by reason, hourly volume, panel view |
| Gate monitor | Security guard | Who needs help now? | Lane health, refused person, override action, latest attempts |
| Entry log | Admin, auditor | What happened at a given time? | Filters, every attempt, who decided, CSV export |
| Exceptions | Security, HR, recruitment | What must be fixed? | Follow-up queue, overrides, poor photos for tomorrow |

Guards see gate screens, recruiters see candidate data only, and admins see the full log.

## Roadmap

The proposed plan puts a one-month drive live from 15 February 2027. The dates are assumptions until the drive date is fixed.

```mermaid
gantt
  title Proposed roadmap
  dateFormat YYYY-MM-DD
  axisFormat %d %b
  0. Discovery and legal     :2026-12-14, 2027-01-01
  1. Vendor and integration  :2027-01-04, 2027-01-30
  2. Pilot with employees    :2027-02-01, 2027-02-13
  3. Recruitment drive       :2027-02-15, 2027-03-15
  4. Close-out and deletion  :2027-03-15, 2027-04-01
```

| Phase | Main deliverables | Exit gate |
| --- | --- | --- |
| 0. Discovery and legal | Volumes, entrance survey, data audit, consent notice, privacy assessment | Legal sign-off and budget approved |
| 1. Vendor and integration | Vendor selection, HRMS and applicant sync, gate hardware, console, reports | End-to-end test passes, including spoof tests |
| 2. Pilot with employees | One lane, existing process kept in parallel, threshold tuning | Metric targets met for 5 working days |
| 3. Recruitment drive | All lanes live, daily review, on-site support | Drive complete |
| 4. Close-out and deletion | Candidate data deleted, results review, decision on keeping it for employees | Deletion confirmed in the audit log |

The build window is short. It assumes buying a proven face-recognition and gate product rather than building matching in-house. After 13 May 2027, any continued use needs a check against DPDP duties.

## Risks, dependencies and open questions

The largest risks are poor candidate photos, queues at peak time and consent.

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Old or poor candidate photos | Genuine candidates refused | Check at upload, request retakes the day before |
| Peak-hour queue | Late interviews | Stagger slots, size lanes, separate guard desk |
| Spoofing or tailgating | Unauthorised entry | Liveness check, one-person barrier, guard presence |
| Uneven accuracy across groups | Unfair refusals | Test in pilot, tune thresholds, quick guard route |
| Consent refused or withdrawn | Person cannot use face entry | QR invite or ID check by guard |
| System or network outage | Entrance blocked | Local gate server, manual verification plan |
| Face data breach | Legal and trust damage | Encryption, short retention, access control, incident plan |

**Dependencies:** HRMS and applicant database APIs, barrier and camera installation, building fire-safety approval, legal sign-off.

### Open questions

- [ ] When does the drive start, and what is the peak number of arrivals per hour?
- [ ] How many lanes can the entrance take?
- [ ] Does the applicant database already hold photos, and with what consent?
- [ ] How do visitors, vendors and delivery staff enter, given the gate refuses them?
- [ ] Are candidates under 18 possible? If so, legal needs a separate consent route.
- [ ] Does the product stay for employees after the drive?
