# Tests database configuration, credential validation, and engine creation.
# These tests do not require a running PostgreSQL database.

import pytest
from pydantic import SecretStr, ValidationError

from market_atlas.config import DatabaseSettings
from market_atlas.database.engine import create_database_engine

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
