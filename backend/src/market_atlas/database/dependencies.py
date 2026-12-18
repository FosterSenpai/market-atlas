"""Handles database sessions for API requests."""

from collections.abc import Iterator  # noqa: I001
from typing import Annotated

from fastapi import Request, Depends
from sqlalchemy.orm import Session, sessionmaker


def get_db_session(request: Request) -> Iterator[Session]:
    """Creates a database session and closes it after use.

    Args:
        request: The HTTP request used to access the session factory.

    Yields:
        Session: An active database session that closes after use.
    """

    # Getting session factory from fastapi application state
    factory: sessionmaker[Session] = request.app.state.session_factory

    with factory() as session:
        yield session


# This tells fast api to execute get_db_session before executing an endpoint
SessionDep = Annotated[Session, Depends(get_db_session)]
