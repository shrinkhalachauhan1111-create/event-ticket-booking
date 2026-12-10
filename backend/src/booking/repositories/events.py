"""event persistence."""

import uuid
from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from booking.db.models import Event


class EventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, event_id: uuid.UUID) -> Event | None:
        return self._session.get(Event, event_id)

    def upcoming(self, now: datetime) -> Sequence[Event]:
        query = select(Event).where(Event.starts_at > now).order_by(Event.starts_at, Event.code)
        return self._session.scalars(query).all()

    def code_exists(self, code: str, *, excluding: uuid.UUID | None = None) -> bool:
        query = select(Event.id).where(func.upper(Event.code) == code.upper())
        if excluding is not None:
            query = query.where(Event.id != excluding)
        return self._session.scalar(query.limit(1)) is not None

    def add(self, event: Event) -> Event:
        self._session.add(event)
        self._session.flush()
        return event
