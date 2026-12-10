"""booking persistence."""

import uuid
from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from booking.db.models import Booking
from booking.domain.enums import BookingStatus


class BookingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, booking: Booking) -> Booking:
        self._session.add(booking)
        self._session.flush()
        return booking

    def for_user(self, user_id: uuid.UUID) -> Sequence[Booking]:
        query = select(Booking).where(Booking.user_id == user_id).order_by(Booking.booked_at.desc(), Booking.id)
        return self._session.scalars(query).all()

    def get_for_user(self, booking_id: uuid.UUID, user_id: uuid.UUID) -> Booking | None:
        """a booking only if it belongs to this user; ownership is part of the lookup, not a later check."""
        return self._session.scalar(select(Booking).where(Booking.id == booking_id, Booking.user_id == user_id))

    def mark_cancelled(self, booking_id: uuid.UUID, *, at: datetime) -> bool:
        """flip confirmed -> cancelled exactly once. returns False if it was not confirmed any more."""
        statement = (
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == BookingStatus.CONFIRMED)
            .values(status=BookingStatus.CANCELLED, cancelled_at=at)
            .execution_options(synchronize_session=False)
        )
        return getattr(self._session.execute(statement), "rowcount", 0) == 1

    def refresh(self, booking: Booking) -> Booking:
        self._session.refresh(booking)
        return booking
