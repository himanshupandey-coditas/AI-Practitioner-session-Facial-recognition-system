# M9: Admin and security

Controls who can use FaceGate, how it is set up and whether it is healthy.

**Workstream:** C. Core services · **Build window (proposed):** 4 to 29 January 2027 · [All modules](README.md)

## Scope

**This module does**

- Manage sign-in and roles
- Manage gates and match thresholds
- Manage encryption keys
- Raise health alerts

**Handled elsewhere**

- Person records (M1)
- Attendance or payroll

## Requirements

No numbered requirement in the product spec maps here alone. This module delivers the security, settings and audit needs below.

## Rules and constraints

- Access is role-based.
- Encrypt face templates and logs in transit and at rest.
- Gate service availability is 99.5% or more in entry hours (proposed).

## Interfaces

Field names are a starting proposal.

**Receives**

- Health signals from each module

**Sends**

| Contract | To | Main fields |
| --- | --- | --- |
| Settings and roles | All modules | thresholds, gate list, role permissions |
| Event | M7 | setting and role changes |

## Building it independently

Use this stand-in until the neighbouring modules are ready: stand-in modules that send health signals.

## Done when

- [ ] Each role sees only what it is allowed to.
- [ ] A threshold change is logged with who made it.
- [ ] A simulated gate outage raises an alert.

## Risks

- Weak access control exposes face data.

## Open questions

- Should sign-in use the company's existing identity provider?
