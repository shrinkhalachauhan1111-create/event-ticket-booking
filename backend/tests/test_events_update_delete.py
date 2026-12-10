from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import EventFactory, Headers

MISSING = "/api/events/00000000-0000-0000-0000-000000000000"


def url(event: dict[str, Any]) -> str:
    return f"/api/events/{event['id']}"


def test_admin_updates_some_fields_and_keeps_the_rest(
    client: TestClient, admin_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event()

    response = client.put(url(event), json={"name": "Rock Night II", "price": "59.00"}, headers=admin_headers)

    assert response.status_code == 200
    updated = response.json()
    assert updated["name"] == "Rock Night II"
    assert updated["price"] == "59.00"
    assert {k: v for k, v in updated.items() if k not in {"name", "price"}} == {
        k: v for k, v in event.items() if k not in {"name", "price"}
    }
    assert client.get(url(event), headers=admin_headers).json() == updated


def test_an_event_may_keep_its_own_code(client: TestClient, admin_headers: Headers, make_event: EventFactory) -> None:
    event = make_event(code="ROCK-2027")

    response = client.put(url(event), json={"code": "rock-2027", "venue": "Arena Two"}, headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["code"] == "ROCK-2027"


def test_updating_to_another_events_code_is_rejected(
    client: TestClient, admin_headers: Headers, make_event: EventFactory
) -> None:
    make_event(code="TAKEN")
    event = make_event(code="MINE")

    response = client.put(url(event), json={"code": "taken"}, headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_CODE_TAKEN"
    assert client.get(url(event), headers=admin_headers).json()["code"] == "MINE"


def test_seats_cannot_be_changed_through_update(
    client: TestClient, admin_headers: Headers, make_event: EventFactory
) -> None:
    # seat counts only move through bookings, cancellations and add-seats, which keeps them consistent
    event = make_event(seats_available=10)

    response = client.put(url(event), json={"seats_available": 500}, headers=admin_headers)

    assert response.status_code == 422


@pytest.mark.parametrize("payload", [{}, {"name": ""}, {"price": "-1"}, {"category": "opera"}, {"code": None}])
def test_invalid_updates_are_rejected(
    client: TestClient, admin_headers: Headers, make_event: EventFactory, payload: dict[str, Any]
) -> None:
    assert client.put(url(make_event()), json=payload, headers=admin_headers).status_code == 422


def test_updating_an_unknown_event_is_not_found(client: TestClient, admin_headers: Headers) -> None:
    response = client.put(MISSING, json={"name": "x"}, headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"


def test_admin_deletes_an_event(client: TestClient, admin_headers: Headers, make_event: EventFactory) -> None:
    event = make_event()

    response = client.delete(url(event), headers=admin_headers)

    assert response.status_code == 204
    assert client.get(url(event), headers=admin_headers).status_code == 404


def test_deleting_an_unknown_event_is_not_found(client: TestClient, admin_headers: Headers) -> None:
    assert client.delete(MISSING, headers=admin_headers).status_code == 404


def test_regular_users_cannot_update_or_delete(
    client: TestClient, user_headers: Headers, make_event: EventFactory
) -> None:
    event = make_event()

    assert client.put(url(event), json={"name": "Hacked"}, headers=user_headers).status_code == 403
    assert client.delete(url(event), headers=user_headers).status_code == 403
