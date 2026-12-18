"""Defines the shared base for the database models. Used for migrating with alembic"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all Market Atlas database models."""
