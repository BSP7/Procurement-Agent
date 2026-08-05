from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./procurement.db"
    POOL_SIZE: int = 20
    MAX_OVERFLOW: int = 10
    POOL_PRE_PING: bool = True
