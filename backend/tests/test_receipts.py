from collections.abc import Generator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_current_user
from app.database import get_session
from app.main import app
from app.models import Base, Product, User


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
def commerce_data(session: Session) -> None:
    session.add_all(
        [
            User(id=1, clerk_user_id="user_one"),
            User(id=2, clerk_user_id="user_two"),
            Product(id=1, name="Leche entera", price=1000),
            Product(id=2, name="Pan de molde", price=500),
        ]
    )
    session.commit()


@pytest.fixture
def override_dependencies(session: Session) -> Generator[None]:
    def session_dependency() -> Generator[Session]:
        yield session

    def user_dependency() -> User:
        user = session.get(User, 1)
        assert user is not None
        return user

    app.dependency_overrides[get_session] = session_dependency
    app.dependency_overrides[get_current_user] = user_dependency
    yield
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_create_list_and_get_owned_receipt_with_15_percent_tax(
    commerce_data: None,
    override_dependencies: None,
    session: Session,
) -> None:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        create_response = await client.post(
            "/api/receipts",
            json={
                "items": [
                    {"product_id": 1, "quantity": 2},
                    {"product_id": 2, "quantity": 1},
                ]
            },
        )

        assert create_response.status_code == 201
        receipt = create_response.json()
        assert receipt["net_amount"] == 2500
        assert receipt["tax_amount"] == 375
        assert receipt["total_amount"] == 2875
        assert receipt["tax_rate"] == "0.1500"
        assert receipt["issuance"] == {
            "status": "pending",
            "sii_code": None,
            "pdf_url": None,
        }
        assert receipt["items"][0]["product_name"] == "Leche entera"
        assert "user_id" not in receipt

        product = session.get(Product, 1)
        assert product is not None
        product.name = "Leche renombrada"
        product.price = 1500
        session.commit()

        detail_response = await client.get(f"/api/receipts/{receipt['id']}")
        history_response = await client.get("/api/receipts")

    assert detail_response.status_code == 200
    assert detail_response.json()["items"][0]["unit_price"] == 1000
    assert detail_response.json()["items"][0]["product_name"] == "Leche entera"
    assert history_response.json() == [detail_response.json()]


@pytest.mark.anyio
async def test_receipt_detail_is_scoped_to_authenticated_owner(
    commerce_data: None,
    override_dependencies: None,
    session: Session,
) -> None:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        created = await client.post(
            "/api/receipts",
            json={"items": [{"product_id": 1, "quantity": 1}]},
        )
        receipt_id = created.json()["id"]

        def other_user() -> User:
            user = session.get(User, 2)
            assert user is not None
            return user

        app.dependency_overrides[get_current_user] = other_user
        response = await client.get(f"/api/receipts/{receipt_id}")

    assert response.status_code == 404


@pytest.mark.anyio
async def test_receipt_creation_rejects_browser_owned_identity_and_invalid_lines(
    commerce_data: None,
    override_dependencies: None,
) -> None:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        browser_user = await client.post(
            "/api/receipts",
            json={
                "user_id": 2,
                "items": [{"product_id": 1, "quantity": 1}],
            },
        )
        empty = await client.post("/api/receipts", json={"items": []})
        duplicates = await client.post(
            "/api/receipts",
            json={
                "items": [
                    {"product_id": 1, "quantity": 1},
                    {"product_id": 1, "quantity": 2},
                ]
            },
        )
        missing = await client.post(
            "/api/receipts",
            json={"items": [{"product_id": 999, "quantity": 1}]},
        )

    assert browser_user.status_code == 422
    assert empty.status_code == 422
    assert duplicates.status_code == 422
    assert missing.status_code == 404
    assert missing.json()["detail"]["product_ids"] == [999]
