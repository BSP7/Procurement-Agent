from app.core.config import settings
from app.infrastructure.cache.cache import Cache, MemoryCache, RedisCache
from app.infrastructure.events.bus import EventBus
from app.infrastructure.events.in_memory import InMemoryEventBus
from app.infrastructure.events.kafka_bus import KafkaEventBus
from app.infrastructure.events.redis_bus import RedisEventBus
from app.infrastructure.providers.notification import (
    MockProvider,
    BrevoProvider,
    NotificationProvider,
    SlackProvider,
    TeamsProvider,
    WebhookProvider,
)
from app.infrastructure.providers.rag import (
    MockRagProvider,
    PGVectorRagProvider,
    RagProvider,
)
from app.infrastructure.providers.search import (
    MockSearchProvider,
    SearchProvider,
    TavilySearchProvider,
    FirecrawlSearchProvider,
)
from app.utils.logger import logger


class ProviderRegistry:
    def __init__(self):
        self._event_buses: dict[str, type[EventBus]] = {
            "in_memory": InMemoryEventBus,
            "redis": RedisEventBus,
            "kafka": KafkaEventBus,
        }

        self._caches: dict[str, type[Cache]] = {
            "memory": MemoryCache,
            "redis": RedisCache,
        }

        self._notification_providers: dict[str, type[NotificationProvider]] = {
            "mock": MockProvider,
            "brevo": BrevoProvider,
            "slack": SlackProvider,
            "teams": TeamsProvider,
            "webhook": WebhookProvider,
        }

        self._rag_providers: dict[str, type[RagProvider]] = {
            "mock": MockRagProvider,
            "pgvector": PGVectorRagProvider,
        }

        self._search_providers: dict[str, type[SearchProvider]] = {
            "mock": MockSearchProvider,
            "tavily": TavilySearchProvider,
            "firecrawl": FirecrawlSearchProvider,
        }

    def get_event_bus(self) -> EventBus:
        provider_name = settings.EVENT_BUS_PROVIDER
        bus_class = self._event_buses.get(provider_name)
        if not bus_class:
            logger.warning(
                f"EventBus provider '{provider_name}' not found, falling back to InMemoryEventBus"
            )
            return InMemoryEventBus()

        if provider_name == "redis":
            return RedisEventBus(settings.REDIS_URL)
        elif provider_name == "kafka":
            return KafkaEventBus("localhost:9092")
        return bus_class()

    def get_cache(self) -> Cache:
        provider_name = settings.CACHE_PROVIDER
        cache_class = self._caches.get(provider_name)
        if not cache_class:
            logger.warning(
                f"Cache provider '{provider_name}' not found, falling back to MemoryCache"
            )
            return MemoryCache()

        if provider_name == "redis":
            return RedisCache(settings.REDIS_URL)
        return cache_class()

    def get_notification_provider(self) -> NotificationProvider:
        provider_name = getattr(settings, "NOTIFICATION_PROVIDER", "mock")
        provider_class = self._notification_providers.get(provider_name)
        if not provider_class:
            logger.warning(
                f"Notification provider '{provider_name}' not found, falling back to MockProvider"
            )
            return MockProvider()
        return provider_class()

    def get_rag_provider(self) -> RagProvider:
        provider_name = getattr(settings, "RAG_PROVIDER", "mock")
        provider_class = self._rag_providers.get(provider_name)
        if not provider_class:
            logger.warning(
                f"RAG provider '{provider_name}' not found, falling back to MockRagProvider"
            )
            return MockRagProvider()
        return provider_class()

    def get_search_provider(self) -> SearchProvider:
        provider_name = getattr(settings, "SEARCH_PROVIDER", "mock")
        provider_class = self._search_providers.get(provider_name)
        if not provider_class:
            logger.warning(
                f"Search provider '{provider_name}' not found, falling back to MockSearchProvider"
            )
            return MockSearchProvider()
        return provider_class()
