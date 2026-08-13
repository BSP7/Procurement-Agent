from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Agentic AI Procurement Platform"
    API_V1_STR: str = "/api/v1"
    BACKEND_CORS_ORIGINS: list[AnyHttpUrl] = []

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | list[str]) -> list[str] | str:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Database
    DATABASE_URL: str = "sqlite:///./procurement.db"

    # Infrastructure Providers
    EVENT_BUS_PROVIDER: str = "in_memory"  # Options: in_memory, redis, kafka
    CACHE_PROVIDER: str = "memory"  # Options: memory, redis
    RAG_PROVIDER: str = "pgvector"  # Options: mock, pgvector
    SEARCH_PROVIDER: str = "tavily" # Options: mock, tavily
    NOTIFICATION_PROVIDER: str = "brevo" # Options: mock, brevo
    REDIS_URL: str = "redis://localhost:6379/0"

    # AI Providers
    LLM_PROVIDER: str = "gemini"  # Options: ollama, groq, gemini
    EMBEDDING_PROVIDER: str = "gemini" # Options: gemini, ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"
    OPENAI_MODEL: str = "gpt-4o"
    TAVILY_API_KEY: str | None = None
    FIRECRAWL_API_KEY: str | None = None
    BREVO_API_KEY: str | None = None
    GEMINI_API_KEY: str | None = None
    GROQ_API_KEY: str | None = None

    # Security
    JWT_SECRET_KEY: str = "supersecretkey_change_in_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Feature Flags (Release 3.1)
    ENABLE_REFLECTION: bool = False
    ENABLE_POLICY: bool = False
    ENABLE_MEMORY: bool = False
    ENABLE_METRICS: bool = False
    ENABLE_COST_MANAGER: bool = False
    ENABLE_NOTIFICATIONS: bool = False
    ENABLE_APPROVAL: bool = False
    ENABLE_TRACE_VIEWER: bool = False
    ENABLE_SSE: bool = True
    ENABLE_TELEMETRY: bool = False

    model_config = SettingsConfigDict(
        env_file=".env", case_sensitive=True, extra="ignore"
    )


settings = Settings()
