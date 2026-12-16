# M3: Face recognition: user stories

[All user stories](README.md)

## US-3.1 (P0)

As an employee, I want to be recognised quickly as I walk up, so that I enter without stopping or carrying anything new.

**Acceptance criteria**

- Capture to match result takes 1.4 seconds or less for 95% of attempts (proposed).

## US-3.2 (P0)

As a security guard, I want printed photos and phone screens to be rejected, so that nobody gets in by impersonating someone.

**Acceptance criteria**

- A spoof attempt fails the liveness check.
- The guard is alerted to a possible spoof.

## US-3.3 (P0)

As a product manager, I want accuracy tested across different groups of people, so that nobody is refused unfairly.

**Acceptance criteria**

- Results are reported by skin tone, gender, age, glasses, beard, mask and head covering.
- Gaps are reviewed before launch.
