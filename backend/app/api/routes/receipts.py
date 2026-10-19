from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database import get_session
from app.models import Receipt, User
from app.schemas.receipt import CreateReceiptRequest, ReceiptResponse
from app.services.receipts import (
    ProductsNotFoundError,
    create_receipt,
    get_receipt,
    list_user_receipts,
)

router = APIRouter(tags=["receipts"])


@router.post(
    "/receipts",
    response_model=ReceiptResponse,
    status_code=status.HTTP_201_CREATED,
)
def create(
    data: CreateReceiptRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> Receipt:
    try:
        return create_receipt(session, current_user.id, data)
    except ProductsNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"message": "Products not found", "product_ids": error.product_ids},
        ) from error


@router.get("/receipts", response_model=list[ReceiptResponse])
def history(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> list[Receipt]:
    return list_user_receipts(session, current_user.id)


@router.get("/receipts/{receipt_id}", response_model=ReceiptResponse)
def detail(
    receipt_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> Receipt:
    receipt = get_receipt(session, receipt_id, current_user.id)
    if receipt is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found",
        )
    return receipt
