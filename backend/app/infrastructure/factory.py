from sqlalchemy.orm import Session
from app.db.database import get_db
from app.infrastructure.providers.registry import ProviderRegistry
from app.infrastructure.events.bus import EventBus
from app.infrastructure.cache.cache import Cache
from app.core.config import settings

class InfrastructureFactory:
    _registry = ProviderRegistry()
    _event_bus_instance = None
    _cache_instance = None
    _rag_provider_instance = None

    @classmethod
    def get_database(cls):
        """Returns the database session generator."""
        return get_db

    @classmethod
    def get_event_bus(cls) -> EventBus:
        """Returns a singleton instance of the configured EventBus."""
        if cls._event_bus_instance is None:
            cls._event_bus_instance = cls._registry.get_event_bus()
        return cls._event_bus_instance

    @classmethod
    def get_cache(cls) -> Cache:
        """Returns a singleton instance of the configured Cache."""
        if cls._cache_instance is None:
            cls._cache_instance = cls._registry.get_cache()
        return cls._cache_instance

    @classmethod
    def get_rag_provider(cls):
        """Returns a singleton instance of the configured RAG provider."""
        if cls._rag_provider_instance is None:
            cls._rag_provider_instance = cls._registry.get_rag_provider()
        return cls._rag_provider_instance

    @classmethod
    def get_settings(cls):
        """Returns application settings."""
        return settings
