from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Carrito Feliz API"
    environment: str = "development"
    database_url: str = Field(alias="DATABASE_URL")
    clerk_secret_key: str = Field(default="", alias="CLERK_SECRET_KEY")
    clerk_authorized_parties: str = Field(
        default="http://localhost:5173",
        alias="CLERK_AUTHORIZED_PARTIES",
    )
    clerk_webhook_signing_secret: str = Field(
        default="",
        alias="CLERK_WEBHOOK_SIGNING_SECRET",
    )
    document_issuer_url: str = Field(default="", alias="DOCUMENT_ISSUER_URL")
    document_callback_url: str = Field(default="", alias="DOCUMENT_CALLBACK_URL")
    document_issuance_enabled: bool = Field(
        default=False,
        alias="DOCUMENT_ISSUANCE_ENABLED",
    )
    document_issuer_timeout_seconds: float = Field(
        default=10,
        gt=0,
        alias="DOCUMENT_ISSUER_TIMEOUT_SECONDS",
    )
    document_worker_poll_seconds: float = Field(
        default=2,
        gt=0,
        alias="DOCUMENT_WORKER_POLL_SECONDS",
    )

    @property
    def authorized_parties(self) -> list[str]:
        return [
            party.strip()
            for party in self.clerk_authorized_parties.split(",")
            if party.strip()
        ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
