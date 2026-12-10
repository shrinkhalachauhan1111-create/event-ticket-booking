"""invariants that must hold for any sequence of operations, plus a real race for the last seats."""

import tempfile
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from booking.cli import main as cli
from booking.core.errors import ConflictError
from booking.core.security import PasswordHasher
from booking.core.settings import Settings
from booking.db.base import Base
from booking.db.models import Event, User
from booking.db.session import build_engine, build_session_factory
from booking.domain.enums import Category
from booking.main import create_app
from booking.repositories.bookings import BookingRepository
from booking.repositories.events import EventRepository
from booking.services.bookings import BookingService
from tests.conftest import NOW, FakeClock, event_payload

INITIAL_SEATS = 8

operations = st.lists(
    st.one_of(
        st.tuples(st.just("book"), st.integers(min_value=0, max_value=2), st.integers(min_value=1, max_value=5)),
        st.tuples(st.just("cancel"), st.integers(min_value=0, max_value=20), st.just(0)),
        st.tuples(st.just("add"), st.integers(min_value=1, max_value=4), st.just(0)),
    ),
    max_size=25,
)


@contextmanager
def fresh_api() -> Iterator[tuple[TestClient, list[dict[str, str]], dict[str, str], str]]:
    """an isolated app with one admin, three users and one event. hypothesis needs a new one per example."""
    with tempfile.TemporaryDirectory() as tmp:
        config = Settings(database_url=f"sqlite:///{Path(tmp) / 'prop.db'}", bcrypt_rounds=4)
        app = create_app(config, clock=FakeClock())
        Base.metadata.create_all(app.state.engine)
        with TestClient(app) as client:
            cli(["create-admin", "--email", "admin@example.com", "--password", "adm1n-pass", "--name", "A"], config)
            admin = login(client, "admin@example.com", "adm1n-pass")
            users = []
            for i in range(3):
                email = f"user{i}@example.com"
                client.post("/api/auth/register", json={"email": email, "full_name": "U", "password": "us3r-pass"})
                users.append(login(client, email, "us3r-pass"))
            event = client.post("/api/events", json=event_payload(seats_available=INITIAL_SEATS), headers=admin)
            yield client, users, admin, event.json()["id"]
        app.state.engine.dispose()


def login(client: TestClient, email: str, password: str) -> dict[str, str]:
    token = client.post("/api/auth/login", json={"email": email, "password": password}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(operations)
def test_seats_are_conserved_and_never_negative(ops: list[tuple[str, int, int]]) -> None:
    with fresh_api() as (client, users, admin, event_id):
        capacity = INITIAL_SEATS
        bookings: list[tuple[dict[str, Any], dict[str, str]]] = []

        for kind, who, amount in ops:
            seats_before = client.get(f"/api/events/{event_id}", headers=admin).json()["seats_available"]
            if kind == "book":
                response = client.post(f"/api/events/{event_id}/book", json={"tickets": amount}, headers=users[who])
                # a booking succeeds exactly when enough seats remain
                assert (response.status_code == 201) == (amount <= seats_before)
                if response.status_code == 201:
                    bookings.append((response.json(), users[who]))
            elif kind == "cancel" and bookings:
                booking, owner = bookings[who % len(bookings)]
                client.post(f"/api/bookings/{booking['id']}/cancel", headers=owner)
            elif kind == "add":
                client.post(f"/api/events/{event_id}/add-seats", json={"seats": who}, headers=admin)
                capacity += who

            seats = client.get(f"/api/events/{event_id}", headers=admin).json()["seats_available"]
            confirmed = sum(
                b["tickets"]
                for headers in users
                for b in client.get("/api/bookings/me", headers=headers).json()
                if b["status"] == "confirmed"
            )
            assert seats >= 0
            assert seats + confirmed == capacity


def test_concurrent_bookings_never_oversell_the_last_seats(tmp_path: Path) -> None:
    """ten users race for five seats through separate sessions; the guarded update lets exactly five win."""
    engine = build_engine(f"sqlite:///{tmp_path / 'race.db'}")
    Base.metadata.create_all(engine)
    factory = build_session_factory(engine)
    hasher = PasswordHasher(rounds=4)
    with factory.begin() as session:
        users = [
            User(email=f"r{i}@example.com", full_name="R", password_hash=hasher.hash("x1x1x1x1")) for i in range(10)
        ]
        event = Event(
            code="RACE", name="Race", venue="V", category=Category.SPORTS,
            starts_at=NOW + timedelta(days=1), price=10, seats_available=5,
        )  # fmt: skip
        session.add_all([*users, event])
    user_ids, event_id = [user.id for user in users], event.id

    start = threading.Barrier(len(user_ids))
    outcomes: list[str] = []
    lock = threading.Lock()

    def attempt(user_id: Any) -> None:
        start.wait()  # release every thread at once to maximise contention
        try:
            with factory.begin() as session:
                service = BookingService(EventRepository(session), BookingRepository(session), FakeClock())
                service.book(user_id=user_id, event_id=event_id, tickets=1)
            result = "booked"
        except ConflictError as exc:
            result = exc.code
        with lock:
            outcomes.append(result)

    threads = [threading.Thread(target=attempt, args=(uid,)) for uid in user_ids]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    with factory() as session:
        seats_left = session.get(Event, event_id).seats_available  # type: ignore[union-attr]
    engine.dispose()
    assert sorted(outcomes) == ["INSUFFICIENT_SEATS"] * 5 + ["booked"] * 5
    assert seats_left == 0
