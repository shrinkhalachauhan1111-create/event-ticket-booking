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
