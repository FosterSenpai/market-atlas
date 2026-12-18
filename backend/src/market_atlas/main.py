"""Inits the FastAPI app and registers app endpoints."""

from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from market_atlas.config import Settings
from market_atlas.database.dependencies import SessionDep
from market_atlas.lifespan import lifespan

settings = Settings()
app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)


# Endpoint to check status
@app.get("/health")
def health() -> dict[str, str]:
    """Checks if the API is running."""
    return {"status": "healthy"}


@app.get("/ready")
def readiness(session: SessionDep) -> dict[str, str]:
    """Checks if the API can communicate with the database.

    Args:
        session: The database session supplied by FastAPI.

    Returns:
        A dictionary containing the readiness status.

    Raises:
        HTTPException: If the database is unavailable.
    """

    try:
        session.execute(text("SELECT 1"))
        return {"status": "ready"}  # Fires if above query worked
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc
