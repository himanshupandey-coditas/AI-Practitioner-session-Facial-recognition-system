# M4: Access decision: user stories

[All user stories](README.md)

## US-4.1 (P0)

As a candidate, I want to be admitted from 60 minutes before my interview slot, so that I can arrive early without queuing at the guard desk.

**Acceptance criteria**

- I am admitted from 60 minutes before the slot until the session ends.
- On any other date I am refused and sent to the guard.

## US-4.2 (P0)

As a security head, I want only active employees and candidates due that day to be admitted, so that strangers cannot enter.

**Acceptance criteria**

- Unknown faces and inactive employees are refused.
- A close match between two records goes to the guard.

## US-4.3 (P0)

As an employee, I want the gate to keep working when the source systems are unreachable, so that an outage does not leave me outside.

**Acceptance criteria**

- The gate server decides from its own daily list.
- The list works offline for at least one working day.
