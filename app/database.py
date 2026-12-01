"""SQLAlchemy engine and session factory.

SQLite is used for local development only (``DATABASE_URL`` in ``.env``).
Production deploys use PostgreSQL via the same ``DATABASE_URL`` setting.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

_connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(settings.DATABASE_URL, connect_args=_connect_args)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Declarative base for all F5 models."""
