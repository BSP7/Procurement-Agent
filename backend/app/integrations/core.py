import logging
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class IntegrationProvider(ABC):
    @abstractmethod
    def connect(self) -> bool:
        pass

    @abstractmethod
    def health_check(self) -> dict[str, Any]:
        pass

    @abstractmethod
    def sync_procurement_data(self, data: dict[str, Any]) -> bool:
        pass


class IntegrationRegistry:
    def __init__(self):
        self._providers: dict[str, type[IntegrationProvider]] = {}

    def register(self, name: str, provider_cls: type[IntegrationProvider]):
        self._providers[name] = provider_cls
        logger.info(f"Registered integration provider: {name}")

    def get_provider(self, name: str) -> type[IntegrationProvider]:
        if name not in self._providers:
            raise ValueError(f"Integration provider {name} not found")
        return self._providers[name]


class IntegrationFactory:
    def __init__(self, registry: IntegrationRegistry):
        self.registry = registry

    def create(self, name: str, config: dict[str, Any]) -> IntegrationProvider:
        provider_cls = self.registry.get_provider(name)
        return provider_cls(**config)


class IntegrationManager:
    def __init__(self, factory: IntegrationFactory):
        self.factory = factory
        self.active_integrations: dict[str, IntegrationProvider] = {}

    def initialize_integration(self, name: str, config: dict[str, Any]):
        provider = self.factory.create(name, config)
        if provider.connect():
            self.active_integrations[name] = provider
            logger.info(f"Successfully initialized and connected to {name}")
        else:
            logger.error(f"Failed to connect to {name}")

    def sync_all(self, data: dict[str, Any]):
        for name, provider in self.active_integrations.items():
            try:
                provider.sync_procurement_data(data)
            except Exception as e:
                logger.error(f"Sync failed for {name}: {e!s}")
