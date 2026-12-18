"""Tests database resource management during app startup and shutdown."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from market_atlas.main import app


def test_database_lifespan(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verifies that the engine and session factory are managed
    during application startup and shutdown"""

    # Setting test .env variables
    monkeypatch.setenv("POSTGRES_DB", "test_db")
    monkeypatch.setenv("POSTGRES_USER", "test_user")
    monkeypatch.setenv("POSTGRES_PASSWORD", "test_password")

    engine = Mock(spec=Engine)
    factory = Mock(spec=sessionmaker)

    # setitem() modifies dict entries, setattr() replaces an
    # attribute or object at a specific location.
    # We are replacing the function calls in lifespan.py with the mock ones above
    monkeypatch.setattr(
        "market_atlas.lifespan.create_database_engine",  # replace this
        lambda settings: engine,  # with this
    )
    monkeypatch.setattr(
        "market_atlas.lifespan.create_session_factory", lambda engine: factory
    )

    with TestClient(app):
        # This with block will trigger the startup process, asserting here

        assert app.state.session_factory is factory
        engine.dispose.assert_not_called()

    engine.dispose.assert_called_once()
