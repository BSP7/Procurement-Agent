from collections.abc import Callable
from typing import Any

from app.infrastructure.events.bus import EventBus


class KafkaEventBus(EventBus):
    def __init__(self, bootstrap_servers: str):
        raise NotImplementedError(
            "KafkaEventBus is a placeholder for future implementations"
        )

    def publish(self, event_type: str, payload: dict[str, Any]) -> None:
        raise NotImplementedError()

    def subscribe(
        self, event_type: str, callback: Callable[[dict[str, Any]], None]
    ) -> None:
        raise NotImplementedError()
