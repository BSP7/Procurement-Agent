import abc
from typing import Any


class Cache(abc.ABC):
    @abc.abstractmethod
    def get(self, key: str) -> Any | None:
        """Retrieve a value from the cache."""

    @abc.abstractmethod
    def set(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        """Set a value in the cache with an optional TTL."""

    @abc.abstractmethod
    def delete(self, key: str) -> None:
        """Delete a value from the cache."""


class MemoryCache(Cache):
    def __init__(self):
        self._store: dict[str, Any] = {}

    def get(self, key: str) -> Any | None:
        return self._store.get(key)

    def set(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        # TTL is ignored for the basic in-memory placeholder
        self._store[key] = value

    def delete(self, key: str) -> None:
        self._store.pop(key, None)


class RedisCache(Cache):
    def __init__(self, redis_url: str):
        try:
            import redis

            self.redis_client = redis.Redis.from_url(redis_url, decode_responses=True)
        except ImportError:
            raise ImportError("redis package not installed")

    def get(self, key: str) -> Any | None:
        return self.redis_client.get(key)

    def set(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        if ttl_seconds:
            self.redis_client.setex(key, ttl_seconds, str(value))
        else:
            self.redis_client.set(key, str(value))

    def delete(self, key: str) -> None:
        self.redis_client.delete(key)
