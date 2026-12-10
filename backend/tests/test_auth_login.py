from datetime import timedelta

import jwt
import pytest
from fastapi.testclient import TestClient

from booking.core.settings import Settings
from tests.conftest import NOW, FakeClock

LOGIN = "/api/auth/login"
ME = "/api/auth/me"
CREDENTIALS = {"email": "ravi@example.com", "password": "pa55word"}


@pytest.fixture
def registered(client: TestClient) -> None:
    client.post("/api/auth/register", json={**CREDENTIALS, "full_name": "Ravi Kumar"})


@pytest.mark.usefixtures("registered")
def test_login_returns_a_bearer_token_and_the_user(client: TestClient) -> None:
    response = client.post(LOGIN, json={"email": "Ravi@Example.com", "password": CREDENTIALS["password"]})

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "ravi@example.com"


@pytest.mark.usefixtures("registered")
@pytest.mark.parametrize(
    "credentials",
    [
        {"email": "ravi@example.com", "password": "wrong-pa55"},
        {"email": "nobody@example.com", "password": "pa55word"},
    ],
    ids=["wrong-password", "unknown-email"],
)
def test_login_failures_do_not_reveal_which_part_was_wrong(client: TestClient, credentials: dict[str, str]) -> None:
    response = client.post(LOGIN, json=credentials)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"
    assert response.json()["error"]["message"] == "Invalid email or password."


@pytest.mark.usefixtures("registered")
def test_token_identifies_the_current_user(client: TestClient) -> None:
    token = client.post(LOGIN, json=CREDENTIALS).json()["access_token"]

    response = client.get(ME, headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["email"] == "ravi@example.com"


def test_protected_routes_require_a_token(client: TestClient) -> None:
    response = client.get(ME)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"
    assert response.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.usefixtures("registered")
def test_tampered_tokens_are_rejected(client: TestClient) -> None:
    token = client.post(LOGIN, json=CREDENTIALS).json()["access_token"]
    forged = jwt.encode(jwt.decode(token, options={"verify_signature": False}), "x" * 40, algorithm="HS256")

    response = client.get(ME, headers={"Authorization": f"Bearer {forged}"})

    assert response.status_code == 401


@pytest.mark.usefixtures("registered")
def test_expired_tokens_are_rejected(client: TestClient, settings: Settings) -> None:
    token = client.post(LOGIN, json=CREDENTIALS).json()["access_token"]
    claims = jwt.decode(token, options={"verify_signature": False})
    claims["exp"] = NOW - timedelta(seconds=1)
    expired = jwt.encode(claims, settings.jwt_secret, algorithm="HS256")

    response = client.get(ME, headers={"Authorization": f"Bearer {expired}"})

    assert response.status_code == 401


def test_tokens_for_deleted_users_are_rejected(client: TestClient, settings: Settings) -> None:
    ghost = jwt.encode(
        {"sub": "00000000-0000-0000-0000-000000000000", "role": "user", "exp": NOW + timedelta(hours=1)},
        settings.jwt_secret,
        algorithm="HS256",
    )

    response = client.get(ME, headers={"Authorization": f"Bearer {ghost}"})

    assert response.status_code == 401


@pytest.mark.usefixtures("registered")
def test_tokens_expire_after_their_lifetime(client: TestClient, clock: FakeClock, settings: Settings) -> None:
    token = client.post(LOGIN, json=CREDENTIALS).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get(ME, headers=headers).status_code == 200

    clock.advance(timedelta(minutes=settings.jwt_expires_minutes))

    assert client.get(ME, headers=headers).status_code == 401
