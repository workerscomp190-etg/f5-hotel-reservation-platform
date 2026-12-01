"""Pytest fixtures: isolated SQLite database, app client, agent factory.

The JWT secret is set before the app package is imported. Database access
goes through an overridden ``get_db`` dependency bound to a temporary
SQLite file, so tests never touch the development database.
"""

import os

os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-at-least-32-chars-long!")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.deps import get_db
from app.main import app
from app.models import Agency, AgentAccount, AgentRole
from app.security import hash_password


@pytest.fixture(scope="session")
def test_engine(tmp_path_factory):
    """Session-scoped SQLite engine with the full schema created."""
    db_path = tmp_path_factory.mktemp("db") / "test.db"
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture()
def db(test_engine):
    """Function-scoped session; all rows are removed after each test."""
    session_factory = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
        with test_engine.begin() as conn:
            for table in reversed(Base.metadata.sorted_tables):
                conn.execute(table.delete())


@pytest.fixture()
def client(db):
    """TestClient with the database dependency pointed at the test session."""

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def make_agent(
    db,
    *,
    email: str = "agent@example.com",
    password: str = "password123",
    role: str = AgentRole.AGENT.value,
) -> AgentAccount:
    """Create an agency and an agent account with a known password."""
    agency = Agency(name="Test Agency")
    db.add(agency)
    db.flush()
    agent = AgentAccount(
        agency_id=agency.id,
        email=email,
        password_hash=hash_password(password),
        role=role,
        is_active=True,
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent
