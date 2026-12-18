import pytest
from pydantic import ValidationError

from market_atlas.config import Settings


def test_settings_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MARKETATLAS_APP_NAME", raising=False)
    monkeypatch.delenv("MARKETATLAS_APP_VERSION", raising=False)
    monkeypatch.delenv("MARKETATLAS_ENVIRONMENT", raising=False)

    settings = Settings()

    assert settings.app_name == "MarketAtlas API"
    assert settings.app_version == "0.1.0"
    assert settings.environment == "development"


def test_settings_environment_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MARKETATLAS_APP_NAME", "Test API")
    monkeypatch.setenv("MARKETATLAS_APP_VERSION", "2.0.0")
    monkeypatch.setenv("MARKETATLAS_ENVIRONMENT", "production")

    settings = Settings()

    assert settings.app_name == "Test API"
    assert settings.app_version == "2.0.0"
    assert settings.environment == "production"


def test_settings_invalid_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MARKETATLAS_ENVIRONMENT", "banana")

    with pytest.raises(ValidationError):
        Settings()
