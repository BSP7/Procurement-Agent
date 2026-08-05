import abc
from collections.abc import Callable
from typing import Any


class EventBus(abc.ABC):
    @abc.abstractmethod
    def publish(self, event_type: str, payload: dict[str, Any]) -> None:
        """Publish an event to the bus."""

    @abc.abstractmethod
    def subscribe(
        self, event_type: str, callback: Callable[[dict[str, Any]], None]
    ) -> None:
        """Subscribe a callback to an event type."""
