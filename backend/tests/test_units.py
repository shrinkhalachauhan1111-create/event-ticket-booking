"""unit tests for paths the http tests cannot reach deterministically, using hand-written fakes."""

import uuid
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy.exc import IntegrityError

from booking.core.security import PasswordHasher
from booking.db.models import Event, User
from booking.db.types import Money, UTCDateTime
from booking.domain.enums import Category
from booking.services.auth import AuthService, EmailTakenError
from booking.services.events import EventCodeTakenError, EventService, NewEvent
from tests.conftest import NOW, FakeClock


def _unique_violation() -> IntegrityError:
    return IntegrityError("INSERT ...", {}, Exception("UNIQUE constraint failed"))


class RacingUserRepository:
    """the pre-check sees no user, but a concurrent request inserts one before our flush."""

    def get_by_email(self, email: str) -> User | None:
        return None

    def add(self, user: User) -> User:
        raise _unique_violation()


class RacingEventRepository:
    def __init__(self, event: Event | None = None) -> None:
        self.event = event

    def get(self, event_id: uuid.UUID) -> Event | None:
        return self.event

    def code_exists(self, code: str, *, excluding: uuid.UUID | None = None) -> bool:
        return False

    def add(self, event: Event) -> Event:
        raise _unique_violation()

    def save(self, event: Event) -> Event:
        raise _unique_violation()


def new_event() -> NewEvent:
    return NewEvent("RACE", "Race", "Venue", Category.SPORTS, NOW, Decimal("10.00"), 5)


def test_a_registration_race_on_the_unique_index_is_reported_as_email_taken() -> None:
    service = AuthService(RacingUserRepository(), PasswordHasher(rounds=4))  # type: ignore[arg-type]

    with pytest.raises(EmailTakenError):
        service.register(email="a@example.com", full_name="A", password="pa55word")


def test_an_event_code_race_on_create_is_reported_as_code_taken() -> None:
    service = EventService(RacingEventRepository(), FakeClock())  # type: ignore[arg-type]

    with pytest.raises(EventCodeTakenError):
        service.create(new_event())


def test_an_event_code_race_on_update_is_reported_as_code_taken() -> None:
    event = Event(id=uuid.uuid4(), code="MINE", name="x", venue="v", category=Category.SPORTS)
    service = EventService(RacingEventRepository(event), FakeClock())  # type: ignore[arg-type]

    with pytest.raises(EventCodeTakenError):
        service.update(event.id, {"code": "theirs"})


def test_naive_datetimes_are_refused_instead_of_guessing_a_timezone() -> None:
    with pytest.raises(ValueError, match="naive"):
        UTCDateTime().process_bind_param(datetime(2027, 1, 1), dialect=None)  # type: ignore[arg-type]


def test_aware_datetimes_round_trip_as_utc() -> None:
    column: Any = UTCDateTime()
    stored = column.process_bind_param(datetime(2027, 1, 1, 17, 30, tzinfo=UTC), None)
    assert column.process_result_value(stored, None) == datetime(2027, 1, 1, 17, 30, tzinfo=UTC)
    assert column.process_bind_param(None, None) is None


def test_money_is_stored_as_exact_cents() -> None:
    money: Any = Money()
    assert money.process_bind_param(Decimal("49.99"), None) == 4999
    assert money.process_bind_param(10, None) == 1000
    assert money.process_result_value(4999, None) == Decimal("49.99")
    assert money.process_bind_param(None, None) is None
    with pytest.raises(ValueError, match="cents"):
        money.process_bind_param(Decimal("0.001"), None)
