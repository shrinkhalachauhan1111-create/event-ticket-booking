"""request-scoped dependencies: database session and service wiring."""

from collections.abc import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from booking.repositories.users import UserRepository
from booking.services.auth import AuthService


def get_session(request: Request) -> Iterator[Session]:
    """one transaction per request: commit on success, roll back on any error."""
    with request.app.state.session_factory.begin() as session:
        yield session


def get_auth_service(session: Session = Depends(get_session)) -> AuthService:
    return AuthService(UserRepository(session))
