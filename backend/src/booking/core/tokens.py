"""jwt access tokens."""

import uuid
from dataclasses import dataclass
from datetime import timedelta

import jwt

from booking.core.clock import Clock
from booking.domain.enums import Role

ALGORITHM = "HS256"


class InvalidTokenError(Exception):
    """the token is malformed, forged or expired."""


@dataclass(frozen=True)
class TokenClaims:
    user_id: uuid.UUID
    role: Role


class TokenService:
    def __init__(self, *, secret: str, expires_minutes: int, clock: Clock) -> None:
        self._secret = secret
        self._ttl = timedelta(minutes=expires_minutes)
        self._clock = clock

    def issue(self, user_id: uuid.UUID, role: Role) -> str:
        issued_at = self._clock.now()
        claims = {"sub": str(user_id), "role": role.value, "iat": issued_at, "exp": issued_at + self._ttl}
        return jwt.encode(claims, self._secret, algorithm=ALGORITHM)

    def decode(self, token: str) -> TokenClaims:
        try:
            # pyjwt would check exp/iat against the wall clock; we check them against the injected clock instead
            claims = jwt.decode(
                token,
                self._secret,
                algorithms=[ALGORITHM],
                options={"require": ["sub", "exp"], "verify_exp": False, "verify_iat": False},
            )
            if int(claims["exp"]) <= self._clock.now().timestamp():
                raise InvalidTokenError("token has expired")
            return TokenClaims(user_id=uuid.UUID(claims["sub"]), role=Role(claims.get("role", Role.USER)))
        except (jwt.PyJWTError, ValueError, TypeError) as exc:
            raise InvalidTokenError(str(exc)) from exc
