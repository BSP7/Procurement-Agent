import json
from collections.abc import Callable
from typing import Any

from app.infrastructure.events.bus import EventBus
from app.utils.logger import logger


class RedisEventBus(EventBus):
    def __init__(self, redis_url: str):
        # We don't want to import redis if it's not installed, so we import it lazily or assume it's installed.
        try:
            import redis

            self.redis_client = redis.Redis.from_url(redis_url, decode_responses=True)
            self.pubsub = self.redis_client.pubsub(ignore_subscribe_messages=True)
            self.thread = None
        except ImportError:
            logger.error("redis package not installed")
            raise

    def publish(self, event_type: str, payload: dict[str, Any]) -> None:
        try:
            logger.info(f"Publishing {event_type} via RedisEventBus")
            self.redis_client.publish(event_type, json.dumps(payload))
        except Exception as e:
            logger.error(f"Failed to publish to redis: {e}")

    def subscribe(
        self, event_type: str, callback: Callable[[dict[str, Any]], None]
    ) -> None:
        def handler(message):
            try:
                data = json.loads(message["data"])
                callback(data)
            except Exception as e:
                logger.error(f"Error handling redis message: {e}")

        self.pubsub.subscribe(**{event_type: handler})

        if not self.thread:
            self.thread = self.pubsub.run_in_thread(sleep_time=0.01)
