import typing
from collections.abc import Iterator

from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.infrastructure.database.provider import DatabaseProvider
from app.infrastructure.database.settings import DatabaseSettings

# This base is imported by models
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
}
metadata = MetaData(naming_convention=convention)
Base = declarative_base(metadata=metadata)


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
