# FaceGate modules

Nine modules that can be built in parallel once the interfaces between them are agreed. Each file covers scope, requirements, interfaces, stand-ins and completion checks. They come from the [product spec](../product-spec.md).

| Module | Purpose | Workstream | Requirements |
| --- | --- | --- | --- |
| [M1 Data sync](M1-data-sync.md) | Keeps FaceGate's person records in step with the HRMS and the applicant database. | A. People data | FR-01, FR-02 |
| [M2 Enrolment and consent](M2-enrolment-and-consent.md) | Gets written consent, checks photo quality, and manages the life of each face template. | A. People data | FR-03 |
| [M3 Face recognition](M3-face-recognition.md) | Checks that a real person is at the camera and finds the best match among enrolled faces. | B. Gate | FR-04, FR-05 |
| [M4 Access decision](M4-access-decision.md) | Decides whether the person at the gate may enter now, and records why not. | C. Core services | Rules and security needs |
| [M5 Gate control](M5-gate-control.md) | Operates the barrier and tells the person at the gate what to do. | B. Gate | FR-06, FR-07, FR-08 |
| [M6 Guard console](M6-guard-console.md) | Lets the guard resolve refusals quickly and admit people without face scanning. | D. User screens | FR-09, FR-11 |
| [M7 Event and audit log](M7-event-and-audit-log.md) | Stores the record of every attempt, override and data change. | C. Core services | FR-10 |
| [M8 Reporting and notifications](M8-reporting-and-notifications.md) | Shows how the drive is going and tells recruiters who has arrived. | D. User screens | FR-12, FR-13, FR-14 |
| [M9 Admin and security](M9-admin-and-security.md) | Controls who can use FaceGate, how it is set up and whether it is healthy. | C. Core services | Rules and security needs |

## Dependencies

```mermaid
flowchart TD
  M1[M1 Data sync] --> M2[M2 Enrolment and consent]
  M1 --> M4[M4 Access decision]
  M2 <--> M4
  M3[M3 Face recognition] --> M4
  M4 --> M5[M5 Gate control]
  M4 <--> M6[M6 Guard console]
  M4 --> M7[M7 Event and audit log]
  M7 --> M8[M8 Reporting and notifications]
  M9[M9 Admin and security]
```

Arrows show the main data flows. Events from all modules reach M7, M8 also reads interview slots from M1, and M9 serves every module.

## Interface contracts (proposed)

| Contract | From → to | Main fields |
| --- | --- | --- |
| Person record | M1 → M2, M4, M8 | person ID, type, status, photo, interview slot |
| Enrolment status | M2 → M4 | person ID, consent state, template ID, expiry |
| Template and match | M3 ↔ M2, M4 | template ID, liveness result, match score, gate, time |
| Gate command | M4 → M5 | gate, open or refuse, message, request ID |
| Exception and override | M4 ↔ M6 | request ID, reason, guard ID, action |
| Event | All → M7 | event type, time, source, person ID, result |
| Settings and roles | M9 → all | thresholds, gate list, role permissions |

The 2-second entry target is split as 1.4 seconds for M3, 0.1 for M4 and 0.5 for M5.

## Build order (proposed)

1. Week of 4 January 2027: agree the contracts and publish stand-ins.
2. 11 to 22 January: build in parallel, with M4 and M7 first.
3. 25 to 29 January: replace stand-ins and run end-to-end and spoof tests.
