"""add commerce domain

Revision ID: 4d92f8c2199c
Revises: 
Create Date: 2026-10-08 14:42:38.232684
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "4d92f8c2199c"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("price", sa.Integer(), nullable=False),
        sa.CheckConstraint("price > 0", name="ck_products_price_positive"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name", name="uq_products_name"),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "receipts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("net_amount", sa.Integer(), nullable=False),
        sa.Column("total_amount", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "net_amount > 0",
            name="ck_receipts_net_amount_positive",
        ),
        sa.CheckConstraint(
            "total_amount >= net_amount",
            name="ck_receipts_total_not_less_than_net",
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_receipts_user_id"),
        "receipts",
        ["user_id"],
        unique=False,
    )
    op.create_table(
        "receipt_products",
        sa.Column("receipt_id", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "quantity > 0",
            name="ck_receipt_products_quantity_positive",
        ),
        sa.CheckConstraint(
            "unit_price > 0",
            name="ck_receipt_products_unit_price_positive",
        ),
        sa.ForeignKeyConstraint(
            ["product_id"],
            ["products.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["receipt_id"],
            ["receipts.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("receipt_id", "product_id"),
    )


def downgrade() -> None:
    op.drop_table("receipt_products")
    op.drop_index(op.f("ix_receipts_user_id"), table_name="receipts")
    op.drop_table("receipts")
    op.drop_table("users")
    op.drop_table("products")
