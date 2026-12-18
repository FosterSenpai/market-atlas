from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MARKETATLAS_")

    app_name: str = "MarketAtlas API"
    app_version: str = "0.1.0"
    environment: Literal["development", "testing", "production"] = "development"
