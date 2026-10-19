from collections.abc import Generator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import get_session
from app.main import app
from app.models import Base, Product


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
        yield session


@pytest.fixture
def catalog(session: Session) -> None:
    session.add_all(
        [
            Product(id=1, name="aceite", price=2000),
            Product(id=2, name="leche", price=1000),
            Product(id=3, name="pan", price=500),
        ]
    )
    session.commit()


@pytest.fixture
def override_session(session: Session) -> Generator[None]:
    def dependency() -> Generator[Session]:
        yield session

    app.dependency_overrides[get_session] = dependency
    yield
    app.dependency_overrides.pop(get_session)


@pytest.mark.anyio
async def test_products_are_ordered_by_name(
    catalog: None,
    override_session: None,
) -> None:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/api/products")

    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "name": "aceite", "price": 2000},
        {"id": 2, "name": "leche", "price": 1000},
        {"id": 3, "name": "pan", "price": 500},
    ]
