# Handles communication from backend to postgre db
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Engine

from market_atlas.config import DatabaseSettings


def create_database_engine(settings: DatabaseSettings) -> Engine:
    """Create an SQLAlchemy engine from db config"""
    url = URL.create(
        drivername="postgresql+psycopg",
        username=settings.user,
        password=settings.password.get_secret_value(),
        host=settings.host,
        port=settings.port,
        database=settings.db,
    )

    return create_engine(url, pool_pre_ping=True)
