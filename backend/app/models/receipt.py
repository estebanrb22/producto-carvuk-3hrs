from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.product import Product
    from app.models.receipt_issuance import ReceiptIssuance
    from app.models.user import User


class Receipt(Base):
    __tablename__ = "receipts"
    __table_args__ = (
        CheckConstraint("net_amount > 0", name="ck_receipts_net_amount_positive"),
        CheckConstraint("tax_amount >= 0", name="ck_receipts_tax_amount_nonnegative"),
        CheckConstraint("tax_rate > 0", name="ck_receipts_tax_rate_positive"),
        CheckConstraint(
            "total_amount = net_amount + tax_amount",
            name="ck_receipts_total_matches_components",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
    )
    net_amount: Mapped[int] = mapped_column(BigInteger)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5, 4))
    tax_amount: Mapped[int] = mapped_column(BigInteger)
    total_amount: Mapped[int] = mapped_column(BigInteger)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
    )

    buyer: Mapped[User] = relationship(back_populates="receipts")
    items: Mapped[list[ReceiptProduct]] = relationship(
        back_populates="receipt",
        cascade="all, delete-orphan",
        order_by="ReceiptProduct.product_id",
        passive_deletes=True,
    )
    issuance: Mapped[ReceiptIssuance] = relationship(
        back_populates="receipt",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
    )


class ReceiptProduct(Base):
    __tablename__ = "receipt_products"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_receipt_products_quantity_positive"),
        CheckConstraint(
            "unit_price > 0",
            name="ck_receipt_products_unit_price_positive",
        ),
    )

    receipt_id: Mapped[int] = mapped_column(
        ForeignKey("receipts.id", ondelete="CASCADE"),
        primary_key=True,
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        primary_key=True,
    )
    product_name: Mapped[str] = mapped_column(String(255))
    quantity: Mapped[int]
    unit_price: Mapped[int] = mapped_column(BigInteger)

    receipt: Mapped[Receipt] = relationship(back_populates="items")
    product: Mapped[Product] = relationship(back_populates="receipt_items")
