from types import SimpleNamespace

import pytest
from fastapi import HTTPException, Request
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.api.dependencies import auth
from app.core.config import Settings
from app.models import Base, User


class FakeClerk:
    state = SimpleNamespace(
        is_authenticated=True,
        payload={"sub": "user_clerk"},
    )

    def __init__(self, bearer_auth: str) -> None:
        assert bearer_auth == "test-secret"

    def __enter__(self) -> "FakeClerk":
        return self

    def __exit__(self, *_args) -> None:
        return None

    def authenticate_request(self, _request, options):
        assert options.authorized_parties == ["http://localhost:5173"]
        return self.state


def request() -> Request:
    return Request(
        {
            "type": "http",
            "method": "GET",
            "scheme": "http",
            "server": ("test", 80),
            "path": "/api/receipts",
            "query_string": b"",
            "headers": [(b"authorization", b"Bearer token")],
        }
    )


def settings() -> Settings:
    return Settings(
        DATABASE_URL="sqlite://",
        CLERK_SECRET_KEY="test-secret",
        CLERK_AUTHORIZED_PARTIES="http://localhost:5173",
    )


def test_verified_clerk_subject_resolves_one_local_user(monkeypatch) -> None:
    monkeypatch.setattr(auth, "Clerk", FakeClerk)
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        first = auth.get_current_user(request(), session, settings())
        second = auth.get_current_user(request(), session, settings())
        assert first.id == second.id
        assert session.scalars(select(User)).all() == [first]


def test_invalid_clerk_session_is_unauthorized(monkeypatch) -> None:
    monkeypatch.setattr(auth, "Clerk", FakeClerk)
    FakeClerk.state = SimpleNamespace(is_authenticated=False, payload=None)
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session, pytest.raises(HTTPException) as error:
        auth.get_current_user(request(), session, settings())

    assert error.value.status_code == 401
    FakeClerk.state = SimpleNamespace(
        is_authenticated=True,
        payload={"sub": "user_clerk"},
    )
