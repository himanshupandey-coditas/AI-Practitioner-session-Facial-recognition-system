# FaceGate

Entry control for a recruitment drive: active employees and candidates due that day get in; nobody else does.

**This is a demo of a production-style structure.** Face recognition, the gate barrier, the HRMS and the
applicant database are all simulated, and all people are made up. Do not load real personal or face data.

## Run it (Windows, Docker Desktop)

Start Docker Desktop, open PowerShell in this folder, then:

```powershell
docker run --rm -v "${PWD}:/w" -w /w python:3.13-slim python scripts/make_env.py
docker compose up --build
```

Open http://localhost:8000. User names are `admin`, `guard` and `recruiter`; their passwords are in `.env`.
Never commit `.env`.

Stop with `Ctrl+C`. To start again with fresh data: `docker compose down -v`.

## Try it

The demo clock starts at 15 February 2027, 09:00 IST, and then runs normally. An admin can change it.

1. As `guard`, open **Simulator**. Scan `E-0001` (admitted), `C-0015` (wrong day) and a stranger three times.
2. Scan someone as "A printed photo" (liveness failure).
3. In **Gate monitor**, ask to override the wrong-day refusal.
4. As `admin` (use a private browser window), approve it.
5. As `recruiter`, open **Dashboard** and **Arrivals**.
6. As `admin`, open **People** to reach each consent link. `C-0019`, `C-0020`, `E-0019` and `E-0020` have not consented yet.

To simulate changes in the source systems, edit the files in `mock_sources/data/`, then press **Sync now** in Admin.

## Tests

```powershell
docker compose run --rm app pytest
```

The tests use a separate `facegate_test` database and erase it. [Test traceability](docs/TEST_TRACEABILITY.md)
shows which of the 96 planned cases are automated and which stay manual.

## Layout

| Path | Module | User stories |
| --- | --- | --- |
| `app/modules/m1_data_sync` | Data sync | US-1.1 to 1.3 |
| `app/modules/m2_enrolment` | Enrolment and consent | US-2.1 to 2.4 |
| `app/modules/m3_recognition` | Face recognition (simulated) | US-3.1 to 3.3 |
| `app/modules/m4_decision` | Access decision | US-4.1 to 4.3 |
| `app/modules/m5_gate` | Gate control (simulated) | US-5.1 to 5.3 |
| `app/modules/m6_guard` | Guard console | US-6.1 to 6.3 |
| `app/modules/m7_audit` | Event and audit log | US-7.1 to 7.3 |
| `app/modules/m8_reporting` | Reporting and notices | US-8.1 to 8.4 |
| `app/modules/m9_admin` | Admin and security | US-9.1 to 9.3 |
| `app/web` | Screens (server-rendered HTML) | |
| `mock_sources` | Stand-in HRMS and applicant APIs | |

## Rules as built

- Candidates may enter from 60 minutes before the slot until the end of the interview day.
- A match needs a score of 0.85 or more; two records within 0.05 of each other go to the guard.
- A stranger or weak match alerts the guard after 2 retries. Other refusals alert at once.
- Every override needs a guard's reason and photo ID check, then an admin's approval.
- Inactive employees are never admitted.
- Refused captures are kept 7 days, candidate templates up to 24 hours after the visit, audit events 1 year.
- Age is not collected.

## Replacing the simulated parts

- **Face engine:** implement `FaceEngine` in `m3_recognition/engine.py`.
- **HRMS and applicant database:** implement `Source` in `m1_data_sync/adapters.py`.
- **Barrier:** replace the functions in `m5_gate/service.py` with a hardware driver.

## Not done yet (needed before real use)

- No HTTPS; the app listens on this computer only.
- Templates and captures are encrypted; other data, including audit events, is not field-encrypted.
- No limit on failed sign-ins, no password change, no key rotation and no database migrations.
- Two gate lanes are fixed; an admin cannot add or remove lanes.
- Module health is simulated with a switch, not measured.
- Notices appear in the app only.
- The consent wording is a draft that legal has not approved.

## Open points to decide

- The matcher holds templates for everyone enrolled, so it can say "wrong day". The spec says the gate list
  should hold only people due that day.
- A former employee who applies as a candidate counts as an inactive employee and is refused.
