"""booking persistence."""

import uuid
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from booking.db.models import Booking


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
