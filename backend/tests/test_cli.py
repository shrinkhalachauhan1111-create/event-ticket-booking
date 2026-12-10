import pytest
from fastapi.testclient import TestClient

from booking.cli import main
from booking.core.settings import Settings

ADMIN = ["--email", "Admin@Example.com", "--password", "adm1n-pass", "--name", "Site Admin"]


def test_create_admin_makes_a_user_who_can_log_in_as_admin(
    client: TestClient, settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["create-admin", *ADMIN], settings=settings)

    assert exit_code == 0
    assert "admin@example.com" in capsys.readouterr().out
    login = client.post("/api/auth/login", json={"email": "admin@example.com", "password": "adm1n-pass"})
    assert login.json()["user"]["role"] == "admin"


def test_create_admin_reports_a_taken_email_without_a_traceback(
    client: TestClient, settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["create-admin", *ADMIN], settings=settings)

    exit_code = main(["create-admin", *ADMIN], settings=settings)

    assert exit_code == 1
    assert "already exists" in capsys.readouterr().err


def test_create_admin_enforces_the_password_rules(settings: Settings, capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(
        ["create-admin", "--email", "a@example.com", "--password", "weak", "--name", "A"], settings=settings
    )

    assert exit_code == 2
    assert "password" in capsys.readouterr().err
