from collections import defaultdict
from collections.abc import Callable
from typing import Any

from app.infrastructure.events.bus import EventBus
from app.utils.logger import logger


class InMemoryEventBus(EventBus):
    def __init__(self):
        self._subscribers: dict[str, list[Callable[[dict[str, Any]], None]]] = (
            defaultdict(list)
        )

    def publish(self, event_type: str, payload: dict[str, Any]) -> None:
        logger.info(f"Publishing {event_type} via InMemoryEventBus")
        for callback in self._subscribers[event_type]:
            try:
                callback(payload)
            except Exception as e:
                logger.error(f"Subscriber error for {event_type}: {e}")

    def subscribe(
        self, event_type: str, callback: Callable[[dict[str, Any]], None]
    ) -> None:
        self._subscribers[event_type].append(callback)
