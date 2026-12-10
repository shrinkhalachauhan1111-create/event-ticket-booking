"""event catalogue rules: unique codes, admin maintenance, listing and search."""

import uuid
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy.exc import IntegrityError

from booking.core.clock import Clock
from booking.core.errors import ConflictError, NotFoundError
from booking.db.models import Event
from booking.domain.enums import Category
from booking.repositories.events import EventFilters, EventRepository


class EventCodeTakenError(ConflictError):
    """another event already uses this code."""

    code = "EVENT_CODE_TAKEN"

    def __init__(self, event_code: str) -> None:
        super().__init__(f"An event with code {event_code} already exists.", details={"code": event_code})


class EventNotFoundError(NotFoundError):
    """no event with this id."""

    code = "EVENT_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__("Event not found.")


class EventHasBookingsError(ConflictError):
    """the event still has confirmed bookings."""

    code = "EVENT_HAS_BOOKINGS"

    def __init__(self) -> None:
        super().__init__("This event has confirmed bookings; cancel them before deleting the event.")


@dataclass(frozen=True)
class NewEvent:
    code: str
    name: str
    venue: str
    category: Category
    starts_at: datetime
    price: Decimal
    seats_available: int


class EventService:
    def __init__(self, events: EventRepository, clock: Clock) -> None:
        self._events = events
        self._clock = clock

    def get(self, event_id: uuid.UUID) -> Event:
        event = self._events.get(event_id)
        if event is None:
            raise EventNotFoundError()
        return event

    def list_upcoming(self) -> Sequence[Event]:
        """events that have not started yet, soonest first. sold-out events are included on purpose."""
        return self._events.find(EventFilters(starts_after=self._clock.now()))

    def search(self, filters: EventFilters, *, limit: int, offset: int) -> tuple[Sequence[Event], int]:
        """search upcoming events only: past events cannot be booked, so they are never useful results."""
        upcoming = replace(filters, starts_after=self._clock.now())
        return self._events.find(upcoming, limit=limit, offset=offset), self._events.count(upcoming)

    def create(self, data: NewEvent) -> Event:
        code = data.code.upper()
        if self._events.code_exists(code):
            raise EventCodeTakenError(code)
        event = Event(
            code=code,
            name=data.name,
            venue=data.venue,
            category=data.category,
            starts_at=data.starts_at,
            price=data.price,
            seats_available=data.seats_available,
        )
        try:
            return self._events.add(event)
        except IntegrityError as exc:
            # a concurrent create can slip past the check; the unique index is the real guarantee
            raise EventCodeTakenError(code) from exc

    def update(self, event_id: uuid.UUID, changes: dict[str, Any]) -> Event:
        """apply a partial update. seats are not updatable here; they move only via bookings and add-seats."""
        event = self.get(event_id)
        if "code" in changes:
            changes = {**changes, "code": changes["code"].upper()}
            if self._events.code_exists(changes["code"], excluding=event.id):
                raise EventCodeTakenError(changes["code"])
        for field, value in changes.items():
            setattr(event, field, value)
        try:
            return self._events.save(event)
        except IntegrityError as exc:
            raise EventCodeTakenError(event.code) from exc

    def add_seats(self, event_id: uuid.UUID, seats: int) -> Event:
        event = self.get(event_id)
        self._events.release_seats(event.id, seats)
        return self._events.refresh(event)

    def delete(self, event_id: uuid.UUID) -> None:
        """delete an event. refused while confirmed bookings exist, so nobody's tickets silently vanish."""
        event = self.get(event_id)
        if self._events.has_confirmed_bookings(event.id):
            raise EventHasBookingsError()
        self._events.delete(event)
