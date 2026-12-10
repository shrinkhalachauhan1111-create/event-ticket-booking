"""booking request and response models."""

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from booking.db.models import Booking
from booking.domain.enums import BookingStatus, Category


class BookRequest(BaseModel):
    # strict: "2", 1.5 and true are rejected rather than coerced into a ticket count
    tickets: int = Field(strict=True, ge=1, description="Whole number of tickets, at least 1.")


class EventSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    name: str
    venue: str
    category: Category
    starts_at: datetime


class BookingOut(BaseModel):
    id: uuid.UUID
    event: EventSummary
    tickets: int
    unit_price: Decimal
    total_price: Decimal
    status: BookingStatus
    booked_at: datetime
    cancelled_at: datetime | None
    can_cancel: bool = Field(description="True while the booking is confirmed and its event has not started.")

    @classmethod
    def build(cls, booking: Booking, now: datetime) -> "BookingOut":
        return cls(
            id=booking.id,
            event=EventSummary.model_validate(booking.event),
            tickets=booking.tickets,
            unit_price=booking.unit_price,
            total_price=booking.total_price,
            status=booking.status,
            booked_at=booking.booked_at,
            cancelled_at=booking.cancelled_at,
            can_cancel=booking.status is BookingStatus.CONFIRMED and booking.event.starts_at > now,
        )
