"""application factory: builds the fastapi app and wires routers."""

from fastapi import FastAPI

from booking.api.routers import auth, health
from booking.core.errors import register_error_handlers
from booking.core.settings import Settings
from booking.db.session import build_engine, build_session_factory

API_PREFIX = "/api"


def create_app(settings: Settings | None = None) -> FastAPI:
    """build a fresh app; a factory keeps tests isolated from each other."""
    settings = settings or Settings()
    app = FastAPI(title="Event Ticket Booking API", version="0.1.0")

    engine = build_engine(settings.database_url)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = build_session_factory(engine)

    register_error_handlers(app)
    app.include_router(health.router, prefix=API_PREFIX)
    app.include_router(auth.router, prefix=API_PREFIX)
    return app
