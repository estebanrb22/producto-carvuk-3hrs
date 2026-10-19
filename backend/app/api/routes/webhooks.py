from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import ValidationError
from sqlalchemy.orm import Session
from svix.webhooks import Webhook, WebhookVerificationError

from app.core.config import Settings, get_settings
from app.database import get_session
from app.schemas.webhook import ClerkWebhookEvent, SiiWebhookRequest
from app.services.issuance import (
    ConflictingIssuanceResultError,
    IssuanceNotFoundError,
    apply_issued_result,
)
from app.services.users import delete_user_by_clerk_id

router = APIRouter(tags=["webhooks"])


@router.post("/webhooks/clerk", status_code=status.HTTP_204_NO_CONTENT)
async def clerk_webhook(
    request: Request,
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> Response:
    if not settings.clerk_webhook_signing_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Clerk webhook is not configured",
        )

    payload = await request.body()
    try:
        event_data = Webhook(settings.clerk_webhook_signing_secret).verify(
            payload,
            dict(request.headers),
        )
        event = ClerkWebhookEvent.model_validate(event_data)
    except (WebhookVerificationError, ValidationError) as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid Clerk webhook",
        ) from error

    if event.type == "user.deleted":
        delete_user_by_clerk_id(session, event.data.id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/webhooks/sii", status_code=status.HTTP_204_NO_CONTENT)
def sii_webhook(
    payload: SiiWebhookRequest,
    session: Session = Depends(get_session),
) -> Response:
    try:
        apply_issued_result(session, payload)
    except IssuanceNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issuance not found",
        ) from error
    except ConflictingIssuanceResultError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Issuance result conflicts with the stored document",
        ) from error

    return Response(status_code=status.HTTP_204_NO_CONTENT)
