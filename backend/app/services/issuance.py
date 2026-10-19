from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.clients import DocumentIssuerClient, IssuerRequestError
from app.models import ReceiptIssuance
from app.schemas.webhook import SiiWebhookRequest


class IssuanceNotFoundError(Exception):
    pass


class ConflictingIssuanceResultError(Exception):
    pass


def claim_next_issuance(session: Session) -> ReceiptIssuance | None:
    issuance = session.scalar(
        select(ReceiptIssuance)
        .where(ReceiptIssuance.dispatch_status == "queued")
        .order_by(ReceiptIssuance.created_at, ReceiptIssuance.receipt_id)
        .with_for_update(skip_locked=True)
        .limit(1)
    )
    if issuance is None:
        return None

    issuance.dispatch_status = "processing"
    issuance.attempt_count += 1
    issuance.last_attempt_at = datetime.now(UTC)
    session.commit()
    return issuance


def dispatch_issuance(
    session: Session,
    issuance: ReceiptIssuance,
    client: DocumentIssuerClient,
) -> None:
    try:
        client.request_issuance(issuance.receipt_id)
    except IssuerRequestError as error:
        stored = session.get(
            ReceiptIssuance,
            issuance.receipt_id,
            populate_existing=True,
        )
        if stored is None:
            return
        stored.dispatch_status = "failed"
        stored.last_error = str(error)
        if stored.status != "issued":
            stored.status = "failed"
        session.commit()
        return

    stored = session.get(
        ReceiptIssuance,
        issuance.receipt_id,
        populate_existing=True,
    )
    if stored is None:
        return
    stored.dispatch_status = "submitted"
    stored.submitted_at = datetime.now(UTC)
    stored.last_error = None
    session.commit()


def apply_issued_result(session: Session, payload: SiiWebhookRequest) -> None:
    issuance = session.scalar(
        select(ReceiptIssuance)
        .where(ReceiptIssuance.receipt_id == payload.document_id)
        .with_for_update()
    )
    if issuance is None:
        raise IssuanceNotFoundError

    if issuance.status == "issued":
        same_result = (
            issuance.sii_code == payload.sii_code
            and issuance.pdf_url == payload.pdf_url
        )
        if same_result:
            return
        raise ConflictingIssuanceResultError

    issuance.status = "issued"
    issuance.sii_code = payload.sii_code
    issuance.pdf_url = payload.pdf_url
    issuance.issued_at = datetime.now(UTC)
    issuance.last_error = None
    session.commit()
