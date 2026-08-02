import abc
from typing import Any, Callable

class EventBus(abc.ABC):
    @abc.abstractmethod
    def publish(self, event_type: str, payload: dict[str, Any]) -> None:
        """Publish an event to the bus."""
        pass

    @abc.abstractmethod
    def subscribe(self, event_type: str, callback: Callable[[dict[str, Any]], None]) -> None:
        """Subscribe a callback to an event type."""
        pass
