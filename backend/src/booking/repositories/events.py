"""event persistence."""

import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Select, func, select, update
from sqlalchemy.orm import Session

from booking.db.models import Booking, Event
from booking.domain.enums import BookingStatus, Category


@dataclass(frozen=True)
class EventFilters:
    """criteria for finding events. every field is optional and they combine with AND.

    new criteria are added here and in _apply without touching callers.
    """

    starts_after: datetime | None = None
    starts_before: datetime | None = None
    starts_from: datetime | None = None
    text: str | None = None
    venue: str | None = None
    category: Category | None = None
    price_min: Decimal | None = None
    price_max: Decimal | None = None


class EventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, event_id: uuid.UUID) -> Event | None:
        return self._session.get(Event, event_id)

    def find(self, filters: EventFilters, *, limit: int | None = None, offset: int = 0) -> Sequence[Event]:
        query = _apply(select(Event), filters).order_by(Event.starts_at, Event.code).offset(offset).limit(limit)
        return self._session.scalars(query).all()

    def count(self, filters: EventFilters) -> int:
        return self._session.scalar(_apply(select(func.count(Event.id)), filters)) or 0

    def ids_by_code(self, codes: Sequence[str]) -> list[uuid.UUID]:
        return list(self._session.scalars(select(Event.id).where(Event.code.in_([c.upper() for c in codes]))))

    def code_exists(self, code: str, *, excluding: uuid.UUID | None = None) -> bool:
        query = select(Event.id).where(func.upper(Event.code) == code.upper())
        if excluding is not None:
            query = query.where(Event.id != excluding)
        return self._session.scalar(query.limit(1)) is not None

    def reserve_seats(self, event_id: uuid.UUID, tickets: int, *, now: datetime) -> bool:
        """atomically take seats from an event that has not started. returns False if that was not possible.

        a single conditional UPDATE means two concurrent bookings can never both take the last seats:
        the database re-checks seats_available inside the write itself.
        """
        statement = (
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= tickets, Event.starts_at > now)
            .values(seats_available=Event.seats_available - tickets)
            .execution_options(synchronize_session=False)
        )
        return _rowcount(self._session.execute(statement)) == 1

    def release_seats(self, event_id: uuid.UUID, seats: int) -> None:
        """give seats back (cancellation, admin top-up) with a relative update, safe under concurrency."""
        statement = (
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + seats)
            .execution_options(synchronize_session=False)
        )
        self._session.execute(statement)

    def has_confirmed_bookings(self, event_id: uuid.UUID) -> bool:
        query = select(Booking.id).where(Booking.event_id == event_id, Booking.status == BookingStatus.CONFIRMED)
        return self._session.scalar(query.limit(1)) is not None

    def refresh(self, event: Event) -> Event:
        self._session.refresh(event)
        return event

    def add(self, event: Event) -> Event:
        self._session.add(event)
        self._session.flush()
        return event

    def save(self, event: Event) -> Event:
        self._session.flush()
        return event

    def delete(self, event: Event) -> None:
        self._session.delete(event)
        self._session.flush()


def _rowcount(result: object) -> int:
    count: int = getattr(result, "rowcount", 0)
    return count


def _apply[T](query: Select[T], filters: EventFilters) -> Select[T]:
    if filters.starts_after is not None:
        query = query.where(Event.starts_at > filters.starts_after)
    if filters.starts_from is not None:
        query = query.where(Event.starts_at >= filters.starts_from)
    if filters.starts_before is not None:
        query = query.where(Event.starts_at < filters.starts_before)
    if filters.text:
        # autoescape so a user typing "%" or "_" searches for those characters literally
        query = query.where(func.lower(Event.name).contains(filters.text.lower(), autoescape=True))
    if filters.venue:
        query = query.where(func.lower(Event.venue).contains(filters.venue.lower(), autoescape=True))
    if filters.category is not None:
        query = query.where(Event.category == filters.category)
    if filters.price_min is not None:
        query = query.where(Event.price >= filters.price_min)
    if filters.price_max is not None:
        query = query.where(Event.price <= filters.price_max)
    return query
