"""registration and login rules."""

from sqlalchemy.exc import IntegrityError

from booking.core.errors import ConflictError, UnauthorizedError
from booking.core.security import PasswordHasher
from booking.db.models import User
from booking.domain.enums import Role
from booking.repositories.users import UserRepository


class EmailTakenError(ConflictError):
    """an account with this email already exists."""

    code = "EMAIL_TAKEN"


class InvalidCredentialsError(UnauthorizedError):
    """email or password is wrong; deliberately does not say which."""

    code = "INVALID_CREDENTIALS"


class AuthService:
    def __init__(self, users: UserRepository, hasher: PasswordHasher) -> None:
        self._users = users
        self._hasher = hasher

    def register(self, *, email: str, full_name: str, password: str, role: Role = Role.USER) -> User:
        email = email.strip().lower()
        if self._users.get_by_email(email) is not None:
            raise EmailTakenError("An account with this email already exists.")
        user = User(email=email, full_name=full_name, password_hash=self._hasher.hash(password), role=role)
        try:
            return self._users.add(user)
        except IntegrityError as exc:
            # two concurrent registrations can both pass the check above; the unique index decides
            raise EmailTakenError("An account with this email already exists.") from exc

    def authenticate(self, *, email: str, password: str) -> User:
        user = self._users.get_by_email(email)
        # always run bcrypt, even for unknown emails, so response time does not reveal which accounts exist
        password_ok = self._hasher.verify(password, user.password_hash if user else None)
        if user is None or not password_ok:
            raise InvalidCredentialsError("Invalid email or password.")
        return user
