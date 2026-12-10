from datetime import timedelta

from fastapi.testclient import TestClient

from tests.conftest import NOW, EventFactory, FakeClock, Headers

EVENTS = "/api/events"


def at(**delta: float) -> str:
    return (NOW + timedelta(**delta)).isoformat()


def test_lists_only_upcoming_events_soonest_first(
    client: TestClient, user_headers: Headers, make_event: EventFactory
) -> None:
    make_event(code="LATER", starts_at=at(days=10))
    make_event(code="PAST", starts_at=at(hours=-1))
    make_event(code="SOON", starts_at=at(days=1))

    response = client.get(EVENTS, headers=user_headers)

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["SOON", "LATER"]


def test_an_event_drops_off_the_list_once_it_starts(
    client: TestClient, user_headers: Headers, make_event: EventFactory, clock: FakeClock
) -> None:
    make_event(code="TONIGHT", starts_at=at(minutes=20))

    clock.advance(timedelta(minutes=20))  # within the token lifetime, so only the event has expired

    assert client.get(EVENTS, headers=user_headers).json() == []


def test_sold_out_upcoming_events_are_still_listed(
    client: TestClient, user_headers: Headers, make_event: EventFactory
) -> None:
    make_event(code="FULL", seats_available=0)

    assert [event["code"] for event in client.get(EVENTS, headers=user_headers).json()] == ["FULL"]


def test_listing_events_requires_authentication(client: TestClient) -> None:
    assert client.get(EVENTS).status_code == 401


def test_fetches_a_single_event_by_id(client: TestClient, user_headers: Headers, make_event: EventFactory) -> None:
    event = make_event()

    response = client.get(f"{EVENTS}/{event['id']}", headers=user_headers)

    assert response.status_code == 200
    assert response.json() == event


def test_unknown_event_id_is_not_found(client: TestClient, user_headers: Headers) -> None:
    response = client.get(f"{EVENTS}/00000000-0000-0000-0000-000000000000", headers=user_headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"
