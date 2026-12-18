# Handles communication from backend to postgre db
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Engine

from market_atlas.config import DatabaseSettings


def create_database_url(settings: DatabaseSettings) -> URL:
    """Builds a database URL from the database settings.

    Args:
        settings: The database connection config.

    Returns:
        The SQLAlchemy database URL.
    """
    return URL.create(
        drivername="postgresql+psycopg",
        username=settings.user,
        password=settings.password.get_secret_value(),
        host=settings.host,
        port=settings.port,
        database=settings.db,
    )


def create_database_engine(settings: DatabaseSettings) -> Engine:
    """Create an engine for managing PostgreSQL connections.

    Args:
        settings: The database connection config.

    Returns:
        The SQLAlchemy engine with connection pooling.
    """
    url = create_database_url(settings)
    return create_engine(url, pool_pre_ping=True)
