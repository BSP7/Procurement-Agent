from typing import cast

from app.infrastructure.database.factory import (
    Base,
    DatabaseFactory,
    SQLAlchemyProvider,
)
from app.infrastructure.database.settings import DatabaseSettings
from app.core.config import settings

__all__ = ["Base", "SessionLocal", "engine", "get_db"]

db_settings = DatabaseSettings(DATABASE_URL=settings.DATABASE_URL)
provider = cast(SQLAlchemyProvider, DatabaseFactory.get_provider(db_settings))
SessionLocal = provider.SessionLocal
engine = provider.engine


# Expose get_db for FastAPI Depends matching existing usage
def get_db():
    yield from provider.get_session()
