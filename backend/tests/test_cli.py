import pytest
from fastapi.testclient import TestClient

from booking.cli import main
from booking.core.settings import Settings
from tests.conftest import FakeClock

ADMIN = ["--email", "Admin@Example.com", "--password", "adm1n-pass", "--name", "Site Admin"]


def test_create_admin_makes_a_user_who_can_log_in_as_admin(
    client: TestClient, settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["create-admin", *ADMIN], settings=settings)

    assert exit_code == 0
    assert "admin@example.com" in capsys.readouterr().out
    login = client.post("/api/auth/login", json={"email": "admin@example.com", "password": "adm1n-pass"})
    assert login.json()["user"]["role"] == "admin"


def test_create_admin_reports_a_taken_email_without_a_traceback(
    client: TestClient, settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["create-admin", *ADMIN], settings=settings)

    exit_code = main(["create-admin", *ADMIN], settings=settings)

    assert exit_code == 1
    assert "already exists" in capsys.readouterr().err


def test_create_admin_enforces_the_password_rules(settings: Settings, capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(
        ["create-admin", "--email", "a@example.com", "--password", "weak", "--name", "A"], settings=settings
    )

    assert exit_code == 2
    assert "password" in capsys.readouterr().err


def test_seed_creates_demo_accounts_and_a_varied_catalogue(
    client: TestClient, settings: Settings, clock: FakeClock
) -> None:
    assert main(["seed"], settings=settings, clock=clock) == 0

    admin = client.post("/api/auth/login", json={"email": "admin@demo.dev", "password": "admin1234"}).json()
    user = client.post("/api/auth/login", json={"email": "user@demo.dev", "password": "user1234"}).json()
    assert admin["user"]["role"] == "admin"
    assert user["user"]["role"] == "user"

    headers = {"Authorization": f"Bearer {user['access_token']}"}
    events = client.get("/api/events/search", params={"limit": 100}, headers=headers).json()["items"]
    assert len(events) >= 10
    assert {event["category"] for event in events} == {"concert", "conference", "sports", "theatre", "other"}
    assert any(event["seats_available"] == 0 for event in events)  # a sold-out event to show the disabled button


def test_seed_can_run_twice_without_duplicating(client: TestClient, settings: Settings, clock: FakeClock) -> None:
    main(["seed"], settings=settings, clock=clock)

    assert main(["seed"], settings=settings, clock=clock) == 0

    token = client.post("/api/auth/login", json={"email": "user@demo.dev", "password": "user1234"}).json()
    headers = {"Authorization": f"Bearer {token['access_token']}"}
    codes = [
        event["code"]
        for event in client.get("/api/events/search", params={"limit": 100}, headers=headers).json()["items"]
    ]
    assert len(codes) == len(set(codes))


def test_seed_books_demo_tickets_for_the_demo_user(client: TestClient, settings: Settings, clock: FakeClock) -> None:
    main(["seed"], settings=settings, clock=clock)

    token = client.post("/api/auth/login", json={"email": "user@demo.dev", "password": "user1234"}).json()
    bookings = client.get("/api/bookings/me", headers={"Authorization": f"Bearer {token['access_token']}"}).json()
    assert {booking["event"]["code"] for booking in bookings} == {"HAMLET-PRT", "PYCON-IN"}
