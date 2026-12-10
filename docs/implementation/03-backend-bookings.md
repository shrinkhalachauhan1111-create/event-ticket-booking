# 03 — Backend: bookings and seat management

Same TDD loop as doc 02: commit the test first, then the feature, then a refactor if one is needed.

## 1. Booking model
- [ ] `Booking` fields:
  - `id` (UUID)
  - `user_id`, `event_id` (foreign keys)
  - `tickets` (int, CHECK ≥ 1)
  - `unit_price`: a snapshot of the event price at booking time
  - `total_price` = `unit_price × tickets`
  - `status` (`confirmed|cancelled`)
  - `booked_at`
  - `cancelled_at` (nullable)
- [ ] Alembic migration `0003_bookings`.

## 2. POST /api/events/{id}/book  `{ "tickets": n }`
Tests first. Every rejection also asserts that `seats_available` is unchanged.
- [ ] 201 for a valid booking:
  - seats go down by n
  - status is `confirmed`
  - `total_price` = price × n
  - `booked_at` equals the clock's current time
- [ ] Changing the event price later does not change the price stored on existing bookings, because the price is a snapshot.
- [ ] 422 `INVALID_TICKET_COUNT` for `0`, `-1`, `1.5`, `"2"` and a missing field. Use strict pydantic `StrictInt` with `ge=1`.
- [ ] 409 `INSUFFICIENT_SEATS` when n is greater than `seats_available`. Booking exactly the remaining seats succeeds and leaves 0.
- [ ] 409 `EVENT_STARTED` when `starts_at` ≤ now.
- [ ] 404 for an unknown event, 401 without a token.
- [ ] Implementation:
  - Seats are decremented with a single atomic statement: `UPDATE events SET seats_available = seats_available - :n WHERE id = :id AND seats_available >= :n`.
  - If `rowcount == 0`, re-read the event to choose the right error (404, started, or insufficient seats).
  - The booking insert happens in the same transaction.

## 3. POST /api/events/{id}/add-seats  `{ "seats": n }` (admin only)
- [ ] 200 and seats increase by n.
- [ ] 422 for n < 1 or a value that isn't an integer.
- [ ] 403 for a non-admin, 404 for an unknown event.

## 4. GET /api/bookings/me
- [ ] Returns only the current user's bookings, newest first.
- [ ] Each booking includes an event summary: code, name, venue, `starts_at`, category.
- [ ] Each booking includes a `can_cancel` flag (confirmed and the event is still in the future), so the frontend doesn't duplicate the rule.

## 5. POST /api/bookings/{id}/cancel
- [ ] 200: status becomes `cancelled`, `cancelled_at` is set, and the tickets go back to `seats_available`.
- [ ] Another user's booking returns 404 `BOOKING_NOT_FOUND`. This choice avoids revealing that the booking exists, and is documented in the README.
- [ ] 409 `ALREADY_CANCELLED` when cancelled a second time, and the seats are not restored twice.
- [ ] 409 `EVENT_STARTED` when the event has already started.
- [ ] Status and seats are updated in one transaction, using a guarded `UPDATE … WHERE status = 'confirmed'`.

## 6. Invariant and concurrency tests
- [ ] Hypothesis stateful or property test: for a random sequence of book, cancel and add-seats operations, these always hold:
  - `seats_available ≥ 0`
  - `seats_available + Σ confirmed tickets == initial seats + Σ added seats`
- [ ] Threaded test: 10 users each book 1 ticket for an event with 5 seats. Exactly 5 bookings succeed and the final seat count is 0.

## 7. Production polish
- [ ] Set up stdlib `logging` once in `core/logging.py`, and log booking and cancel events with their ids. Never log passwords or tokens.
- [ ] Read the CORS origins from settings.
- [ ] Add OpenAPI tags, summaries and response models to every route, and check that `/docs` renders cleanly.
- [ ] Add `booking.cli seed` to create a demo admin, a demo user and about 12 sample events (a mix of categories, one sold out and one in the past).

## Done when
Every business rule in the PDF is covered by a named test, the invariant tests pass, and backend coverage is at least 90%.
