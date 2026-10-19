import httpx
from clerk_backend_api import Clerk
from clerk_backend_api.security.types import AuthenticateRequestOptions
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database import get_session
from app.models import User
from app.services.users import get_or_create_user


def get_current_user(
    request: Request,
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> User:
    if not settings.clerk_secret_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured",
        )

    clerk_request = httpx.Request(
        method=request.method,
        url=str(request.url),
        headers=request.headers.raw,
    )
    try:
        with Clerk(bearer_auth=settings.clerk_secret_key) as clerk:
            request_state = clerk.authenticate_request(
                clerk_request,
                AuthenticateRequestOptions(
                    authorized_parties=settings.authorized_parties,
                ),
            )
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is unavailable",
        ) from error

    is_authenticated = getattr(
        request_state,
        "is_authenticated",
        getattr(request_state, "is_signed_in", False),
    )
    payload = request_state.payload or {}
    clerk_user_id = payload.get("sub")
    if not is_authenticated or not isinstance(clerk_user_id, str):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return get_or_create_user(session, clerk_user_id)
