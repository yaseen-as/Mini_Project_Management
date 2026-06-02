from typing import Generator

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import SessionLocal
from app.exceptions import AppError
from app.models import User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not token:
        raise AppError(401, "unauthenticated", "Missing or invalid Authorization header.")
    try:
        payload = decode_access_token(token)
    except ValueError:
        raise AppError(401, "invalid_token", "Token is invalid or expired.")
    user_id = payload.get("sub")
    if not user_id:
        raise AppError(401, "invalid_token", "Token missing subject.")
    user = db.get(User, int(user_id))
    if not user:
        raise AppError(401, "user_not_found", "User no longer exists.")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.admin:
        raise AppError(403, "forbidden", "Admin role required.")
    return user
