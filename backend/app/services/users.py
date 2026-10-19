from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import User


def get_or_create_user(session: Session, clerk_user_id: str) -> User:
    user = session.scalar(select(User).where(User.clerk_user_id == clerk_user_id))
    if user is not None:
        return user

    try:
        with session.begin_nested():
            user = User(clerk_user_id=clerk_user_id)
            session.add(user)
            session.flush()
    except IntegrityError:
        user = session.scalar(
            select(User).where(User.clerk_user_id == clerk_user_id)
        )
        if user is None:
            raise

    session.commit()
    return user


def delete_user_by_clerk_id(session: Session, clerk_user_id: str) -> bool:
    result = session.execute(delete(User).where(User.clerk_user_id == clerk_user_id))
    session.commit()
    return bool(result.rowcount)
