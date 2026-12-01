from fastapi import HTTPException
from fastapi import status

from app.database.supabase import get_supabase
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    RefreshRequest,
    TokenResponse,
    RegisterResponse
)


class AuthService:

    @staticmethod
    def register(data: RegisterRequest):
        supabase = get_supabase()

        try:
            response = supabase.auth.sign_up({
                "email": data.email,
                "password": data.password
            })

        except Exception as exc:
            import logging
            logging.getLogger(__name__).error(
                "Supabase registration failed: type=%s code=%s status=%s",
                type(exc).__name__,
                getattr(exc, "code", None),
                getattr(exc, "status", None),
            )

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Registration failed"
            ) from exc

        if response.user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Registration failed"
            )

        return RegisterResponse(
            message="Registration request successful. Check email confirmation if required."
        )

    @staticmethod
    def login(data: LoginRequest):
        supabase = get_supabase()

        try:
            response = supabase.auth.sign_in_with_password({
                "email": data.email,
                "password": data.password
            })

        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Login failed",
                headers={"WWW-Authenticate": "Bearer"}
            )

        if response.session is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unable to establish session"
            )

        return TokenResponse(
            access_token=response.session.access_token,
            refresh_token=response.session.refresh_token,
            expires_in=response.session.expires_in
        )

    @staticmethod
    def refresh(data: RefreshRequest):
        supabase = get_supabase()

        try:
            response = supabase.auth.refresh_session(
                data.refresh_token
            )

        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token"
            )

        if response.session is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unable to refresh session"
            )

        return TokenResponse(
            access_token=response.session.access_token,
            refresh_token=response.session.refresh_token,
            expires_in=response.session.expires_in
        )
