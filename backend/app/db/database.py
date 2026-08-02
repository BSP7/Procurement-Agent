from app.infrastructure.database.factory import DatabaseFactory, Base
from app.infrastructure.database.settings import DatabaseSettings

db_settings = DatabaseSettings()
provider = DatabaseFactory.get_provider(db_settings)

# Expose get_db for FastAPI Depends matching existing usage
def get_db():
    yield from provider.get_session()
