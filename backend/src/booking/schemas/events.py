"""event request and response models."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints

from booking.domain.enums import Category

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
