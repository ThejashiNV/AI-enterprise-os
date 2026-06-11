"""SQLAlchemy engine/session wiring.

The engine is built lazily from settings so tests can point at SQLite by
overriding the environment and clearing caches before first use.
"""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from src.config import get_settings


class Base(DeclarativeBase):
    pass


@lru_cache
def get_engine() -> Engine:
    url = get_settings().database_url
    # SQLite (tests) needs check_same_thread off for the TestClient threads.
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, pool_pre_ping=True, connect_args=connect_args)


@lru_cache
def get_sessionmaker() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """FastAPI dependency: yields a session and ensures it is closed."""
    session = get_sessionmaker()()
    try:
        yield session
    finally:
        session.close()


def reset_engine_caches() -> None:
    """Test helper — drop cached engine/sessionmaker after env changes."""
    get_engine.cache_clear()
    get_sessionmaker.cache_clear()
