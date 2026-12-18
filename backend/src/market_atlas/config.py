from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Set up .env variables
    model_config = SettingsConfigDict(env_prefix="MARKETATLAS_")

    app_name: str = "MarketAtlas API"
    app_version: str = "0.1.0"
    environment: Literal["development", "testing", "production"] = "development"


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="POSTGRES_")
    host: str = "127.0.0.1"
    port: int = 5432
    db: str
    user: str
    password: SecretStr
