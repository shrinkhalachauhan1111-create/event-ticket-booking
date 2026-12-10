"""password hashing. bcrypt is deliberately slow, which is what we want for passwords."""

import bcrypt


class PasswordHasher:
    """bcrypt with a configurable cost, so production stays slow while tests stay fast."""

    def __init__(self, rounds: int = 12) -> None:
        self._rounds = rounds
        # compared against when the email is unknown, so a miss costs the same time as a wrong password
        self._dummy_hash = self.hash("timing-equaliser")

    def hash(self, password: str) -> str:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=self._rounds)).decode()

    def verify(self, password: str, password_hash: str | None) -> bool:
        if password_hash is None:
            bcrypt.checkpw(password.encode(), self._dummy_hash.encode())
            return False
        return bcrypt.checkpw(password.encode(), password_hash.encode())
