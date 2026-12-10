"""registration and login rules."""

from booking.core.security import hash_password
from booking.db.models import User
from booking.domain.enums import Role
from booking.repositories.users import UserRepository


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def register(self, *, email: str, full_name: str, password: str) -> User:
        # self-registration can only ever create regular users; admins are created by the cli
        user = User(
            email=email.strip().lower(),
            full_name=full_name.strip(),
            password_hash=hash_password(password),
            role=Role.USER,
        )
        return self._users.add(user)
