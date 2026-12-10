"""event catalogue endpoints. every route needs a logged-in user; writes need an admin."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from booking.api.deps import get_current_user, get_event_service, require_admin
from booking.schemas.events import (
    AddSeatsRequest,
    EventCreate,
    EventOut,
    EventPage,
    EventSearchParams,
    EventUpdate,
)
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


# declared before /{event_id} so "search" is not parsed as an event id
@router.get("/search", response_model=EventPage, dependencies=[Depends(get_current_user)], summary="Search events")
def search_events(
    params: Annotated[EventSearchParams, Query()], service: EventService = Depends(get_event_service)
) -> EventPage:
    events, total = service.search(params.to_filters(), limit=params.limit, offset=params.offset)
    return EventPage(
        items=[EventOut.model_validate(event) for event in events],
        total=total,
        limit=params.limit,
        offset=params.offset,
    )


@router.get("/{event_id}", response_model=EventOut, dependencies=[Depends(get_current_user)], summary="One event")
def get_event(event_id: uuid.UUID, service: EventService = Depends(get_event_service)) -> EventOut:
    return EventOut.model_validate(service.get(event_id))


@router.put(
    "/{event_id}", response_model=EventOut, dependencies=[Depends(require_admin)], summary="Update an event (admin)"
)
def update_event(
    event_id: uuid.UUID, payload: EventUpdate, service: EventService = Depends(get_event_service)
) -> EventOut:
    return EventOut.model_validate(service.update(event_id, payload.changes()))


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_admin)],
    summary="Delete an event (admin)",
)
def delete_event(event_id: uuid.UUID, service: EventService = Depends(get_event_service)) -> None:
    service.delete(event_id)


@router.post(
    "/{event_id}/add-seats",
    response_model=EventOut,
    dependencies=[Depends(require_admin)],
    summary="Add seats to an event (admin)",
)
def add_seats(
    event_id: uuid.UUID, payload: AddSeatsRequest, service: EventService = Depends(get_event_service)
) -> EventOut:
    return EventOut.model_validate(service.add_seats(event_id, payload.seats))
