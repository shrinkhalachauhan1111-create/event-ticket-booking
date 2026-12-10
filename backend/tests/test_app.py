import logging

import pytest
from fastapi.testclient import TestClient

from tests.conftest import EventFactory, Headers


def test_allows_the_configured_frontend_origin(client: TestClient) -> None:
    response = client.options(
        "/api/events",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_does_not_allow_unknown_origins(client: TestClient) -> None:
    response = client.options(
        "/api/events",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )

    assert "access-control-allow-origin" not in response.headers


def test_bookings_and_cancellations_are_logged_without_secrets(
    client: TestClient, user_headers: Headers, make_event: EventFactory, caplog: pytest.LogCaptureFixture
) -> None:
    event = make_event()
    with caplog.at_level(logging.INFO, logger="booking"):
        booking = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=user_headers).json()
        client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)

    messages = [record.getMessage() for record in caplog.records]
    assert any("booking created" in m and booking["id"] in m for m in messages)
    assert any("booking cancelled" in m and booking["id"] in m for m in messages)
    assert not any("Bearer" in m or "pass" in m for m in messages)


def test_openapi_documents_every_route_with_a_summary(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()

    operations = [op for path in schema["paths"].values() for op in path.values()]
    assert len(operations) >= 13
    assert all(op.get("summary") for op in operations)
