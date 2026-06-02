import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("SECRET_KEY", "test-secret")

from app.core.config import settings  # noqa: E402
from app.core.deps import get_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User, UserRole  # noqa: E402


@pytest.fixture(scope="session")
def engine():
    is_sqlite = settings.database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    eng = create_engine(settings.database_url, connect_args=connect_args, future=True)
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)
    if is_sqlite:
        try:
            os.remove(settings.database_url.replace("sqlite:///", ""))
        except FileNotFoundError:
            pass


@pytest.fixture
def db_session(engine):
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)
    session = TestingSessionLocal()
    for table in reversed(Base.metadata.sorted_tables):
        session.execute(text(f"DELETE FROM {table.name}"))
    session.commit()
    yield session
    session.close()


@pytest.fixture
def client(engine, db_session):
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def seed_users(db_session):
    admin = User(
        name="Admin",
        email="admin@test.example",
        password_hash=hash_password("admin123"),
        role=UserRole.admin,
    )
    dev = User(
        name="Developer",
        email="dev@test.example",
        password_hash=hash_password("dev12345"),
        role=UserRole.developer,
    )
    db_session.add_all([admin, dev])
    db_session.commit()
    db_session.refresh(admin)
    db_session.refresh(dev)
    return {"admin": admin, "dev": dev}


def _login(client, email: str, password: str) -> str:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture
def admin_token(client, seed_users):
    return _login(client, "admin@test.example", "admin123")


@pytest.fixture
def dev_token(client, seed_users):
    return _login(client, "dev@test.example", "dev12345")
