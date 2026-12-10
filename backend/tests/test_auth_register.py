import pytest
from fastapi.testclient import TestClient

REGISTER = "/api/auth/register"


def valid_payload(**overrides: str) -> dict[str, str]:
    payload = {"email": "Asha@Example.com", "full_name": "Asha Rao", "password": "s3cure-pass"}
    payload.update(overrides)
    return payload


def test_register_creates_a_regular_user_without_exposing_the_password(client: TestClient) -> None:
    response = client.post(REGISTER, json=valid_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "asha@example.com"
    assert body["full_name"] == "Asha Rao"
    assert body["role"] == "user"
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body


def test_register_ignores_a_client_supplied_role(client: TestClient) -> None:
    response = client.post(REGISTER, json={**valid_payload(), "role": "admin"})

    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_register_rejects_a_duplicate_email_case_insensitively(client: TestClient) -> None:
    client.post(REGISTER, json=valid_payload())

    response = client.post(REGISTER, json=valid_payload(email="ASHA@example.COM"))

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EMAIL_TAKEN"
    assert response.json()["error"]["message"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("email", "not-an-email"),
        ("password", "short1"),  # under 8 characters
        ("password", "allletters"),  # no digit
        ("password", "12345678"),  # no letter
        ("full_name", "   "),  # blank after trimming
    ],
)
def test_register_rejects_invalid_input_with_a_field_level_error(client: TestClient, field: str, value: str) -> None:
    response = client.post(REGISTER, json=valid_payload(**{field: value}))

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert field in {item["field"] for item in error["details"]}
