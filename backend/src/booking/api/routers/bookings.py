"""booking endpoints: book tickets, list and cancel my bookings."""

import uuid

from fastapi import APIRouter, Depends, status

from booking.api.deps import get_booking_service, get_clock, get_current_user
from booking.core.clock import Clock
from booking.db.models import User
from booking.schemas.bookings import BookingOut, BookRequest
from booking.services.bookings import BookingService

router = APIRouter(tags=["bookings"])


@router.post(
    "/events/{event_id}/book",
    status_code=status.HTTP_201_CREATED,
    response_model=BookingOut,
    summary="Book tickets for an event",
)
def book_tickets(
    event_id: uuid.UUID,
    payload: BookRequest,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
    clock: Clock = Depends(get_clock),
) -> BookingOut:
    booking = service.book(user_id=user.id, event_id=event_id, tickets=payload.tickets)
    return BookingOut.build(booking, clock.now())


@router.get("/bookings/me", response_model=list[BookingOut], summary="My bookings, newest first")
def my_bookings(
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
    clock: Clock = Depends(get_clock),
) -> list[BookingOut]:
    now = clock.now()
    return [BookingOut.build(booking, now) for booking in service.for_user(user.id)]


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut, summary="Cancel one of my bookings")
def cancel_booking(
    booking_id: uuid.UUID,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
    clock: Clock = Depends(get_clock),
) -> BookingOut:
    booking = service.cancel(user_id=user.id, booking_id=booking_id)
    return BookingOut.build(booking, clock.now())
