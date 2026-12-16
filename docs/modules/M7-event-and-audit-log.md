# M7: Event and audit log

Stores the record of every attempt, override and data change.

**Workstream:** C. Core services · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Accept events from all modules
- Apply retention periods
- Give read access by role

**Handled elsewhere**

- Dashboards and exports (M8)

## Requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-10 | Log every attempt | Time, gate, result, reason, match score and any override stored | P0 |

## Rules and constraints

- Encrypt logs in transit and at rest.
- Keep images of refused people for 7 days only (proposed).
- Record every override, data change and report export.

## Interfaces

Field names are a starting proposal.

**Receives**

- Event (all modules)

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Event records | M8 | event type, time, source, person ID, result, reason, match score, override |

## Building it independently

Use this stand-in until the neighbouring modules are ready: replayed sample events.

## Done when

- [ ] Each attempt stores time, gate, result, reason, match score and any override.
- [ ] Duplicate events are stored once; late events keep their original time.
- [ ] Events are not lost while the network is down.
- [ ] Images past the retention period are deleted.

## Risks

- Face data breach.

## Open questions

- How long must audit records be kept?
