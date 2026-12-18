"""Tests API health, database readiness, and database failure handling."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from market_atlas.database.dependencies import get_db_session
from market_atlas.main import app

# Test client
# Allows sending simulated HTTP requests directly to API
client = TestClient(app)


# 1. API HEALTH


def test_fastapi_app_health() -> None:
    """Verify that the health endpoint returns HTTP 200 when the API is running."""

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


# 2. DATABASE READINESS


def test_readiness_success(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify that the readiness endpoint returns HTTP 200
    when the database successfully executes a query."""

    session = Mock(spec=Session)  # Test object that matches session interface

    monkeypatch.setitem(  # This says:
        app.dependency_overrides,
        get_db_session,  # When this fires
        lambda: session,  # run this instead
    )

    response = client.get("/ready")

    session.execute.assert_called_once()
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


# 3. DATABASE FAILURE


def test_readiness_database_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that a failed database query returns HTTP 503
    without exposing internal database error details."""

    session = Mock(spec=Session)

    # mock.execute() is basically running the mocked method.
    # mock.execute() usually returns another mock object, you can override this return
    # with a set value, or using side_effect we can set it to perform another action.
    session.execute.side_effect = SQLAlchemyError("Internal database error")
    # This will simulate a failure by raising an exception when executed.

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db_session,
        lambda: session,
    )

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
    session.execute.assert_called_once()
