"""event request and response models."""

import uuid
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Annotated, Any

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    ValidationInfo,
    field_validator,
    model_validator,
)

from booking.domain.enums import Category
from booking.repositories.events import EventFilters

EventCode = Annotated[
    str, StringConstraints(strip_whitespace=True, to_upper=True, pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{1,31}$")
]
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Price = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]
SeatCount = Annotated[int, Field(ge=0, strict=True)]


class EventCreate(BaseModel):
    code: EventCode = Field(description="Unique, case-insensitive code such as ROCK-2027.")
    name: Label
    venue: Label
    category: Category
    starts_at: AwareDatetime = Field(description="Start time with an explicit timezone offset.")
    price: Price = Field(description='Ticket price as a decimal string, e.g. "49.99".')
    seats_available: SeatCount


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    name: str
    venue: str
    category: Category
    starts_at: datetime
    price: Decimal
    seats_available: int


class EventSearchParams(BaseModel):
    """query string for GET /api/events/search. dates are whole days in utc and both ends are inclusive."""

    q: str | None = Field(default=None, max_length=120, description="Case-insensitive match on the event name.")
    venue: str | None = Field(default=None, max_length=120)
    category: Category | None = None
    date_from: date | None = None
    date_to: date | None = None
    price_min: Decimal | None = Field(default=None, ge=0)
    price_max: Decimal | None = Field(default=None, ge=0)
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    # field validators (not a model validator) so the error points at the offending field
    @field_validator("date_to")
    @classmethod
    def date_range_is_ordered(cls, value: date | None, info: ValidationInfo) -> date | None:
        start = info.data.get("date_from")
        if value is not None and start is not None and value < start:
            raise ValueError("date_to must be on or after date_from")
        return value

    @field_validator("price_max")
    @classmethod
    def price_range_is_ordered(cls, value: Decimal | None, info: ValidationInfo) -> Decimal | None:
        low = info.data.get("price_min")
        if value is not None and low is not None and value < low:
            raise ValueError("price_max must be greater than or equal to price_min")
        return value

    def to_filters(self) -> EventFilters:
        return EventFilters(
            text=self.q,
            venue=self.venue,
            category=self.category,
            starts_from=_start_of_day(self.date_from) if self.date_from else None,
            starts_before=_start_of_day(self.date_to + timedelta(days=1)) if self.date_to else None,
            price_min=self.price_min,
            price_max=self.price_max,
        )


def _start_of_day(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=UTC)


class EventPage(BaseModel):
    items: list[EventOut]
    total: int
    limit: int
    offset: int


class EventUpdate(BaseModel):
    """partial update: send only the fields that change. seats are deliberately absent (see add-seats)."""

    # forbid unknown fields so a client trying to set seats_available gets a clear error, not a silent no-op
    model_config = ConfigDict(extra="forbid")

    code: EventCode | None = None
    name: Label | None = None
    venue: Label | None = None
    category: Category | None = None
    starts_at: AwareDatetime | None = None
    price: Price | None = None

    @model_validator(mode="after")
    def has_changes_and_no_nulls(self) -> "EventUpdate":
        if not self.model_fields_set:
            raise ValueError("send at least one field to update")
        nulls = sorted(name for name in self.model_fields_set if getattr(self, name) is None)
        if nulls:
            raise ValueError(f"fields cannot be null: {', '.join(nulls)}")
        return self

    def changes(self) -> dict[str, Any]:
        return self.model_dump(exclude_unset=True)


class AddSeatsRequest(BaseModel):
    # strict: "10", 2.5 and true are rejected rather than coerced into a seat count
    seats: int = Field(strict=True, ge=1, description="Whole number of seats to add, at least 1.")
