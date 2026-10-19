from collections.abc import Generator
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.constants import TAX_RATE
from app.models import Base, Product, Receipt, ReceiptIssuance, ReceiptProduct, User
from app.seed import seed_database


@pytest.fixture
def session() -> Generator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_receipt_relations_preserve_historical_line_data() -> None:
    user = User(clerk_user_id="user_test")
    product = Product(name="Leche entera", price=1000)
    receipt = Receipt(
        buyer=user,
        net_amount=2000,
        tax_rate=Decimal("0.15"),
        tax_amount=300,
        total_amount=2300,
        issuance=ReceiptIssuance(),
    )
    item = ReceiptProduct(
        product=product,
        product_name="Leche entera",
        quantity=2,
        unit_price=1000,
    )
    receipt.items.append(item)

    assert user.receipts == [receipt]
    assert product.receipt_items == [item]
    assert item.receipt is receipt
    assert receipt.issuance.status is None or receipt.issuance.status == "pending"


def test_product_price_must_be_positive(session: Session) -> None:
    session.add(Product(name="Invalid", price=0))
    with pytest.raises(IntegrityError):
        session.flush()


def test_default_products_are_persisted_idempotently(session: Session) -> None:
    assert seed_database(session) == 6
    session.commit()

    products = {
        product.name: product.price
        for product in session.scalars(select(Product).order_by(Product.name))
    }
    assert products["Leche entera"] == 1290
    assert products["Pan de molde"] == 1890
    assert len(products) == 6

    assert seed_database(session) == 0
    session.commit()


def test_tax_rate_is_an_exact_decimal() -> None:
    assert Decimal("0.15") == TAX_RATE
