import httpx


class IssuerRequestError(Exception):
    pass


class DocumentIssuerClient:
    def __init__(
        self,
        issuer_url: str,
        callback_url: str,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.issuer_url = issuer_url
        self.callback_url = callback_url
        self.timeout_seconds = timeout_seconds
        self.transport = transport

    def request_issuance(self, document_id: int) -> None:
        try:
            with httpx.Client(
                follow_redirects=False,
                timeout=self.timeout_seconds,
                transport=self.transport,
            ) as client:
                response = client.post(
                    self.issuer_url,
                    json={
                        "callbackUrl": self.callback_url,
                        "documentId": document_id,
                    },
                )
                response.raise_for_status()
        except httpx.HTTPError as error:
            response = getattr(error, "response", None)
            status_code = getattr(response, "status_code", None)
            error_code = (
                f"issuer_http_{status_code}" if status_code else "issuer_network"
            )
            raise IssuerRequestError(error_code) from error
