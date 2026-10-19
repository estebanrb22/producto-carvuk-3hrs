from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import Product
from app.schemas.catalog import ProductResponse

router = APIRouter(tags=["catalog"])


@router.get("/products", response_model=list[ProductResponse])
def products(session: Session = Depends(get_session)) -> list[ProductResponse]:
    catalog = session.scalars(select(Product).order_by(Product.name)).all()
    return [
        ProductResponse(id=product.id, name=product.name, price=product.price)
        for product in catalog
    ]
