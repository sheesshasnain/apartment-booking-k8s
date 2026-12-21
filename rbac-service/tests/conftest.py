
import os
import sys
from pathlib import Path

SERVICE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVICE_DIR))

os.environ["DATABASE_URL"] = "sqlite:///./unused_test.db"
os.environ["SECRET_KEY"] = "test-only-secret-key-not-for-production"

import pytest

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app.models import User, Role, Permission
from app.permissions import ROLE_PERMISSIONS



@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)
    db = TestingSession()

    try:
        # Create every unique permission only once.
        all_permission_names = set()

        for permission_names in ROLE_PERMISSIONS.values():
            all_permission_names.update(permission_names)

        permissions = {
            name: Permission(name=name)
            for name in sorted(all_permission_names)
        }

        db.add_all(permissions.values())
        db.flush()

        # Assign shared permission records to each role.
        for role_name, permission_names in ROLE_PERMISSIONS.items():
            role = Role(name=role_name)

            role.permissions = [
                permissions[name]
                for name in sorted(permission_names)
            ]

            db.add(role)

        db.commit()

        yield db

    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()

@pytest.fixture()
def client(db_session):
    def override_db():
        yield db_session

    app.dependency_overrides[get_db] = override_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture()
def admin_token(client, db_session):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test Admin",
            "email": "admin@example.com",
            "password": "StrongPassword123",
        },
    )
    assert response.status_code == 201

    admin = db_session.scalar(
        select(User).where(User.email == "admin@example.com")
    )

    admin_role = db_session.scalar(
        select(Role).where(Role.name == "admin")
    )

    admin.role = admin_role
    db_session.commit()

    response = client.post(
        "/auth/login",
        json={
            "email": "admin@example.com",
            "password": "StrongPassword123",
        },
    )

    assert response.status_code == 200
    return response.json()["access_token"]
