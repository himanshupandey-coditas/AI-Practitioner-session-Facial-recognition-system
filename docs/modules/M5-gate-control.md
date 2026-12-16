# M5: Gate control

Operates the barrier and tells the person at the gate what to do.

**Workstream:** B. Gate · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Open for one person and close after passage
- Raise a tailgating alert
- Show Enter or See the guard

**Handled elsewhere**

- Deciding who may enter (M4)
- Controlling exit with face recognition

## Requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-06 | Control the gate | One decision admits one person; the barrier closes after passage | P0 |
| FR-07 | Detect tailgating | A second person following raises an alert | P0 |
| FR-08 | Show feedback at the gate | Screen shows Enter or See the guard, with no other personal data | P0 |

## User stories

### US-5.1 (P0)

As a security head, I want each decision to admit only one person, so that nobody can follow someone in.

**Acceptance criteria**

- The barrier closes after one person passes.
- A second person following raises an alert.

### US-5.2 (P0)

As a person at the gate, I want a plain message telling me to enter or see the guard, so that I know what to do without my details being shown.

**Acceptance criteria**

- The screen shows Enter or See the guard only.

### US-5.3 (P0)

As a building safety officer, I want the barrier to release on a fire alarm or power loss, so that people can always get out.

**Acceptance criteria**

- The barrier releases in both cases.
- Exit never depends on face recognition.

## Rules and constraints

- The gate stays closed if FaceGate fails.
- A fire alarm or power loss releases the barrier.
- The screen shows no other personal data.

## Interfaces

Field names are a starting proposal.

**Receives**

- Gate command (M4)
- Fire alarm and power signals

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Event | M7 | gate opened, passage, tailgating alert, hardware fault |

## Building it independently

Use this stand-in until the neighbouring modules are ready: scripted open and refuse commands against one barrier or a simulator.

## Done when

- [ ] One open command admits one person.
- [ ] A second person following raises an alert.
- [ ] A fire alarm and a power cut each release the barrier.
- [ ] The gate acts within 0.5 seconds of the command (proposed).

## Risks

- Peak-hour queues if there are too few lanes.
- Building fire-safety approval is needed.

## Open questions

- How many lanes can the entrance take?
- What is the peak number of arrivals per hour?
