# Test report

Generated on 2026-12-10 from a local run on macOS (Python 3.12.16, Node 22.24.0). CI runs the same commands on every push and uploads the JUnit XML and HTML coverage reports as artifacts. They're on the **Actions** tab, under each run's artifacts.

| Suite | Tests | Passed | Failed | Coverage |
| --- | ---: | ---: | ---: | --- |
| Backend (pytest) | 123 | 123 | 0 | **99.1%** statements+branches (gate: 90%) |
| Frontend (vitest) | 66 | 66 | 0 | **95.9%** lines, 89.3% branches (gate: 85% / 80%) |

Static checks were also clean:
- `ruff check`, `ruff format --check` and `mypy --strict`: no issues in 55 files
- `oxlint --deny-warnings`, `prettier --check` and `tsc -b`: no issues
- `pip-audit` and `npm audit`: no known vulnerabilities

## Backend

```bash
cd backend
uv run pytest --cov
```

| Test module | Tests | What it covers |
| --- | ---: | --- |
| `test_auth_register` | 8 | registration, email normalisation, role cannot be self-assigned, duplicate email, password and field validation |
| `test_auth_login` | 9 | login, credential errors that don't reveal which field was wrong, `/auth/me`, missing, forged, expired and orphaned tokens, token lifetime |
| `test_events_create` | 14 | admin-only create, upper-cased unique codes (case-insensitive), validation of every field |
| `test_events_read` | 6 | only upcoming events, soonest first; an event drops off when it starts; sold-out events still listed; get by id; 404 |
| `test_events_search` | 17 | name, venue, category, inclusive date range, inclusive price range, combined filters, paging and total, invalid ranges |
| `test_events_update_delete` | 13 | partial update, keeping its own code, clashing with another event's code, seats not editable, 404, 403 |
| `test_events_seats_and_delete_policy` | 12 | add seats (admin, strict integer ≥ 1), reopening a sold-out event, delete blocked while confirmed bookings exist |
| `test_bookings_book` | 15 | booking record and price snapshot, sold out, ticket count must be a whole number ≥ 1, too many tickets, started events, seats unchanged on every rejection |
| `test_bookings_cancel` | 8 | cancelling returns the seats; double cancel; only the owner can cancel (404 for anyone else); event already started; `can_cancel`; my bookings |
| `test_booking_invariants` | 2 | **Hypothesis property test** (seats are conserved and never negative across random operation sequences) and a **10-thread race** for the last 5 seats |
| `test_migrations` | 1 | `alembic upgrade head` produces exactly the ORM schema |
| `test_cli` | 6 | `create-admin` and `seed` commands |
| `test_units` | 6 | race fallbacks on the unique index, UTC datetime and money column types |
| `test_app` / `test_errors` / `test_health` | 6 | CORS, audit logging without secrets, OpenAPI summaries, error contract, health check |

Coverage summary (the full table is in the CI artifact):

```
Name                                   Stmts   Miss Branch BrPart  Cover
src/booking/api/*                        122      0      6      0   100%
src/booking/services/auth.py              29      0      4      0   100%
src/booking/services/events.py            77      0     12      0   100%
src/booking/services/bookings.py          67      1     14      1    98%
src/booking/repositories/*               119      0     18      1    99%
src/booking/schemas/*                    141      0     10      0   100%
src/booking/db/*                          94      0     12      2    98%
TOTAL                                    915      3    100      6    99%
Required test coverage of 90.0% reached. Total coverage: 99.11%
```

## Frontend

```bash
cd frontend
npm run test:coverage
```

| Area | Test files | What it covers |
| --- | ---: | --- |
| Pure rules | 3 | when booking is blocked (sold out or started), ticket limits, seat labels, building search params, price and date formatting |
| API client | 1 | bearer token, error contract → `ApiError`, field errors, non-JSON responses, network failures, 204 |
| Auth | 2 | login and register validation, server errors shown in the right place, redirects, token storage |
| Routing | 2 | guards (visitor, expired session, non-admin), admin link visibility, logout, mobile menu, 404 |
| Events | 3 | dashboard search, filters, empty/error/paging states, card button states, booking dialog (stepper limits, total, success, refusal, Escape) |
| Bookings | 1 | list, status labels, cancel only when allowed, confirm-before-cancel, refusal message, empty state |
| Admin | 1 | table, create (with client and server validation), duplicate code, edit without seats, add seats, delete refusal |
| UI | 1 | dialog focus trap and close behaviour |

```
File               | % Stmts | % Branch | % Funcs | % Lines
All files          |    94.4 |    89.29 |   93.86 |   95.93
```

## Manual end-to-end check

Run against the real stack (seeded SQLite database, uvicorn and the Vite dev server) in Chrome:
- Logged in as the demo user.
- Filtered by category and price; the sold-out event shows a disabled "Sold out" button.
- Booked 2 Hamlet tickets: seats went from 10 to 8 and a confirmation toast appeared.
- Cancelled that booking in My Bookings: seats went back to 10 and the booking shows as struck-through "Cancelled".
- Logged in as admin and saw the management table.

The admin create, edit, add-seats and delete operations were also checked against the live API: a duplicate code returned 409, add seats returned the new total, edit saved the change, and delete returned 204.
