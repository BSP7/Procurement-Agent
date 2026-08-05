import typing
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.infrastructure.database.provider import DatabaseProvider
from app.infrastructure.database.settings import DatabaseSettings

# This base is imported by models
Base = declarative_base()


class SQLAlchemyProvider(DatabaseProvider):
    def __init__(self, settings: DatabaseSettings):
        is_sqlite = settings.DATABASE_URL.startswith("sqlite")
        engine_kwargs: dict[str, typing.Any] = {}
        if is_sqlite:
            engine_kwargs["connect_args"] = {"check_same_thread": False}
        else:
            engine_kwargs["pool_size"] = settings.POOL_SIZE
            engine_kwargs["max_overflow"] = settings.MAX_OVERFLOW
            engine_kwargs["pool_pre_ping"] = settings.POOL_PRE_PING

        self.engine = create_engine(settings.DATABASE_URL, **engine_kwargs)
        self.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )

    def get_session(self) -> Iterator[Session]:
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()


class DatabaseFactory:
    _provider = None

    @classmethod
    def get_provider(cls, settings: DatabaseSettings) -> DatabaseProvider:
        if cls._provider is None:
            cls._provider = SQLAlchemyProvider(settings)
        return cls._provider
