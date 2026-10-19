import json
from base64 import b64encode
from collections.abc import Generator
from datetime import UTC, datetime

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from svix.webhooks import Webhook

from app.core.config import Settings, get_settings
from app.database import get_session
from app.main import app
from app.models import Base, User


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def session() -> Generator[Session]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(User(clerk_user_id="user_deleted"))
        session.commit()
        yield session


@pytest.mark.anyio
async def test_signed_clerk_deletion_removes_local_user(session: Session) -> None:
    secret = "whsec_" + b64encode(b"test-secret-for-webhook").decode()
    body = json.dumps(
        {
            "type": "user.deleted",
            "data": {"id": "user_deleted"},
        },
        separators=(",", ":"),
    )
    message_id = "msg_test"
    timestamp = datetime.now(UTC)
    signature = Webhook(secret).sign(message_id, timestamp, body)

    def session_dependency() -> Generator[Session]:
        yield session

    app.dependency_overrides[get_session] = session_dependency
    app.dependency_overrides[get_settings] = lambda: Settings(
        DATABASE_URL="sqlite://",
        CLERK_WEBHOOK_SIGNING_SECRET=secret,
    )
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.post(
                "/webhooks/clerk",
                content=body,
                headers={
                    "content-type": "application/json",
                    "svix-id": message_id,
                    "svix-timestamp": str(int(timestamp.timestamp())),
                    "svix-signature": signature,
                },
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 204
    assert session.scalar(select(User)) is None


@pytest.mark.anyio
async def test_unsigned_clerk_webhook_is_rejected(session: Session) -> None:
    secret = "whsec_" + b64encode(b"test-secret-for-webhook").decode()

    def session_dependency() -> Generator[Session]:
        yield session

    app.dependency_overrides[get_session] = session_dependency
    app.dependency_overrides[get_settings] = lambda: Settings(
        DATABASE_URL="sqlite://",
        CLERK_WEBHOOK_SIGNING_SECRET=secret,
    )
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.post(
                "/webhooks/clerk",
                json={"type": "user.deleted", "data": {"id": "user_deleted"}},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 400
