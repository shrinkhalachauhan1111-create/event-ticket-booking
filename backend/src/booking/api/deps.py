"""request-scoped dependencies: session, clock, current user and service wiring."""

from collections.abc import Iterator

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from booking.core.clock import Clock
from booking.core.errors import ForbiddenError, UnauthorizedError
from booking.core.security import PasswordHasher
from booking.core.tokens import InvalidTokenError, TokenService
from booking.db.models import User
from booking.domain.enums import Role
from booking.repositories.bookings import BookingRepository
from booking.repositories.events import EventRepository
from booking.repositories.users import UserRepository
from booking.services.auth import AuthService
from booking.services.bookings import BookingService
from booking.services.events import EventService

# auto_error=False so a missing header goes through our error contract instead of fastapi's default
_bearer = HTTPBearer(auto_error=False)


def get_session(request: Request) -> Iterator[Session]:
    """one transaction per request: commit on success, roll back on any error."""
    with request.app.state.session_factory.begin() as session:
        yield session


def get_clock(request: Request) -> Clock:
    clock: Clock = request.app.state.clock
    return clock


def get_token_service(request: Request, clock: Clock = Depends(get_clock)) -> TokenService:
    settings = request.app.state.settings
    return TokenService(secret=settings.jwt_secret, expires_minutes=settings.jwt_expires_minutes, clock=clock)


def get_password_hasher(request: Request) -> PasswordHasher:
    hasher: PasswordHasher = request.app.state.password_hasher
    return hasher


def get_auth_service(
    session: Session = Depends(get_session), hasher: PasswordHasher = Depends(get_password_hasher)
) -> AuthService:
    return AuthService(UserRepository(session), hasher)


def get_event_service(session: Session = Depends(get_session), clock: Clock = Depends(get_clock)) -> EventService:
    return EventService(EventRepository(session), clock)


def get_booking_service(session: Session = Depends(get_session), clock: Clock = Depends(get_clock)) -> BookingService:
    return BookingService(EventRepository(session), BookingRepository(session), clock)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    tokens: TokenService = Depends(get_token_service),
    session: Session = Depends(get_session),
) -> User:
    if credentials is None:
        raise UnauthorizedError("Authentication required.")
    try:
        claims = tokens.decode(credentials.credentials)
    except InvalidTokenError as exc:
        raise UnauthorizedError("Invalid or expired token.") from exc
    # the role is re-read from the database, so a demoted or deleted user loses access immediately
    user = UserRepository(session).get(claims.user_id)
    if user is None:
        raise UnauthorizedError("Invalid or expired token.")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role is not Role.ADMIN:
        raise ForbiddenError("Only admins can do this.")
    return user
