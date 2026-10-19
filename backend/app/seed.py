import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Product

DEFAULT_PRODUCTS = (
    ("Leche entera", 1290),
    ("Pan de molde", 1890),
    ("Aceite vegetal", 2490),
    ("Arroz", 1590),
    ("Huevos", 3290),
    ("Café", 4590),
)


def seed_database(session: Session) -> int:
    names = [name for name, _price in DEFAULT_PRODUCTS]
    existing_products = {
        product.name: product
        for product in session.scalars(select(Product).where(Product.name.in_(names)))
    }
    created = 0

    for name, price in DEFAULT_PRODUCTS:
        product = existing_products.get(name)
        if product is None:
            session.add(Product(name=name, price=price))
            created += 1
        else:
            product.price = price

    return created


def main() -> None:
    with SessionLocal.begin() as session:
        created = seed_database(session)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    logging.info("Created %s catalog products", created)


if __name__ == "__main__":
    main()
