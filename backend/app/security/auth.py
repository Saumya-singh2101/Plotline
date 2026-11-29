from fastapi import Depends, HTTPException, status

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from app.database.supabase import get_supabase
from app.schemas.auth import UserResponse


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    )
) -> UserResponse:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing access token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    token = credentials.credentials
    supabase = get_supabase()

    try:
        response = supabase.auth.get_user(token)

    except Exception:
        raise unauthorized

    if response.user is None:
        raise unauthorized

    return UserResponse(
        user_id=response.user.id,
        email=response.user.email
    )