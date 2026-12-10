# 02 — Backend: authentication and events

TDD loop for every behaviour below:
1. **Red**: write the failing test and commit `test: …`.
2. **Green**: write the minimal code that passes and commit `feat: …`.
3. **Refactor**: clean up with the tests still green and commit `refactor: …`. Only when there's something worth cleaning up.

Every commit ends with two blank lines and then `Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>`.

## 1. Error contract (do this first, since everything relies on it)
- [x] Every error response has the shape `{"error": {"code": "EVENT_CODE_TAKEN", "message": "...", "details": {...}}}`.
- [x] `core/errors.py` defines a `DomainError` base class with `code` and `http_status`. Subclasses:
  - `NotFound` (404)
  - `Conflict` (409)
  - `Forbidden` (403)
  - `Unauthorized` (401)
  - `ValidationFailed` (422)
- [x] One exception handler maps `DomainError` to a JSON response. Request validation errors are reshaped into the same contract.

## 2. Users and authentication
- [x] `User` model:
  - `id` (UUID)
  - `email` (unique, stored lowercased)
  - `full_name`
  - `password_hash`
  - `role` (`user` | `admin`)
  - `created_at`
- [x] Alembic migration `0001_users`.
- [x] `POST /api/auth/register`, tests first:
  - 201 with a user that has no password field
  - email is normalised to lowercase
  - 409 `EMAIL_TAKEN`
  - 422 for an invalid email or a weak password (fewer than 8 characters, or no letter or no digit)
  - new users always get the `user` role
- [x] `POST /api/auth/login`:
  - 200 with `{access_token, token_type: "bearer", user}`
  - 401 `INVALID_CREDENTIALS` for both an unknown email and a wrong password, with the same message for both
- [x] JWT:
  - Library: PyJWT with HS256.
  - Claims: `sub`, `role`, `exp` and `iat`.
  - Secret and TTL come from settings.
  - Tests cover expired, tampered and missing tokens, each returning 401.
- [x] Dependencies:
  - `get_current_user` resolves the user from the bearer token.
  - `require_admin` returns 403 `ADMIN_ONLY`.
- [x] Admin bootstrap command: `uv run python -m booking.cli create-admin --email … --password …`. There is no public route to become admin.

## 3. Events
- [x] `Event` model:
  - `id` (UUID)
  - `code` (unique, indexed, stored uppercase)
  - `name`, `venue`
  - `category` (`concert|conference|sports|theatre|other`)
  - `starts_at` (timezone-aware UTC)
  - `price` (Numeric(10,2) / Decimal)
  - `seats_available` (int, CHECK ≥ 0)
  - `created_at`, `updated_at`
- [x] Alembic migration `0002_events`.
- [x] Every event route requires authentication. Missing a token returns 401.
- [x] `POST /api/events` (admin only):
  - 201 for a valid event
  - 403 for a non-admin
  - 409 `EVENT_CODE_TAKEN`, case-insensitive
  - 422 for a negative price, negative seats or empty strings
- [x] `GET /api/events`:
  - only events with `starts_at` after now, using the injected clock
  - sorted ascending by `starts_at`
- [x] `GET /api/events/search`. Query parameters:
  - `q` (name, case-insensitive substring)
  - `venue`
  - `category`
  - `date_from`, `date_to`
  - `price_min`, `price_max`
  - `limit` (default 20, max 100) and `offset`

  Tests:
  - each filter on its own
  - filters combined
  - 422 when `date_from > date_to` or `price_min > price_max`
  - no matches returns an empty list
- [x] `PUT /api/events/{id}` (admin only):
  - partial updates work
  - 404 for an unknown id
  - 409 when changing to another event's code
  - keeping the event's own code is allowed
- [x] `DELETE /api/events/{id}` (admin only):
  - 204 on success
  - 404 for an unknown id
  - 409 `EVENT_HAS_BOOKINGS` when confirmed bookings exist. This is a deliberate policy, documented in the README.

## 4. Refactor checkpoints
- [x] Move query-building into `repositories/events.py`. It takes a `EventFilters` dataclass so the filters can be extended without editing the method (open/closed principle).
- [x] Services depend on small `Protocol` interfaces rather than concrete repositories, which keeps them easy to fake in unit tests.
- [x] Add service-level unit tests that use in-memory fake repositories, separate from the HTTP-level tests.

## Done when
All auth and event tests pass, coverage is at least 90%, mypy strict is clean, and `git log` reads as a sequence of test → feat (→ refactor) commits.
