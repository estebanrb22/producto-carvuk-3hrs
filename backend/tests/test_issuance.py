import json
from collections.abc import Generator
from decimal import Decimal

import httpx
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.clients import DocumentIssuerClient
from app.models import Base, Receipt, ReceiptIssuance, User
from app.schemas.webhook import SiiWebhookRequest
from app.services.issuance import (
    ConflictingIssuanceResultError,
    apply_issued_result,
    claim_next_issuance,
    dispatch_issuance,
)


@pytest.fixture
def session() -> Generator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        user = User(clerk_user_id="user_test")
        receipt = Receipt(
            buyer=user,
            net_amount=1000,
            tax_rate=Decimal("0.15"),
            tax_amount=150,
            total_amount=1150,
            issuance=ReceiptIssuance(),
        )
        session.add(receipt)
        session.commit()
        yield session


def test_worker_sends_exact_contract_and_marks_job_submitted(session: Session) -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(202, request=request)

    issuance = claim_next_issuance(session)
    assert issuance is not None
    client = DocumentIssuerClient(
        "https://issuer.example/request",
        "https://callback.example/webhooks/sii",
        2,
        transport=httpx.MockTransport(handler),
    )
    dispatch_issuance(session, issuance, client)

    stored = session.get(ReceiptIssuance, issuance.receipt_id)
    assert stored is not None
    assert stored.dispatch_status == "submitted"
    assert stored.status == "pending"
    assert json.loads(requests[0].content) == {
        "callbackUrl": "https://callback.example/webhooks/sii",
        "documentId": issuance.receipt_id,
    }


def test_issued_callback_is_idempotent_and_conflicts_are_rejected(
    session: Session,
) -> None:
    issuance = session.query(ReceiptIssuance).one()
    payload = SiiWebhookRequest.model_validate(
        {
            "documentId": issuance.receipt_id,
            "status": "issued",
            "siiCode": "SII-123456",
            "pdfUrl": "https://documents.example/receipt.pdf",
        }
    )
    apply_issued_result(session, payload)
    apply_issued_result(session, payload)

    stored = session.get(ReceiptIssuance, issuance.receipt_id)
    assert stored is not None
    assert stored.status == "issued"
    assert stored.sii_code == "SII-123456"

    conflict = payload.model_copy(update={"sii_code": "SII-999999"})
    with pytest.raises(ConflictingIssuanceResultError):
        apply_issued_result(session, conflict)


def test_worker_failure_does_not_regress_a_concurrent_issued_callback(
    tmp_path,
) -> None:
    engine = create_engine(f"sqlite:///{tmp_path / 'issuance.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as setup_session:
        setup_session.add(
            Receipt(
                buyer=User(clerk_user_id="user_concurrent"),
                net_amount=1000,
                tax_rate=Decimal("0.15"),
                tax_amount=150,
                total_amount=1150,
                issuance=ReceiptIssuance(),
            )
        )
        setup_session.commit()

    with Session(engine, expire_on_commit=False) as worker_session:
        issuance = claim_next_issuance(worker_session)
        assert issuance is not None

        with Session(engine) as callback_session:
            apply_issued_result(
                callback_session,
                SiiWebhookRequest.model_validate(
                    {
                        "documentId": issuance.receipt_id,
                        "status": "issued",
                        "siiCode": "FOLIO/123",
                        "pdfUrl": "https://documents.example/receipt.pdf",
                    }
                ),
            )

        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("issuer unavailable", request=request)

        dispatch_issuance(
            worker_session,
            issuance,
            DocumentIssuerClient(
                "https://issuer.example/request",
                "https://callback.example/webhooks/sii",
                2,
                transport=httpx.MockTransport(handler),
            ),
        )

        stored = worker_session.get(
            ReceiptIssuance,
            issuance.receipt_id,
            populate_existing=True,
        )
        assert stored is not None
        assert stored.status == "issued"
        assert stored.dispatch_status == "failed"
        assert stored.sii_code == "FOLIO/123"


def test_webhook_accepts_nonempty_provider_sii_codes() -> None:
    payload = SiiWebhookRequest.model_validate(
        {
            "documentId": 1,
            "status": "issued",
            "siiCode": "  123456/ABC  ",
            "pdfUrl": "https://documents.example/receipt.pdf",
        }
    )

    assert payload.sii_code == "123456/ABC"


@pytest.mark.parametrize(
    "url",
    [
        "http://documents.example/file.pdf",
        "https://localhost/file.pdf",
        "https://127.0.0.1/file.pdf",
        "javascript:alert(1)",
    ],
)
def test_webhook_rejects_unsafe_pdf_urls(url: str) -> None:
    with pytest.raises(ValueError):
        SiiWebhookRequest.model_validate(
            {
                "documentId": 1,
                "status": "issued",
                "siiCode": "SII-123456",
                "pdfUrl": url,
            }
        )
