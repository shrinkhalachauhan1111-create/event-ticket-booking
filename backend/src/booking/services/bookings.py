"""booking rules: ticket counts, no overselling, no booking events that have started."""

import uuid
from collections.abc import Sequence

from booking.core.clock import Clock
from booking.core.errors import ConflictError
from booking.db.models import Booking, Event
from booking.domain.enums import BookingStatus
from booking.repositories.bookings import BookingRepository
from booking.repositories.events import EventRepository
from booking.services.events import EventNotFoundError


class InsufficientSeatsError(ConflictError):
    """more tickets were requested than seats remain."""

    code = "INSUFFICIENT_SEATS"

    def __init__(self, requested: int, available: int) -> None:
        super().__init__(
            f"Only {available} seat(s) left; cannot book {requested}.",
            details={"requested": requested, "available": available},
        )


class EventStartedError(ConflictError):
    """the event has already started, so it can no longer be booked or cancelled."""

    code = "EVENT_STARTED"

    def __init__(self) -> None:
        super().__init__("This event has already started.")


class BookingService:
    def __init__(self, events: EventRepository, bookings: BookingRepository, clock: Clock) -> None:
        self._events = events
        self._bookings = bookings
        self._clock = clock

    def book(self, *, user_id: uuid.UUID, event_id: uuid.UUID, tickets: int) -> Booking:
        """reserve seats and record the booking in the caller's transaction.

        tickets >= 1 is enforced at the api boundary and by a database check constraint.
        """
        now = self._clock.now()
        if not self._events.reserve_seats(event_id, tickets, now=now):
            raise self._why_reservation_failed(event_id, tickets)

        event = self._fresh_event(event_id)
        return self._bookings.add(
            Booking(
                user_id=user_id,
                event_id=event.id,
                tickets=tickets,
                unit_price=event.price,
                total_price=event.price * tickets,
                status=BookingStatus.CONFIRMED,
                booked_at=now,
            )
        )

    def for_user(self, user_id: uuid.UUID) -> Sequence[Booking]:
        return self._bookings.for_user(user_id)

    def _why_reservation_failed(self, event_id: uuid.UUID, tickets: int) -> Exception:
        # the atomic update only says "no"; re-read the event to give the caller the precise reason
        event = self._events.get(event_id)
        if event is None:
            return EventNotFoundError()
        if event.starts_at <= self._clock.now():
            return EventStartedError()
        return InsufficientSeatsError(requested=tickets, available=event.seats_available)

    def _fresh_event(self, event_id: uuid.UUID) -> Event:
        event = self._events.get(event_id)
        assert event is not None  # we just updated this row inside the same transaction
        return self._events.refresh(event)
