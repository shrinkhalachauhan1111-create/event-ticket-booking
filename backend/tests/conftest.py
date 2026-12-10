"""shared pytest fixtures for the booking api.

every test gets its own sqlite file and app instance, so tests never share
state and can run in any order. time is frozen through FakeClock so rules
like "event already started" are deterministic.
"""

from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from booking.cli import main as cli
from booking.core.settings import Settings
from booking.db import models  # noqa: F401  (registers tables on Base.metadata)
from booking.db.base import Base
from booking.main import create_app

NOW = datetime(2027, 1, 15, 12, 0, tzinfo=UTC)

Headers = dict[str, str]
EventFactory = Callable[..., dict[str, Any]]


class FakeClock:
    """a clock the test controls: starts at NOW and only moves when told to."""

    def __init__(self, now: datetime = NOW) -> None:
        self.current = now

    def now(self) -> datetime:
        return self.current

    def advance(self, delta: timedelta) -> None:
        self.current += delta


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    # a real file-backed database, not :memory:, so tests exercise the same engine paths as production
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        jwt_secret="test-secret-that-is-long-enough-for-hs256-signing",
        jwt_expires_minutes=30,
        bcrypt_rounds=4,  # the minimum; production uses 12. keeps the suite fast without changing behaviour
    )


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def client(settings: Settings, clock: FakeClock) -> Iterator[TestClient]:
    app = create_app(settings, clock=clock)
    # tests build the schema straight from the models; test_migrations proves alembic builds the same one
    Base.metadata.create_all(app.state.engine)
    with TestClient(app) as test_client:
        yield test_client
    app.state.engine.dispose()


def _login(client: TestClient, email: str, password: str) -> Headers:
    token = client.post("/api/auth/login", json={"email": email, "password": password}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def register_user(client: TestClient) -> Callable[[str], Headers]:
    """register a regular user and return auth headers for them."""

    def register(email: str = "user@example.com") -> Headers:
        client.post("/api/auth/register", json={"email": email, "full_name": "Test User", "password": "us3r-pass"})
        return _login(client, email, "us3r-pass")

    return register


@pytest.fixture
def user_headers(register_user: Callable[[str], Headers]) -> Headers:
    return register_user("user@example.com")


@pytest.fixture
def admin_headers(client: TestClient, settings: Settings) -> Headers:
    cli(["create-admin", "--email", "admin@example.com", "--password", "adm1n-pass", "--name", "Admin"], settings)
    return _login(client, "admin@example.com", "adm1n-pass")


def event_payload(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "code": "ROCK-2027",
        "name": "Rock Night",
        "venue": "Arena One",
        "category": "concert",
        "starts_at": (NOW + timedelta(days=30)).isoformat(),
        "price": "49.99",
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


@pytest.fixture
def make_event(client: TestClient, admin_headers: Headers) -> EventFactory:
    """create an event through the api as admin and return its json."""

    def make(**overrides: Any) -> dict[str, Any]:
        response = client.post("/api/events", json=event_payload(**overrides), headers=admin_headers)
        assert response.status_code == 201, response.text
        body: dict[str, Any] = response.json()
        return body

    return make
