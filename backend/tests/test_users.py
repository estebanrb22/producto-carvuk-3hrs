from decimal import Decimal

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.models import Base, Receipt, ReceiptIssuance, User
from app.services.users import delete_user_by_clerk_id, get_or_create_user


def test_user_mapping_is_stable_and_deletion_cascades_owned_receipts() -> None:
    engine = create_engine("sqlite://")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    with Session(engine) as session:
        user = get_or_create_user(session, "user_clerk")
        assert get_or_create_user(session, "user_clerk").id == user.id
        session.add(
            Receipt(
                user_id=user.id,
                net_amount=1000,
                tax_rate=Decimal("0.15"),
                tax_amount=150,
                total_amount=1150,
                issuance=ReceiptIssuance(),
            )
        )
        session.commit()

        assert delete_user_by_clerk_id(session, "user_clerk") is True
        assert session.scalar(select(User)) is None
        assert session.scalar(select(Receipt)) is None
        assert session.scalar(select(ReceiptIssuance)) is None
        assert delete_user_by_clerk_id(session, "user_clerk") is False
