import logging
import time

from app.clients import DocumentIssuerClient
from app.core.config import get_settings
from app.database import SessionLocal
from app.services.issuance import claim_next_issuance, dispatch_issuance


def main() -> None:
    settings = get_settings()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    while True:
        if not settings.document_issuance_enabled:
            time.sleep(settings.document_worker_poll_seconds)
            continue
        if not settings.document_issuer_url or not settings.document_callback_url:
            raise RuntimeError("Document issuer and callback URLs must be configured")

        client = DocumentIssuerClient(
            issuer_url=settings.document_issuer_url,
            callback_url=settings.document_callback_url,
            timeout_seconds=settings.document_issuer_timeout_seconds,
        )
        with SessionLocal() as session:
            issuance = claim_next_issuance(session)
            if issuance is not None:
                receipt_id = issuance.receipt_id
                dispatch_issuance(session, issuance, client)
                logging.info("Processed issuance for receipt %s", receipt_id)
                continue

        time.sleep(settings.document_worker_poll_seconds)


if __name__ == "__main__":
    main()
