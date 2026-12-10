"""application factory: builds the fastapi app and wires routers."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from booking.api.routers import auth, bookings, events, health
from booking.core.clock import Clock, SystemClock
from booking.core.errors import register_error_handlers
from booking.core.logging import configure_logging
from booking.core.security import PasswordHasher
from booking.core.settings import Settings
from booking.db.session import build_engine, build_session_factory

API_PREFIX = "/api"


def create_app(settings: Settings | None = None, clock: Clock | None = None) -> FastAPI:
    """build a fresh app; a factory keeps tests isolated and lets them inject settings and a clock."""
    settings = settings or Settings()
    configure_logging(settings.log_level)
    app = FastAPI(
        title="Event Ticket Booking API",
        version="0.1.0",
        description="Browse, search and book event tickets. Admins manage events and seats.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    engine = build_engine(settings.database_url)
    app.state.settings = settings
    app.state.clock = clock or SystemClock()
    # built once: the hasher precomputes a dummy hash used to equalise login timing
    app.state.password_hasher = PasswordHasher(settings.bcrypt_rounds)
    app.state.engine = engine
    app.state.session_factory = build_session_factory(engine)

    register_error_handlers(app)
    app.include_router(health.router, prefix=API_PREFIX)
    app.include_router(auth.router, prefix=API_PREFIX)
    app.include_router(events.router, prefix=API_PREFIX)
    app.include_router(bookings.router, prefix=API_PREFIX)
    return app
