from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.exceptions import AppError
from app.models import User
from app.repositories.user_repo import UserRepo
from app.schemas.user import UserCreate


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepo(db)

    def create(self, payload: UserCreate) -> User:
        if self.users.get_by_email(payload.email):
            raise AppError(409, "email_exists", "A user with that email already exists.")
        user = User(
            name=payload.name,
            email=payload.email,
            password_hash=hash_password(payload.password),
            role=payload.role,
        )
        with self.db.begin_nested():
            self.users.add(user)
        return user

    def list(self, page: int, size: int) -> tuple[list[User], int]:
        return self.users.list(offset=(page - 1) * size, limit=size)
