from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import EventFactory, Headers, event_payload

EVENTS = "/api/events"


def test_admin_creates_an_event_with_every_required_field(client: TestClient, admin_headers: Headers) -> None:
    response = client.post(EVENTS, json=event_payload(code="rock-2027"), headers=admin_headers)

    assert response.status_code == 201
    event = response.json()
    assert event["id"]
    assert event["code"] == "ROCK-2027"  # codes are normalised to upper case
    assert event["name"] == "Rock Night"
    assert event["venue"] == "Arena One"
    assert event["category"] == "concert"
    assert event["starts_at"] == "2027-02-14T12:00:00Z"
    assert event["price"] == "49.99"  # money is a decimal string, never a float
    assert event["seats_available"] == 100


def test_regular_users_cannot_create_events(client: TestClient, user_headers: Headers) -> None:
    response = client.post(EVENTS, json=event_payload(), headers=user_headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_creating_an_event_requires_authentication(client: TestClient) -> None:
    assert client.post(EVENTS, json=event_payload()).status_code == 401


def test_event_codes_are_unique_regardless_of_case(
    client: TestClient, admin_headers: Headers, make_event: EventFactory
) -> None:
    make_event(code="ROCK-2027")

    response = client.post(EVENTS, json=event_payload(code="rock-2027", name="Other"), headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_CODE_TAKEN"
    assert "ROCK-2027" in response.json()["error"]["message"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("code", ""),
        ("code", "has spaces"),
        ("name", "   "),
        ("venue", ""),
        ("category", "opera"),
        ("starts_at", "2027-02-14T12:00:00"),  # no timezone: ambiguous
        ("price", "-1"),
        ("price", "10.999"),  # more than two decimal places
        ("seats_available", -1),
        ("seats_available", 2.5),
    ],
)
def test_invalid_event_fields_are_rejected(client: TestClient, admin_headers: Headers, field: str, value: Any) -> None:
    response = client.post(EVENTS, json=event_payload(**{field: value}), headers=admin_headers)

    assert response.status_code == 422
    assert field in {item["field"] for item in response.json()["error"]["details"]}
