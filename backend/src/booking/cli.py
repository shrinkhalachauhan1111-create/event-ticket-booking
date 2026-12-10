"""operator commands: python -m booking.cli <command> --help."""

import argparse
import sys
from collections.abc import Sequence

from pydantic import ValidationError

from booking.core.clock import Clock, SystemClock
from booking.core.errors import DomainError
from booking.core.security import PasswordHasher
from booking.core.settings import Settings
from booking.db.session import build_engine, build_session_factory
from booking.domain.enums import Role
from booking.repositories.users import UserRepository
from booking.schemas.auth import RegisterRequest
from booking.seed import seed
from booking.services.auth import AuthService

EXIT_OK, EXIT_FAILED, EXIT_INVALID = 0, 1, 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="booking", description="Event ticket booking operator commands.")
    commands = parser.add_subparsers(dest="command", required=True)

    admin = commands.add_parser("create-admin", help="create an admin account")
    admin.add_argument("--email", required=True)
    admin.add_argument("--password", required=True)
    admin.add_argument("--name", required=True, help="full name")

    commands.add_parser("seed", help="create demo accounts, events and bookings (safe to re-run)")
    return parser


def create_admin(settings: Settings, *, email: str, password: str, name: str) -> int:
    try:
        # same validation as public registration, so admins cannot have weaker passwords
        request = RegisterRequest(email=email, password=password, full_name=name)
    except ValidationError as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        return EXIT_INVALID

    engine = build_engine(settings.database_url)
    try:
        with build_session_factory(engine).begin() as session:
            service = AuthService(UserRepository(session), PasswordHasher(settings.bcrypt_rounds))
            user = service.register(
                email=request.email, full_name=request.full_name, password=request.password, role=Role.ADMIN
            )
            print(f"created admin {user.email}")
    except DomainError as exc:
        print(exc.message, file=sys.stderr)
        return EXIT_FAILED
    finally:
        engine.dispose()
    return EXIT_OK


def seed_demo(settings: Settings, clock: Clock) -> int:
    engine = build_engine(settings.database_url)
    try:
        created = seed(build_session_factory(engine), PasswordHasher(settings.bcrypt_rounds), clock)
    finally:
        engine.dispose()
    print("\n".join(f"created {item}" for item in created) or "nothing to do: demo data already present")
    return EXIT_OK


def main(argv: Sequence[str] | None = None, settings: Settings | None = None, clock: Clock | None = None) -> int:
    args = _parser().parse_args(argv)
    settings = settings or Settings()
    if args.command == "create-admin":
        return create_admin(settings, email=args.email, password=args.password, name=args.name)
    if args.command == "seed":
        return seed_demo(settings, clock or SystemClock())
    raise NotImplementedError(args.command)  # argparse rejects unknown commands before this


if __name__ == "__main__":
    raise SystemExit(main())
