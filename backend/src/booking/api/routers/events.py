"""event catalogue endpoints. every route needs a logged-in user; writes need an admin."""

from fastapi import APIRouter, Depends, status

from booking.api.deps import get_event_service, require_admin
from booking.schemas.events import EventCreate, EventOut
from booking.services.events import EventService, NewEvent

router = APIRouter(prefix="/events", tags=["events"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=EventOut,
    dependencies=[Depends(require_admin)],
    summary="Create an event (admin)",
)
def create_event(payload: EventCreate, service: EventService = Depends(get_event_service)) -> EventOut:
    return EventOut.model_validate(service.create(NewEvent(**payload.model_dump())))
