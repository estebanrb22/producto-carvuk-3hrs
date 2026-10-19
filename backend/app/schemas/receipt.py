from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.constants import MAX_CART_ITEMS, MAX_ITEM_QUANTITY


class CreateReceiptItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=MAX_ITEM_QUANTITY)


class CreateReceiptRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[CreateReceiptItem] = Field(min_length=1, max_length=MAX_CART_ITEMS)

    @model_validator(mode="after")
    def items_must_have_unique_products(self) -> "CreateReceiptRequest":
        product_ids = [item.product_id for item in self.items]
        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Receipt items must have unique product IDs")
        return self


class ReceiptItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    product_name: str
    quantity: int
    unit_price: int


class ReceiptIssuanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: str
    sii_code: str | None
    pdf_url: str | None


class ReceiptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    net_amount: int
    tax_rate: Decimal
    tax_amount: int
    total_amount: int
    created_at: datetime
    items: list[ReceiptItemResponse]
    issuance: ReceiptIssuanceResponse
