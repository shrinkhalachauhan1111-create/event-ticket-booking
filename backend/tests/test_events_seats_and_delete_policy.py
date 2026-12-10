from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import EventFactory, Headers


def add_seats(client: TestClient, event_id: str, headers: Headers, seats: Any) -> Any:
    return client.post(f"/api/events/{event_id}/add-seats", json={"seats": seats}, headers=headers)


def book(client: TestClient, event: dict[str, Any], headers: Headers, tickets: int = 2) -> dict[str, Any]:
    body: dict[str, Any] = client.post(
        f"/api/events/{event['id']}/book", json={"tickets": tickets}, headers=headers
    ).json()
    return body


def test_admin_adds_seats_to_an_event(client: TestClient, admin_headers: Headers, make_event: EventFactory) -> None:
    event = make_event(seats_available=10)

    response = add_seats(client, event["id"], admin_headers, 50)

    assert response.status_code == 200
    assert response.json()["seats_available"] == 60


def test_adding_seats_reopens_a_sold_out_event(
    client: TestClient, admin_headers: Headers, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event(seats_available=0)

    add_seats(client, event["id"], admin_headers, 2)

    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=user_headers).status_code == 201


@pytest.mark.parametrize("seats", [0, -5, 2.5, "10", None, True])
def test_seat_count_must_be_a_whole_number_of_at_least_one(
    client: TestClient, admin_headers: Headers, make_event: EventFactory, seats: Any
) -> None:
    event = make_event(seats_available=10)

    response = add_seats(client, event["id"], admin_headers, seats)

    assert response.status_code == 422
    assert client.get(f"/api/events/{event['id']}", headers=admin_headers).json()["seats_available"] == 10


def test_regular_users_cannot_add_seats(client: TestClient, user_headers: Headers, make_event: EventFactory) -> None:
    assert add_seats(client, make_event()["id"], user_headers, 5).status_code == 403


def test_adding_seats_to_an_unknown_event_is_not_found(client: TestClient, admin_headers: Headers) -> None:
    response = add_seats(client, "00000000-0000-0000-0000-000000000000", admin_headers, 5)

    assert response.status_code == 404


def test_events_with_confirmed_bookings_cannot_be_deleted(
    client: TestClient, admin_headers: Headers, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event()
    book(client, event, user_headers)

    response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_HAS_BOOKINGS"
    assert client.get(f"/api/events/{event['id']}", headers=admin_headers).status_code == 200


def test_events_whose_bookings_are_all_cancelled_can_be_deleted(
    client: TestClient, admin_headers: Headers, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event()
    booking = book(client, event, user_headers)
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)

    response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

    assert response.status_code == 204
    assert client.get("/api/bookings/me", headers=user_headers).json() == []
