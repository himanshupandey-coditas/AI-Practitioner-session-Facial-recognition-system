# M1: Data sync: user stories

[All user stories](README.md)

## US-1.1 (P0)

As an HR administrator, I want new joiners and leavers to reach FaceGate automatically, so that only current employees can enter.

**Acceptance criteria**

- A joiner or leaver in the HRMS is reflected within 15 minutes.
- A leaver is marked inactive and no longer admitted.

## US-1.2 (P0)

As a recruiter, I want new, moved and cancelled interviews to sync automatically, so that candidates are admitted on the right day without manual work.

**Acceptance criteria**

- A change in the applicant database is reflected within 15 minutes.
- A cancelled interview removes entry access for that slot.

## US-1.3 (P0)

As a system administrator, I want to be alerted when a sync fails, so that I can fix it before people are refused at the gate.

**Acceptance criteria**

- A failed or partial run raises an alert with the source and reason.
- The last good data stays in use.
