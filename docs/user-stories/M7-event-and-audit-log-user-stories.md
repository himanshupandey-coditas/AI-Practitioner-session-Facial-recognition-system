# M7: Event and audit log: user stories

[All user stories](README.md)

## US-7.1 (P0)

As an auditor, I want every attempt recorded with its result and reason, so that I can reconstruct what happened.

**Acceptance criteria**

- Time, gate, result, reason, match score and any override are stored.

## US-7.2 (P0)

As an auditor, I want overrides, data changes and exports recorded, so that actions by staff are accountable.

**Acceptance criteria**

- Each record names who acted and when.

## US-7.3 (P0)

As a privacy officer, I want logs and images protected and removed on schedule, so that a breach exposes as little as possible.

**Acceptance criteria**

- Logs are encrypted in transit and at rest.
- Images of refused people are deleted after 7 days (proposed).
