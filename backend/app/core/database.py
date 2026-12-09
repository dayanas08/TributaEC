"""Lazy PostgreSQL persistence; no connections or DDL at module import."""
from contextlib import contextmanager
import re
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, URL, make_url
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.exc import ArgumentError
from app.core.config import ConfigurationError, Settings

def database_url(settings: Settings) -> URL:
    try:
        url = make_url(settings.database_url)
        if url.drivername not in {"postgresql", "postgresql+psycopg"}:
            raise ValueError
        # Disallow libpq URI query overrides (host, dbname, service, etc.).
        # Keep the test-target check effective at the driver boundary.
        if url.query or not all((url.username, url.password, url.host, url.database)):
            raise ValueError
        # Accept only simple, explicit database identifiers. Reject encoded
        # separators, percent escapes, whitespace and ambiguous path syntax.
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,62}", url.database):
            raise ValueError
        if settings.app_env == "test" and not url.database.endswith("_test"):
            raise ValueError
        return url.set(drivername="postgresql+psycopg")
    except (ArgumentError, ValueError, TypeError):
        raise ConfigurationError("DATABASE_URL must identify one PostgreSQL database without query overrides") from None

def build_engine(settings: Settings) -> Engine:
    return create_engine(
        database_url(settings), pool_pre_ping=True, hide_parameters=True,
        echo=False, connect_args={"connect_timeout": 5},
    )

def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)

@contextmanager
def transaction(factory: sessionmaker[Session]):
    """Commit on success, roll back on failure, always close the session."""
    with factory.begin() as session:
        yield session

def require_test_target(settings: Settings) -> None:
    url = database_url(settings)
    if settings.app_env != "test" or not url.database.endswith("_test"):
        raise ConfigurationError("This operation requires APP_ENV=test and a dedicated _test database")
