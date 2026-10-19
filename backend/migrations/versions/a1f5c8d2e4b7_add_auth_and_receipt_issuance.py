"""add auth ownership and receipt issuance

Revision ID: a1f5c8d2e4b7
Revises: 4d92f8c2199c
Create Date: 2026-10-19 16:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a1f5c8d2e4b7"
down_revision: str | None = "4d92f8c2199c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("clerk_user_id", sa.String(length=255), nullable=False),
    )
    op.add_column(
        "users",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        op.f("ix_users_clerk_user_id"),
        "users",
        ["clerk_user_id"],
        unique=True,
    )
    op.drop_column("users", "password_hash")
    op.drop_column("users", "name")

    op.alter_column(
        "products",
        "price",
        existing_type=sa.Integer(),
        type_=sa.BigInteger(),
        existing_nullable=False,
    )

    op.drop_constraint(
        "receipts_user_id_fkey",
        "receipts",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "receipts_user_id_fkey",
        "receipts",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.alter_column(
        "receipts",
        "net_amount",
        existing_type=sa.Integer(),
        type_=sa.BigInteger(),
        existing_nullable=False,
    )
    op.alter_column(
        "receipts",
        "total_amount",
        existing_type=sa.Integer(),
        type_=sa.BigInteger(),
        existing_nullable=False,
    )
    op.add_column(
        "receipts",
        sa.Column("tax_rate", sa.Numeric(precision=5, scale=4), nullable=False),
    )
    op.add_column(
        "receipts",
        sa.Column("tax_amount", sa.BigInteger(), nullable=False),
    )
    op.add_column(
        "receipts",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        op.f("ix_receipts_created_at"),
        "receipts",
        ["created_at"],
        unique=False,
    )
    op.drop_constraint(
        "ck_receipts_total_not_less_than_net",
        "receipts",
        type_="check",
    )
    op.create_check_constraint(
        "ck_receipts_tax_amount_nonnegative",
        "receipts",
        "tax_amount >= 0",
    )
    op.create_check_constraint(
        "ck_receipts_tax_rate_positive",
        "receipts",
        "tax_rate > 0",
    )
    op.create_check_constraint(
        "ck_receipts_total_matches_components",
        "receipts",
        "total_amount = net_amount + tax_amount",
    )

    op.add_column(
        "receipt_products",
        sa.Column("product_name", sa.String(length=255), nullable=False),
    )
    op.alter_column(
        "receipt_products",
        "unit_price",
        existing_type=sa.Integer(),
        type_=sa.BigInteger(),
        existing_nullable=False,
    )

    op.create_table(
        "receipt_issuances",
        sa.Column("receipt_id", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.String(length=16),
            server_default="pending",
            nullable=False,
        ),
        sa.Column(
            "dispatch_status",
            sa.String(length=16),
            server_default="queued",
            nullable=False,
        ),
        sa.Column("attempt_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("sii_code", sa.String(length=100), nullable=True),
        sa.Column("pdf_url", sa.Text(), nullable=True),
        sa.Column("last_error", sa.String(length=255), nullable=True),
        sa.Column("last_attempt_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("issued_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'failed', 'issued')",
            name="ck_receipt_issuances_status",
        ),
        sa.CheckConstraint(
            "dispatch_status IN ('queued', 'processing', 'submitted', 'failed')",
            name="ck_receipt_issuances_dispatch_status",
        ),
        sa.CheckConstraint(
            "(status != 'issued') OR "
            "(sii_code IS NOT NULL AND pdf_url IS NOT NULL AND issued_at IS NOT NULL)",
            name="ck_receipt_issuances_issued_fields",
        ),
        sa.ForeignKeyConstraint(
            ["receipt_id"],
            ["receipts.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("receipt_id"),
    )
    op.create_index(
        op.f("ix_receipt_issuances_dispatch_status"),
        "receipt_issuances",
        ["dispatch_status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_receipt_issuances_dispatch_status"),
        table_name="receipt_issuances",
    )
    op.drop_table("receipt_issuances")

    op.alter_column(
        "receipt_products",
        "unit_price",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )
    op.drop_column("receipt_products", "product_name")

    op.drop_constraint(
        "ck_receipts_total_matches_components",
        "receipts",
        type_="check",
    )
    op.drop_constraint(
        "ck_receipts_tax_rate_positive",
        "receipts",
        type_="check",
    )
    op.drop_constraint(
        "ck_receipts_tax_amount_nonnegative",
        "receipts",
        type_="check",
    )
    op.create_check_constraint(
        "ck_receipts_total_not_less_than_net",
        "receipts",
        "total_amount >= net_amount",
    )
    op.drop_index(op.f("ix_receipts_created_at"), table_name="receipts")
    op.drop_column("receipts", "created_at")
    op.drop_column("receipts", "tax_amount")
    op.drop_column("receipts", "tax_rate")
    op.alter_column(
        "receipts",
        "total_amount",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )
    op.alter_column(
        "receipts",
        "net_amount",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )
    op.drop_constraint(
        "receipts_user_id_fkey",
        "receipts",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "receipts_user_id_fkey",
        "receipts",
        "users",
        ["user_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    op.alter_column(
        "products",
        "price",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )

    op.add_column(
        "users",
        sa.Column(
            "name",
            sa.String(length=255),
            server_default="Legacy user",
            nullable=False,
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "password_hash",
            sa.String(length=255),
            server_default="unavailable",
            nullable=False,
        ),
    )
    op.drop_index(op.f("ix_users_clerk_user_id"), table_name="users")
    op.drop_column("users", "created_at")
    op.drop_column("users", "clerk_user_id")
