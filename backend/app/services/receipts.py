from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.constants import TAX_RATE
from app.models import Product, Receipt, ReceiptIssuance, ReceiptProduct
from app.schemas.receipt import CreateReceiptRequest


class ProductsNotFoundError(Exception):
    def __init__(self, product_ids: list[int]) -> None:
        self.product_ids = product_ids
        super().__init__(f"Products not found: {product_ids}")


def _receipt_query():
    return select(Receipt).options(
        selectinload(Receipt.items),
        joinedload(Receipt.issuance),
    )


def get_receipt(session: Session, receipt_id: int, user_id: int) -> Receipt | None:
    return session.scalar(
        _receipt_query().where(
            Receipt.id == receipt_id,
            Receipt.user_id == user_id,
        )
    )


def list_user_receipts(session: Session, user_id: int) -> list[Receipt]:
    query = (
        _receipt_query()
        .where(Receipt.user_id == user_id)
        .order_by(Receipt.created_at.desc(), Receipt.id.desc())
    )
    return list(session.scalars(query).unique())


def create_receipt(
    session: Session,
    user_id: int,
    data: CreateReceiptRequest,
) -> Receipt:
    product_ids = [item.product_id for item in data.items]
    products = {
        product.id: product
        for product in session.scalars(
            select(Product).where(Product.id.in_(product_ids))
        )
    }
    missing_product_ids = sorted(set(product_ids) - products.keys())
    if missing_product_ids:
        raise ProductsNotFoundError(missing_product_ids)

    net_amount = sum(
        products[item.product_id].price * item.quantity for item in data.items
    )
    tax_amount = int(
        (Decimal(net_amount) * TAX_RATE).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP,
        )
    )
    receipt = Receipt(
        user_id=user_id,
        net_amount=net_amount,
        tax_rate=TAX_RATE,
        tax_amount=tax_amount,
        total_amount=net_amount + tax_amount,
        items=[
            ReceiptProduct(
                product=products[item.product_id],
                product_name=products[item.product_id].name,
                quantity=item.quantity,
                unit_price=products[item.product_id].price,
            )
            for item in data.items
        ],
        issuance=ReceiptIssuance(),
    )
    session.add(receipt)
    session.flush()
    receipt_id = receipt.id
    session.commit()

    created_receipt = get_receipt(session, receipt_id, user_id)
    if created_receipt is None:
        raise RuntimeError("Created receipt could not be loaded")
    return created_receipt
