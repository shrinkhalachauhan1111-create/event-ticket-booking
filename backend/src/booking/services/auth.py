"""registration and login rules."""

from sqlalchemy.exc import IntegrityError

from booking.core.errors import ConflictError
from booking.core.security import hash_password
from booking.db.models import User
from booking.domain.enums import Role
from booking.repositories.users import UserRepository


class EmailTakenError(ConflictError):
    """an account with this email already exists."""

    code = "EMAIL_TAKEN"


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def register(self, *, email: str, full_name: str, password: str) -> User:
        email = email.strip().lower()
        if self._users.get_by_email(email) is not None:
            raise EmailTakenError("An account with this email already exists.")
        # self-registration can only ever create regular users; admins are created by the cli
        user = User(email=email, full_name=full_name, password_hash=hash_password(password), role=Role.USER)
        try:
            return self._users.add(user)
        except IntegrityError as exc:
            # two concurrent registrations can both pass the check above; the unique index decides
            raise EmailTakenError("An account with this email already exists.") from exc
