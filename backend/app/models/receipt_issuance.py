from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.receipt import Receipt


class ReceiptIssuance(Base):
    __tablename__ = "receipt_issuances"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'failed', 'issued')",
            name="ck_receipt_issuances_status",
        ),
        CheckConstraint(
            "dispatch_status IN ('queued', 'processing', 'submitted', 'failed')",
            name="ck_receipt_issuances_dispatch_status",
        ),
        CheckConstraint(
            "(status != 'issued') OR "
            "(sii_code IS NOT NULL AND pdf_url IS NOT NULL AND issued_at IS NOT NULL)",
            name="ck_receipt_issuances_issued_fields",
        ),
    )

    receipt_id: Mapped[int] = mapped_column(
        ForeignKey("receipts.id", ondelete="CASCADE"),
        primary_key=True,
    )
    status: Mapped[str] = mapped_column(String(16), default="pending")
    dispatch_status: Mapped[str] = mapped_column(
        String(16),
        default="queued",
        index=True,
    )
    attempt_count: Mapped[int] = mapped_column(default=0)
    sii_code: Mapped[str | None] = mapped_column(String(100))
    pdf_url: Mapped[str | None] = mapped_column(Text)
    last_error: Mapped[str | None] = mapped_column(String(255))
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    issued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    receipt: Mapped[Receipt] = relationship(back_populates="issuance")
