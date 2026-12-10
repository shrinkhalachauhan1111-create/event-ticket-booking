"""event catalogue endpoints. every route needs a logged-in user; writes need an admin."""

import uuid

from fastapi import APIRouter, Depends, status

from booking.api.deps import get_current_user, get_event_service, require_admin
from booking.schemas.events import EventCreate, EventOut
from booking.services.events import EventService, NewEvent

router = APIRouter(prefix="/events", tags=["events"])


@router.get(
    "",
    response_model=list[EventOut],
    dependencies=[Depends(get_current_user)],
    summary="Upcoming events, soonest first",
)
def list_events(service: EventService = Depends(get_event_service)) -> list[EventOut]:
    return [EventOut.model_validate(event) for event in service.list_upcoming()]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=EventOut,
    dependencies=[Depends(require_admin)],
    summary="Create an event (admin)",
)
def create_event(payload: EventCreate, service: EventService = Depends(get_event_service)) -> EventOut:
    return EventOut.model_validate(service.create(NewEvent(**payload.model_dump())))


@router.get("/{event_id}", response_model=EventOut, dependencies=[Depends(get_current_user)], summary="One event")
def get_event(event_id: uuid.UUID, service: EventService = Depends(get_event_service)) -> EventOut:
    return EventOut.model_validate(service.get(event_id))
