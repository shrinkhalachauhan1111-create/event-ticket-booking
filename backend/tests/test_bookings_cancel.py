from collections.abc import Callable
from datetime import timedelta
from typing import Any

from fastapi.testclient import TestClient

from tests.conftest import NOW, EventFactory, FakeClock, Headers

MY_BOOKINGS = "/api/bookings/me"


def book(client: TestClient, event: dict[str, Any], headers: Headers, tickets: int = 2) -> dict[str, Any]:
    response = client.post(f"/api/events/{event['id']}/book", json={"tickets": tickets}, headers=headers)
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


def cancel(client: TestClient, booking: dict[str, Any], headers: Headers) -> Any:
    return client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers)


def seats_left(client: TestClient, event: dict[str, Any], headers: Headers) -> int:
    seats: int = client.get(f"/api/events/{event['id']}", headers=headers).json()["seats_available"]
    return seats


def test_cancelling_marks_the_booking_cancelled_and_returns_its_seats(
    client: TestClient, user_headers: Headers, make_event: EventFactory, clock: FakeClock
) -> None:
    event = make_event(seats_available=10)
    booking = book(client, event, user_headers, tickets=3)
    clock.advance(timedelta(minutes=5))

    response = cancel(client, booking, user_headers)

    assert response.status_code == 200
    cancelled = response.json()
    assert cancelled["status"] == "cancelled"
    assert cancelled["cancelled_at"] == (NOW + timedelta(minutes=5)).isoformat().replace("+00:00", "Z")
    assert cancelled["can_cancel"] is False
    assert seats_left(client, event, user_headers) == 10


def test_a_booking_cannot_be_cancelled_twice(
    client: TestClient, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event(seats_available=10)
    booking = book(client, event, user_headers, tickets=3)
    cancel(client, booking, user_headers)

    response = cancel(client, booking, user_headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "ALREADY_CANCELLED"
    assert seats_left(client, event, user_headers) == 10  # seats were returned once, not twice


def test_only_the_user_who_booked_can_cancel(
    client: TestClient,
    user_headers: Headers,
    register_user: Callable[[str], Headers],
    admin_headers: Headers,
    make_event: EventFactory,
) -> None:
    event = make_event(seats_available=10)
    booking = book(client, event, user_headers, tickets=2)
    someone_else = register_user("mallory@example.com")

    # 404 rather than 403, so other people's booking ids are not confirmed to exist
    for headers in (someone_else, admin_headers):
        response = cancel(client, booking, headers)
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "BOOKING_NOT_FOUND"
    assert seats_left(client, event, user_headers) == 8


def test_a_booking_cannot_be_cancelled_once_the_event_has_started(
    client: TestClient, user_headers: Headers, make_event: EventFactory, clock: FakeClock
) -> None:
    event = make_event(starts_at=(NOW + timedelta(minutes=15)).isoformat(), seats_available=10)
    booking = book(client, event, user_headers, tickets=2)
    clock.advance(timedelta(minutes=15))

    response = cancel(client, booking, user_headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_STARTED"
    assert seats_left(client, event, user_headers) == 8


def test_cancelling_an_unknown_booking_is_not_found(client: TestClient, user_headers: Headers) -> None:
    response = client.post("/api/bookings/00000000-0000-0000-0000-000000000000/cancel", headers=user_headers)

    assert response.status_code == 404


def test_my_bookings_lists_only_my_bookings_newest_first(
    client: TestClient,
    user_headers: Headers,
    register_user: Callable[[str], Headers],
    make_event: EventFactory,
    clock: FakeClock,
) -> None:
    first = make_event(code="FIRST")
    second = make_event(code="SECOND")
    book(client, first, user_headers)
    clock.advance(timedelta(minutes=1))
    book(client, second, user_headers)
    book(client, first, register_user("other@example.com"))

    response = client.get(MY_BOOKINGS, headers=user_headers)

    assert response.status_code == 200
    assert [booking["event"]["code"] for booking in response.json()] == ["SECOND", "FIRST"]


def test_can_cancel_reflects_status_and_event_start(
    client: TestClient, user_headers: Headers, make_event: EventFactory, clock: FakeClock
) -> None:
    soon = make_event(code="SOON", starts_at=(NOW + timedelta(minutes=10)).isoformat())
    later = make_event(code="LATER", starts_at=(NOW + timedelta(days=3)).isoformat())
    book(client, soon, user_headers)
    kept = book(client, later, user_headers)
    dropped = book(client, later, user_headers)
    cancel(client, dropped, user_headers)
    clock.advance(timedelta(minutes=10))

    flags = {
        (b["event"]["code"], b["status"]): b["can_cancel"] for b in client.get(MY_BOOKINGS, headers=user_headers).json()
    }

    assert flags == {("SOON", "confirmed"): False, ("LATER", "confirmed"): True, ("LATER", "cancelled"): False}
    assert kept["can_cancel"] is True


def test_my_bookings_requires_authentication(client: TestClient) -> None:
    assert client.get(MY_BOOKINGS).status_code == 401
