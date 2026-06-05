from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import User


class UserRepo:
    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_many(self, user_ids: list[int]) -> list[User]:
        if not user_ids:
            return []
        return list(
            self.db.execute(select(User).where(User.id.in_(user_ids))).scalars().all()
        )

    def get_by_email(self, email: str) -> User | None:
        return self.db.execute(select(User).where(User.email == email)).scalar_one_or_none()

    def list(self, offset: int, limit: int) -> tuple[list[User], int]:
        total = self.db.execute(select(func.count(User.id))).scalar_one()
        items = (
            self.db.execute(select(User).order_by(User.id).offset(offset).limit(limit))
            .scalars()
            .all()
        )
        return list(items), total

    def add(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)
        return user
