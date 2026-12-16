# M9: Admin and security: user stories

[All user stories](README.md)

## US-9.1 (P0)

As an administrator, I want to assign roles to users, so that each person sees only what their job needs.

**Acceptance criteria**

- Guards see gate screens, recruiters see candidate data and admins see the full log.

## US-9.2 (P0)

As an administrator, I want to manage gates and match thresholds, so that I can tune entry without a code change.

**Acceptance criteria**

- Each change records who made it and when.

## US-9.3 (P0)

As an IT operator, I want health alerts for every module, so that I can act before entry is blocked.

**Acceptance criteria**

- A simulated outage raises an alert naming the module.
- Availability in entry hours can be reported against 99.5% (proposed).
