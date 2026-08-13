from app.core.config import settings
from app.db.database import get_db
from app.infrastructure.cache.cache import Cache
from app.infrastructure.events.bus import EventBus
from app.infrastructure.providers.registry import ProviderRegistry


class InfrastructureFactory:
    _registry = ProviderRegistry()
    _event_bus_instance = None
    _cache_instance = None
    _rag_provider_instance = None
    _search_provider_instance = None
    _notification_provider_instance = None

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
    def get_search_provider(cls):
        """Returns a singleton instance of the configured search provider."""
        if cls._search_provider_instance is None:
            cls._search_provider_instance = cls._registry.get_search_provider()
        return cls._search_provider_instance

    @classmethod
    def get_notification_provider(cls):
        """Returns a singleton instance of the configured notification provider."""
        if cls._notification_provider_instance is None:
            cls._notification_provider_instance = cls._registry.get_notification_provider()
        return cls._notification_provider_instance

    @classmethod
    def get_settings(cls):
        """Returns application settings."""
        return settings
