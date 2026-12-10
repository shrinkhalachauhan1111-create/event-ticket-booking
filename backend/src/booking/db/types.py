"""custom column types."""

from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import DateTime, Dialect, Enum, Integer
from sqlalchemy.types import TypeDecorator


class UTCDateTime(TypeDecorator[datetime]):
    """store datetimes as utc and always hand back timezone-aware values.

    sqlite has no timezone support and returns naive datetimes; without this,
    comparing a stored event time with "now" would raise or silently be wrong.
    """

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("naive datetimes are ambiguous; pass a timezone-aware value")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        return None if value is None else value.replace(tzinfo=UTC)


def value_enum(enum_cls: type[StrEnum], length: int = 20) -> Enum:
    """persist a StrEnum by its value ("admin") rather than its member name ("ADMIN")."""
    return Enum(
        enum_cls,
        native_enum=False,
        length=length,
        values_callable=lambda members: [member.value for member in members],
        validate_strings=True,
    )


class Money(TypeDecorator[Decimal]):
    """store money as integer minor units (cents) and expose it as a 2-place Decimal.

    integers are exact on every database, avoiding float rounding and sqlite's lack of a decimal type.
    """

    impl = Integer
    cache_ok = True

    def process_bind_param(self, value: Decimal | int | str | None, dialect: Dialect) -> int | None:
        if value is None:
            return None
        # Decimal(str(...)) accepts ints and numeric strings without ever passing through a float
        cents = Decimal(str(value)) * 100
        if cents != cents.to_integral_value():
            raise ValueError(f"{value} has more precision than whole cents")
        return int(cents)

    def process_result_value(self, value: int | None, dialect: Dialect) -> Decimal | None:
        return None if value is None else (Decimal(value) / 100).quantize(Decimal("0.01"))
