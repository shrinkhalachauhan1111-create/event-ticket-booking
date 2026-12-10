"""application factory: builds the fastapi app and wires routers."""

from fastapi import FastAPI

from booking.api.routers import health

API_PREFIX = "/api"


def create_app() -> FastAPI:
    """build a fresh app; a factory keeps tests isolated from each other."""
    app = FastAPI(title="Event Ticket Booking API", version="0.1.0")
    app.include_router(health.router, prefix=API_PREFIX)
    return app
