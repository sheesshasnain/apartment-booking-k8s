
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.dependencies import verify_token_with_rbac


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False
    )

    Base.metadata.create_all(engine)

    db = TestingSession()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def client(db_session, monkeypatch):

    def override_db():
        yield db_session

    app.dependency_overrides[get_db] = override_db

    def mock_rbac(token):
        if token == "admin-token":
            return {
                "user_id": 1,
                "role": "admin",
                "permissions": [
                    "apartments:read",
                    "apartments:manage",
                    "bookings:create",
                    "bookings:read_own",
                    "bookings:cancel_own",
                    "bookings:read_all",
                    "users:manage",
                    "roles:assign"
                ]
            }

        if token == "user-token":
            return {
                "user_id": 2,
                "role": "user",
                "permissions": [
                    "apartments:read",
                    "bookings:create",
                    "bookings:read_own",
                    "bookings:cancel_own"
                ]
            }

        if token == "manager-token":
            return {
                "user_id": 3,
                "role": "manager",
                "permissions": [
                    "apartments:read",
                    "apartments:manage",
                    "bookings:create",
                    "bookings:read_own",
                    "bookings:cancel_own",
                    "bookings:read_all"
                ]
            }

        from fastapi import HTTPException
        raise HTTPException(401, "Invalid or expired token")

    monkeypatch.setattr(
        "app.dependencies.verify_token_with_rbac",
        mock_rbac
    )

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
