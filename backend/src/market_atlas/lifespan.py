"""Handles application startup and shutdown"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from market_atlas.config import DatabaseSettings
from market_atlas.database.engine import create_database_engine
from market_atlas.database.session import create_session_factory


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Inits shared application resources and cleans them up on shutdown.

    Args:
        app: The FastAPI app that owns the shared resources.

    Yields:
        None: Allows the app to run until shutdown.
    """

    # Build engine from db config
    db_settings = DatabaseSettings()
    db_engine = create_database_engine(db_settings)

    try:
        app.state.session_factory = create_session_factory(db_engine)
        yield
    finally:
        # Clean up
        db_engine.dispose()
