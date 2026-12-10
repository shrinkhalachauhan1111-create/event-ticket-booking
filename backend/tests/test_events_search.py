from datetime import timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import NOW, EventFactory, Headers

SEARCH = "/api/events/search"


@pytest.fixture
def catalogue(make_event: EventFactory) -> None:
    # NOW is 2027-01-15 12:00 utc
    make_event(
        code="JAZZ",
        name="Smooth Jazz Evening",
        venue="Blue Note Hall",
        category="concert",
        starts_at=(NOW + timedelta(days=5)).isoformat(),
        price="30.00",
    )
    make_event(
        code="PYCON",
        name="PyCon India",
        venue="Convention Centre",
        category="conference",
        starts_at=(NOW + timedelta(days=20)).isoformat(),
        price="120.00",
    )
    make_event(
        code="FINAL",
        name="Cup Final",
        venue="City Stadium",
        category="sports",
        starts_at=(NOW + timedelta(days=40)).isoformat(),
        price="75.50",
    )
    make_event(
        code="HAMLET",
        name="Hamlet",
        venue="Royal Theatre",
        category="theatre",
        starts_at=(NOW + timedelta(days=60)).isoformat(),
        price="45.00",
    )
    make_event(
        code="OLDJAZZ",
        name="Jazz Brunch",
        venue="Blue Note Hall",
        category="concert",
        starts_at=(NOW - timedelta(days=1)).isoformat(),
        price="20.00",
    )  # already over


def codes(client: TestClient, headers: Headers, **params: Any) -> list[str]:
    response = client.get(SEARCH, params=params, headers=headers)
    assert response.status_code == 200, response.text
    return [event["code"] for event in response.json()["items"]]


pytestmark = pytest.mark.usefixtures("catalogue")


def test_without_filters_returns_every_upcoming_event(client: TestClient, user_headers: Headers) -> None:
    assert codes(client, user_headers) == ["JAZZ", "PYCON", "FINAL", "HAMLET"]


def test_searches_names_case_insensitively(client: TestClient, user_headers: Headers) -> None:
    assert codes(client, user_headers, q="jAzZ") == ["JAZZ"]  # the past jazz event is excluded


def test_filters_by_venue_substring(client: TestClient, user_headers: Headers) -> None:
    assert codes(client, user_headers, venue="stadium") == ["FINAL"]


def test_filters_by_category(client: TestClient, user_headers: Headers) -> None:
    assert codes(client, user_headers, category="theatre") == ["HAMLET"]


def test_filters_by_an_inclusive_date_range(client: TestClient, user_headers: Headers) -> None:
    # PYCON is on 2027-02-04 and FINAL on 2027-02-24; both boundary days are included
    assert codes(client, user_headers, date_from="2027-02-04", date_to="2027-02-24") == ["PYCON", "FINAL"]


def test_filters_by_an_inclusive_price_range(client: TestClient, user_headers: Headers) -> None:
    assert codes(client, user_headers, price_min="45", price_max="75.50") == ["FINAL", "HAMLET"]


def test_combines_filters(client: TestClient, user_headers: Headers) -> None:
    assert codes(client, user_headers, category="concert", price_max="50", venue="blue note") == ["JAZZ"]


def test_no_matches_is_an_empty_page(client: TestClient, user_headers: Headers) -> None:
    response = client.get(SEARCH, params={"q": "opera"}, headers=user_headers)

    assert response.json() == {"items": [], "total": 0, "limit": 20, "offset": 0}


def test_paginates_with_limit_and_offset_and_reports_the_total(client: TestClient, user_headers: Headers) -> None:
    response = client.get(SEARCH, params={"limit": 2, "offset": 1}, headers=user_headers)

    body = response.json()
    assert [event["code"] for event in body["items"]] == ["PYCON", "FINAL"]
    assert body["total"] == 4
    assert (body["limit"], body["offset"]) == (2, 1)


@pytest.mark.parametrize(
    ("params", "field"),
    [
        ({"date_from": "2027-03-01", "date_to": "2027-02-01"}, "date_to"),
        ({"price_min": "100", "price_max": "10"}, "price_max"),
        ({"price_min": "-5"}, "price_min"),
        ({"category": "opera"}, "category"),
        ({"limit": 0}, "limit"),
        ({"limit": 101}, "limit"),
        ({"offset": -1}, "offset"),
    ],
)
def test_rejects_invalid_filters(client: TestClient, user_headers: Headers, params: dict[str, Any], field: str) -> None:
    response = client.get(SEARCH, params=params, headers=user_headers)

    assert response.status_code == 422
    assert field in {item["field"] for item in response.json()["error"]["details"]}


def test_search_requires_authentication(client: TestClient) -> None:
    assert client.get(SEARCH).status_code == 401
