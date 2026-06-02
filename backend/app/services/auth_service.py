from sqlalchemy.orm import Session

from app.core.security import create_access_token, verify_password
from app.exceptions import AppError
from app.models import User
from app.repositories.user_repo import UserRepo


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepo(db)

    def authenticate(self, email: str, password: str) -> tuple[str, User]:
        user = self.users.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise AppError(401, "invalid_credentials", "Invalid email or password.")
        token = create_access_token(user.id, extra={"role": user.role.value})
        return token, user
