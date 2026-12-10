from datetime import timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import NOW, EventFactory, FakeClock, Headers


def book(client: TestClient, event: dict[str, Any], headers: Headers, tickets: Any = 2) -> Any:
    return client.post(f"/api/events/{event['id']}/book", json={"tickets": tickets}, headers=headers)


def seats_left(client: TestClient, event: dict[str, Any], headers: Headers) -> int:
    seats: int = client.get(f"/api/events/{event['id']}", headers=headers).json()["seats_available"]
    return seats


def test_booking_reserves_seats_and_records_the_booking(
    client: TestClient, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event(price="49.99", seats_available=10)

    response = book(client, event, user_headers, tickets=3)

    assert response.status_code == 201
    booking = response.json()
    assert booking["id"]
    assert booking["event"]["id"] == event["id"]
    assert booking["event"]["name"] == event["name"]
    assert booking["tickets"] == 3
    assert booking["unit_price"] == "49.99"
    assert booking["total_price"] == "149.97"
    assert booking["status"] == "confirmed"
    assert booking["booked_at"] == NOW.isoformat().replace("+00:00", "Z")
    assert seats_left(client, event, user_headers) == 7


def test_booking_every_remaining_seat_sells_the_event_out(
    client: TestClient, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event(seats_available=4)

    assert book(client, event, user_headers, tickets=4).status_code == 201
    assert seats_left(client, event, user_headers) == 0


def test_more_tickets_than_seats_is_rejected_and_seats_are_untouched(
    client: TestClient, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event(seats_available=2)

    response = book(client, event, user_headers, tickets=3)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "INSUFFICIENT_SEATS"
    assert response.json()["error"]["details"] == {"requested": 3, "available": 2}
    assert seats_left(client, event, user_headers) == 2


def test_a_sold_out_event_cannot_be_booked(client: TestClient, user_headers: Headers, make_event: EventFactory) -> None:
    event = make_event(seats_available=0)

    response = book(client, event, user_headers, tickets=1)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "INSUFFICIENT_SEATS"


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", None, True])
def test_ticket_count_must_be_a_whole_number_of_at_least_one(
    client: TestClient, user_headers: Headers, make_event: EventFactory, tickets: Any
) -> None:
    event = make_event(seats_available=10)

    response = book(client, event, user_headers, tickets=tickets)

    assert response.status_code == 422
    assert "tickets" in {item["field"] for item in response.json()["error"]["details"]}
    assert seats_left(client, event, user_headers) == 10


def test_a_missing_ticket_count_is_rejected(
    client: TestClient, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event()

    response = client.post(f"/api/events/{event['id']}/book", json={}, headers=user_headers)

    assert response.status_code == 422


def test_an_event_that_has_started_cannot_be_booked(
    client: TestClient, user_headers: Headers, make_event: EventFactory, clock: FakeClock
) -> None:
    event = make_event(starts_at=(NOW + timedelta(minutes=10)).isoformat(), seats_available=10)
    clock.advance(timedelta(minutes=10))  # the event starts exactly now

    response = book(client, event, user_headers, tickets=1)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_STARTED"
    assert seats_left(client, event, user_headers) == 10


def test_booking_an_unknown_event_is_not_found(client: TestClient, user_headers: Headers) -> None:
    response = client.post(
        "/api/events/00000000-0000-0000-0000-000000000000/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"


def test_booking_requires_authentication(client: TestClient, make_event: EventFactory) -> None:
    assert book(client, make_event(), {}).status_code == 401


def test_later_price_changes_do_not_alter_existing_bookings(
    client: TestClient, user_headers: Headers, admin_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event(price="20.00")
    book(client, event, user_headers, tickets=2)

    client.put(f"/api/events/{event['id']}", json={"price": "35.00"}, headers=admin_headers)

    [booking] = client.get("/api/bookings/me", headers=user_headers).json()
    assert (booking["unit_price"], booking["total_price"]) == ("20.00", "40.00")
