"""registration and login endpoints."""

from fastapi import APIRouter, Depends, status

from booking.api.deps import get_auth_service
from booking.schemas.auth import RegisterRequest, UserOut
from booking.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserOut, summary="Register a new user")
def register(payload: RegisterRequest, service: AuthService = Depends(get_auth_service)) -> UserOut:
    user = service.register(email=payload.email, full_name=payload.full_name, password=payload.password)
    return UserOut.model_validate(user)
