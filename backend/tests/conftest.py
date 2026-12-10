"""shared pytest fixtures for the booking api.

every test gets its own sqlite file and app instance, so tests never share
state and can run in any order.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from booking.core.settings import Settings
from booking.main import create_app


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    # a real file-backed database, not :memory:, so tests exercise the same engine paths as production
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        jwt_secret="test-secret-that-is-long-enough-for-hs256-signing",
        jwt_expires_minutes=30,
    )


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(settings)) as test_client:
        yield test_client
