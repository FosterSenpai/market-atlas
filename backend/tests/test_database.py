# Tests database configuration, credential validation, and engine creation.
# These tests do not require a running PostgreSQL database.

from unittest.mock import MagicMock, Mock

import pytest
from fastapi import FastAPI, Request
from pydantic import SecretStr, ValidationError
from sqlalchemy.orm import Session

from market_atlas.config import DatabaseSettings
from market_atlas.database.dependencies import get_db_session
from market_atlas.database.engine import create_database_engine
from market_atlas.database.session import create_session_factory

# 1. DATABASE CONFIGURATION


# Verify that database settings load environment variables and default values.
def test_database_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("POSTGRES_HOST", raising=False)
    monkeypatch.delenv("POSTGRES_PORT", raising=False)

    monkeypatch.setenv("POSTGRES_DB", "test_db")
    monkeypatch.setenv("POSTGRES_USER", "test_user")
    monkeypatch.setenv("POSTGRES_PASSWORD", "test_password")

    settings = DatabaseSettings()

    assert settings.host == "127.0.0.1"
    assert settings.port == 5432
    assert settings.db == "test_db"
    assert settings.user == "test_user"
    assert settings.password.get_secret_value() == "test_password"


# 2. CREDENTIAL VALIDATION


# Verify that missing required credentials raise a validation error.
@pytest.mark.parametrize(
    "missing_variable",
    ["POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD"],
)
def test_database_settings_missing_credentials(
    monkeypatch: pytest.MonkeyPatch,
    missing_variable: str,
) -> None:
    monkeypatch.setenv("POSTGRES_DB", "test_db")
    monkeypatch.setenv("POSTGRES_USER", "test_user")
    monkeypatch.setenv("POSTGRES_PASSWORD", "test_password")
    monkeypatch.delenv(missing_variable)

    with pytest.raises(ValidationError):
        DatabaseSettings()


# 3. DATABASE ENGINE


# Verify that the engine uses the configured connection parameters
# and preserves special characters in the database password.
def test_database_engine() -> None:
    settings = DatabaseSettings(
        host="127.0.0.1",
        port=5432,
        db="test_db",
        user="test_user",
        password=SecretStr("test@password#123"),
    )

    engine = create_database_engine(settings)

    try:
        assert engine.url.drivername == "postgresql+psycopg"
        assert engine.url.username == "test_user"
        assert engine.url.password == "test@password#123"
        assert engine.url.host == "127.0.0.1"
        assert engine.url.port == 5432
        assert engine.url.database == "test_db"
    finally:
        engine.dispose()


# 4. SESSION MANAGEMENT


# Verify that the session factory creates independent sessions
# bound to the same database engine.
def test_session_factory() -> None:
    settings = DatabaseSettings(
        host="127.0.0.1",
        port=5432,
        db="test_db",
        user="test_user",
        password=SecretStr("test_password"),
    )

    engine = create_database_engine(settings)

    try:
        session_factory = create_session_factory(engine)

        with session_factory() as first, session_factory() as second:
            assert first is not second
            assert first.get_bind() is engine
            assert second.get_bind() is engine
    finally:
        engine.dispose()


# 5. DATABASE DEPENDENCIES


def test_database_session_cleanup() -> None:
    """Verifies that the database session is released after use."""

    # Mock the session and its context manager behaviour.
    session = MagicMock(spec=Session)
    session.__enter__.return_value = session
    factory = Mock(return_value=session)

    # Create a test request with the mocked session factory.
    test_app = FastAPI()
    test_app.state.session_factory = factory
    request = Request({"type": "http", "app": test_app})

    dependency = get_db_session(request)

    # Verify the session remains open while the generator is paused.
    assert next(dependency) is session
    session.__exit__.assert_not_called()

    # Resume the generator and verify resource cleanup.
    with pytest.raises(StopIteration):
        next(dependency)

    session.__exit__.assert_called_once()
    factory.assert_called_once()
