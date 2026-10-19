import ipaddress
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SiiWebhookRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    document_id: int = Field(alias="documentId", gt=0)
    status: Literal["issued"]
    sii_code: str = Field(alias="siiCode", min_length=1, max_length=100)
    pdf_url: str = Field(alias="pdfUrl", min_length=1, max_length=2048)

    @field_validator("sii_code")
    @classmethod
    def validate_sii_code(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("SII code must not be blank")
        return normalized

    @field_validator("pdf_url")
    @classmethod
    def validate_pdf_url(cls, value: str) -> str:
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError("PDF URL must use HTTPS")
        if parsed.username or parsed.password:
            raise ValueError("PDF URL must not contain credentials")
        if parsed.hostname.lower() == "localhost":
            raise ValueError("PDF URL host is not public")
        try:
            address = ipaddress.ip_address(parsed.hostname)
        except ValueError:
            return value
        if not address.is_global:
            raise ValueError("PDF URL host is not public")
        return value


class ClerkDeletedUserData(BaseModel):
    id: str = Field(min_length=1, max_length=255)


class ClerkWebhookEvent(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: str
    data: ClerkDeletedUserData
