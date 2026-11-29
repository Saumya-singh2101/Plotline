from fastapi import APIRouter, Depends, status

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    RefreshRequest,
    RegisterResponse,
    TokenResponse,
    UserResponse
)

from app.services.auth_service import AuthService
from app.security.auth import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED
)
def register(data: RegisterRequest):
    return AuthService.register(data)


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(data: LoginRequest):
    return AuthService.login(data)


@router.post(
    "/refresh",
    response_model=TokenResponse
)
def refresh(data: RefreshRequest):
    return AuthService.refresh(data)


@router.get(
    "/me",
    response_model=UserResponse
)
def get_me(
    current_user: UserResponse = Depends(get_current_user)
):
    return current_user
