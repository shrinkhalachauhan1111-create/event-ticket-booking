"""registration, login and current-user endpoints."""

from fastapi import APIRouter, Depends, status

from booking.api.deps import get_auth_service, get_current_user, get_token_service
from booking.core.tokens import TokenService
from booking.db.models import User
from booking.schemas.auth import LoginRequest, RegisterRequest, TokenOut, UserOut
from booking.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserOut, summary="Register a new user")
def register(payload: RegisterRequest, service: AuthService = Depends(get_auth_service)) -> UserOut:
    user = service.register(email=payload.email, full_name=payload.full_name, password=payload.password)
    return UserOut.model_validate(user)


@router.post("/login", response_model=TokenOut, summary="Exchange credentials for a bearer token")
def login(
    payload: LoginRequest,
    service: AuthService = Depends(get_auth_service),
    tokens: TokenService = Depends(get_token_service),
) -> TokenOut:
    user = service.authenticate(email=payload.email, password=payload.password)
    return TokenOut(access_token=tokens.issue(user.id, user.role), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut, summary="The authenticated user")
def me(user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(user)
