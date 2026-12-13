# Ticketly: Event Ticket Booking System

## Live demo

- **Frontend:** [Open Ticketly](https://ticketly-shrinkhala.onrender.com)
- **Backend API:** [Swagger documentation](https://ticketly-api-izuh.onrender.com/docs)
- **API health:** [Health check](https://ticketly-api-izuh.onrender.com/api/health)

This is a public demo hosted on Render's free tier. The backend may take time to start after inactivity, and SQLite data may reset on restart or redeployment. Use dummy data only.

A full-stack event ticket booking app built test-first for the Incubyte TDD kata.

Users register, browse and search upcoming concerts, conferences, matches and plays, book tickets, and cancel their bookings before an event starts. Admins create, edit and delete events and add seats.

- **Backend:** FastAPI + SQLAlchemy 2 + Alembic, on SQLite (Postgres-ready), with JWT authentication
- **Frontend:** React 19 + TypeScript + Tailwind CSS v4 single-page app
- **Quality:** 123 backend tests at 99% coverage, 66 frontend tests at 96% line coverage, mypy and TypeScript in strict mode, CI on every push

![Events dashboard](docs/screenshots/02-events.jpg)

## Contents

- [Features](#features)
- [Architecture](#architecture)
- [Running locally](#running-locally)
- [API reference](#api-reference)
- [Business rules and where they are tested](#business-rules-and-where-they-are-tested)
- [Design decisions](#design-decisions)
- [Testing](#testing)
- [Screenshots](#screenshots)
- [My AI Usage](#my-ai-usage)
- [Limitations and next steps](#limitations-and-next-steps)

## Features

**For everyone (logged in)**
- Register and log in. Passwords are hashed with bcrypt and sessions use JWT bearer tokens.
- A dashboard of upcoming events with live seat counts, soonest first.
- Search by name as you type. Filter by category, venue, date range and price range, with paging.
- A "Book" button on every event that opens a ticket picker with a live total. The button is disabled, with the reason shown, when the event is **sold out** or **has started**.
- **My Bookings**: every booking with its ticket count, price snapshot and status. "Cancel" appears only while a booking can still be cancelled, and asks for confirmation first.

**For admins**
- Create, edit and delete events. Event codes are unique, and an event that still has confirmed bookings cannot be deleted.
- Add seats to any event, which also reopens sold-out events.

**Throughout**
- Responsive from phone to desktop, with dark mode.
- Accessible: labelled fields with announced errors, focus-trapped dialogs and full keyboard support.
- Loading, empty and error states on every page.

## Architecture

```
frontend/ (React SPA)                                backend/ (FastAPI)
┌──────────────────────────────┐   /api (JSON)   ┌───────────────────────────────────────────────┐
│ routes ─ guards ─ pages      │ ──────────────▶ │ api/routers   thin HTTP layer, input schemas  │
│ features/{auth,events,       │   Bearer JWT    │     │ Depends()                               │
│   bookings,admin}            │                 │ services      business rules (no HTTP, no SQL)│
│ api/client.ts (one fetch     │ ◀────────────── │     │                                         │
│   wrapper, ApiError)         │  {error:{code,  │ repositories  the only code that builds SQL   │
│ TanStack Query cache         │  message,...}}  │     │                                         │
└──────────────────────────────┘                 │ db (SQLAlchemy models, Alembic migrations)    │
                                                 │ core: settings · tokens · errors · clock      │
                                                 └───────────────────────────────────────────────┘
```

- **Layered backend, dependencies passed in from outside.** Routers only parse and validate input. Services hold the rules and receive their repositories and a `Clock` through their constructors. Repositories are the only code that builds SQL. The services never import FastAPI, and they are unit-tested with small fake repositories.
- **One error contract.** Every failure is returned as `{"error": {"code", "message", "details"}}`. Services raise domain errors such as `InsufficientSeatsError` and `EventCodeTakenError`, and a single handler maps each one to its HTTP status. The SPA turns these into `ApiError` and shows the message where it belongs.
- **Injectable clock.** "Has the event started?" and token expiry both read time from a `Clock`, so the tests can freeze and advance time deterministically.

## Running locally

**Prerequisites:** [uv](https://docs.astral.sh/uv/) (installs Python 3.12 for you) and Node.js 22. Nothing else is needed, since the database is a local SQLite file.

### 1. Backend (http://localhost:8000)

```bash
cd backend
uv sync                                    # create the virtualenv and install the pinned dependencies
uv run alembic upgrade head                # create the database schema (booking.db)
uv run python -m booking.cli seed          # optional: demo accounts, 12 events and 2 bookings
uv run uvicorn --factory booking.main:create_app --reload --port 8000
```

Interactive API docs are at http://localhost:8000/docs.

To create your own admin account (the API never grants the admin role):

```bash
uv run python -m booking.cli create-admin --email you@example.com --password 'yourPass1' --name 'Your Name'
```

### 2. Frontend (http://localhost:5173)

```bash
cd frontend
npm ci
npm run dev        # proxies /api to http://localhost:8000
```

Open http://localhost:5173 and log in with a seeded account:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@demo.dev` | `admin1234` |
| User | `user@demo.dev` | `user1234` |

### Configuration

Every setting has a safe local default. See [`.env.example`](.env.example) for the documented list.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./booking.db` | Any SQLAlchemy URL. Postgres works unchanged. |
| `JWT_SECRET` | dev-only value | Secret used to sign tokens. **Set this in production** (at least 32 characters). |
| `JWT_EXPIRES_MINUTES` | `60` | Token lifetime. |
| `BCRYPT_ROUNDS` | `12` | Password hashing cost. |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated browser origins allowed to call the API. |
| `LOG_LEVEL` | `INFO` | Log level for the backend. |
| `VITE_API_URL` | *(empty)* | Frontend only: the API's origin when it isn't proxied. |

## API reference

Every route except register, login and health needs `Authorization: Bearer <token>`.

| Method | Path | Who | Success | Notable errors |
| --- | --- | --- | --- | --- |
| POST | `/api/auth/register` | anyone | 201 user | 409 `EMAIL_TAKEN`, 422 |
| POST | `/api/auth/login` | anyone | 200 `{access_token, user}` | 401 `INVALID_CREDENTIALS` |
| GET | `/api/auth/me` | user | 200 user | 401 |
| GET | `/api/events` | user | 200 upcoming events, soonest first | 401 |
| GET | `/api/events/search` | user | 200 `{items, total, limit, offset}` | 422 for invalid ranges or paging |
| GET | `/api/events/{id}` | user | 200 event | 404 `EVENT_NOT_FOUND` |
| POST | `/api/events` | admin | 201 event | 409 `EVENT_CODE_TAKEN`, 403, 422 |
| PUT | `/api/events/{id}` | admin | 200 event (partial update) | 409 `EVENT_CODE_TAKEN`, 404, 422 |
| DELETE | `/api/events/{id}` | admin | 204 | 409 `EVENT_HAS_BOOKINGS`, 404 |
| POST | `/api/events/{id}/add-seats` | admin | 200 event | 404, 422 |
| POST | `/api/events/{id}/book` | user | 201 booking | 409 `INSUFFICIENT_SEATS` / `EVENT_STARTED`, 404, 422 |
| GET | `/api/bookings/me` | user | 200 my bookings, newest first | 401 |
| POST | `/api/bookings/{id}/cancel` | owner | 200 booking | 409 `ALREADY_CANCELLED` / `EVENT_STARTED`, 404 `BOOKING_NOT_FOUND` |
| GET | `/api/health` | anyone | 200 `{"status": "ok"}` | none |

Search parameters (all optional, combined with AND):
- `q`: name, case-insensitive substring
- `venue`: case-insensitive substring
- `category`: one of `concert|conference|sports|theatre|other`
- `date_from`, `date_to`: inclusive whole days, UTC
- `price_min`, `price_max`: inclusive
- `limit`: 1 to 100, default 20
- `offset`

Money is always a decimal string (`"49.99"`) and times are ISO 8601 in UTC (`"2027-02-14T14:30:00Z"`).

## Business rules and where they are tested

| Rule from the brief | Enforced by | Tests |
| --- | --- | --- |
| Unique event code on add **and** update, with a clear error | pre-check in `EventService`, plus a unique index for concurrent requests | `test_events_create`, `test_events_update_delete`, `test_units` |
| Ticket count is a whole number ≥ 1, never more than the seats available, and **seats don't change** on rejection | strict schema (`"2"`, `1.5` and `true` are rejected) and an atomic guarded `UPDATE` | `test_bookings_book` |
| An event that has started cannot be booked | the same guarded `UPDATE` (`starts_at > now`) | `test_bookings_book::test_an_event_that_has_started_cannot_be_booked` |
| Booking record: user, event, tickets, total = price at booking time × tickets, booked_at, status | `Booking` model with a `unit_price` snapshot | `test_booking_reserves_seats…`, `test_later_price_changes_do_not_alter_existing_bookings` |
| Cancellation: only the booker, only before the event starts, returns the seats, never twice | ownership is part of the lookup, plus a guarded status flip | `test_bookings_cancel` |
| Seats are never oversold, even under concurrent requests | a single conditional `UPDATE … WHERE seats_available >= n` | `test_booking_invariants` (property test and thread race) |

## Design decisions

- **Atomic seat changes instead of read-then-write.** Booking runs `UPDATE events SET seats_available = seats_available - n WHERE id = ? AND seats_available >= n AND starts_at > now`. If that matches no row, the event is re-read only to explain *why*. Two people racing for the last seat can't both win, and a threaded test proves it.
- **Cancelling is idempotent under races.** The status changes with `UPDATE … WHERE status = 'confirmed'`, so only the request that actually flips it returns the seats.
- **Price snapshot.** Each booking stores `unit_price` and `total_price`, so a later price change never rewrites what a customer paid.
- **Someone else's booking returns 404, not 403.** This avoids confirming that a booking id exists. Admins can't cancel other people's bookings either, because the brief says *only the user who made it*.
- **Deleting an event with confirmed bookings is refused (409)** rather than silently discarding paid tickets. Once every booking is cancelled, the event (and those cancelled bookings) can be deleted.
- **Seats are not editable through `PUT`.** They only change through bookings, cancellations and add-seats, which keeps the conservation rule true. The update schema forbids unknown fields, so a client that tries gets a clear 422 instead of a silent no-op.
- **Money is stored as integer cents** and returned as a decimal string. There is no float rounding anywhere, and SQLite needs no decimal type.
- **Timezone-aware datetimes everywhere.** A custom column type stores UTC and rejects naive datetimes, because SQLite would otherwise drop the timezone.
- **Admins are created from the CLI.** No API route can grant the admin role.
- **The UI repeats rules only to give fast feedback.** The API always has the final say, and the frontend shows the API's own error message.

## Testing

```bash
# backend: lint, types, tests with branch coverage (fails under 90%)
cd backend && uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest --cov

# frontend: lint, format, types, tests with coverage thresholds, production build
cd frontend && npm run lint && npm run format:check && npm run typecheck && npm run test:coverage && npm run build
```

**Test report:** [`docs/test-report.md`](docs/test-report.md).

| Suite | Tests | Coverage |
| --- | ---: | --- |
| Backend | 123 passing | 99% |
| Frontend | 66 passing | 96% of lines |

How the tests are written:
- **Backend.** Every test gets its own SQLite file and app instance, and time is frozen with a `FakeClock`. The tests exercise the real HTTP stack and database. On top of the example-based tests there is a Hypothesis property test, a concurrency race and a migrations-match-models check.
- **Frontend.** Vitest and Testing Library render the real route tree, and MSW mocks the API. Any request without a handler fails the test.

**CI** (`.github/workflows/ci.yml`) runs on every push, with actions pinned by SHA, read-only permissions and timeouts. Its jobs:
- the backend checks above
- the frontend checks above
- a security job: `pip-audit`, `npm audit`, gitleaks, and a check that no `.env` file is committed

### TDD workflow

The history follows red → green → refactor, especially in the backend. Each behaviour was introduced as a `test(...)` commit that failed, followed by a `feat(...)` commit that made it pass, with `refactor(...)` commits where useful. Run `git log --oneline` to see the sequence. Examples:
- `test(bookings): book tickets under the ticket-count and timing rules`, then `feat(bookings): book tickets with an atomic seat reservation`
- `feat(events): search …`, then `refactor(auth): inject a PasswordHasher with configurable cost`. The refactor took the suite from 24s to 2s with no change in behaviour.

## Screenshots

| | |
| --- | --- |
| ![Login](docs/screenshots/01-login.jpg) Login | ![Events](docs/screenshots/02-events.jpg) Upcoming events |
| ![Filters](docs/screenshots/03-filters.jpg) Search and filters | ![Sold out](docs/screenshots/04-sold-out.jpg) Sold-out event, booking disabled |
| ![Book](docs/screenshots/05-book-dialog.jpg) Booking dialog with live total | ![My bookings](docs/screenshots/06-my-bookings.jpg) My bookings |
| ![Confirm](docs/screenshots/07-cancel-confirm.jpg) Confirm before cancelling | ![Cancelled](docs/screenshots/08-cancelled.jpg) Cancelled, seats released |
| ![Admin](docs/screenshots/09-admin.jpg) Admin: manage events | |

## My AI Usage

### Tools used

- **Claude Code** (Anthropic's coding agent in the terminal), running the **Claude Opus 5.5** model, was used for the whole project.
- Every commit it helped with carries the trailer `Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>`.
- The step-by-step implementation prompts I worked through with it are in [`prompts/`](prompts/).

### How I used it

- **Planning.** I gave Claude Code the assessment PDF and asked it to plan the work in plan mode. It wrote the five step-by-step implementation docs in [`docs/implementation/`](docs/implementation/). I made the key decisions: FastAPI over Node, SQLite with a Postgres-ready setup since Docker wasn't available, a public GitHub repo, and the account to publish from. I also pointed it at the quality conventions of an earlier project of mine to reuse: strict linting and types, a 90% coverage gate, pinned dependencies and SHA-pinned CI.
- **Test-first implementation.** For each behaviour, Claude Code wrote the failing test first and committed it, then wrote the code to make it pass, then refactored. I reviewed each step and steered the design choices described above.
- **Debugging.** The tests caught several real problems, and the agent explained and fixed each one:
  - PyJWT checked token expiry against the wall clock instead of the injected clock.
  - The `Money` column type rejected `int` values.
  - A test fixture's clock jump also expired the user's token.
  - A newer Starlette needed `httpx2`.
  - MSW 3 renamed an option.
  - oxlint flagged writing a ref during render and a `role="dialog"` that should be a `<dialog>` element.
- **Verification.** It ran the full stack locally and drove Chrome to click through login, search and filters, booking, cancelling and the admin table, taking the screenshots in this README. The admin create, edit, add-seats and delete calls were checked against the live API.

### Reflection

AI made the strict TDD rhythm much cheaper to keep up. Writing a precise failing test, then the smallest change that passes, then committing both, is tedious by hand but quick with an agent. That left more of my attention for the decisions that matter, like how to prevent overselling and what a cancelled booking should look like.

The tests were also the main safeguard against the AI's mistakes. The clock bug, the money-type bug and a flaky test were each caught by a red test, not by reading code.

Where AI needed the most supervision was in judgement calls the brief leaves open:
- whether an admin may cancel someone else's booking
- what happens to bookings when an event is deleted
- whether seats should be editable

I made those decisions explicitly and documented them above. My takeaway: AI is a strong pair programmer when the requirements are pinned down by tests, and the human's job shifts toward specifying behaviour, reviewing and deciding trade-offs.

## Limitations and next steps

- The admin screen lists upcoming events only, up to 100. A paginated admin view that includes past events would be the next step.
- The token is kept in `localStorage` for simplicity. An httpOnly refresh-token cookie would be stronger against XSS.
- No rate limiting on login. In production I'd add it at the proxy or with a small middleware.
- SQLite serialises writes, which is fine for a kata. Switching `DATABASE_URL` to Postgres needs no code changes.
- Prices are shown in rupees, matching the demo data. Currency per event would be a schema addition.

## Project layout

```
backend/   FastAPI app (src/booking), Alembic migrations, pytest suite
frontend/  React + Vite + Tailwind SPA, Vitest suite
docs/      implementation plan (5 steps), test report, screenshots
prompts/   the implementation prompts used with the AI assistant
.github/   CI workflow
```

Licensed under MIT.
