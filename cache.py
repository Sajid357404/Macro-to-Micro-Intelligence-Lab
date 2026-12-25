"""Caching layer using Redis when configured with automatic in-memory TTL fallback."""

import json
import time
from typing import Any, Optional
from threading import Lock

from app.core.config import get_settings


class CacheManager:
    """Thread-safe TTL cache with optional Redis backend."""

    def __init__(self) -> None:
        self._memory: dict[str, tuple[float, str]] = {}
        self._lock = Lock()
        self._redis = None
        self._backend_name = "memory"
        self._init_redis()

    def _init_redis(self) -> None:
        settings = get_settings()
        if not settings.REDIS_URL:
            return
        try:
            import redis  # type: ignore

            client = redis.from_url(settings.REDIS_URL, decode_responses=True)
            client.ping()
            self._redis = client
            self._backend_name = "redis"
        except Exception:
            # Sensible fallback to in-memory cache for local development
            self._redis = None
            self._backend_name = "memory"

    @property
    def backend(self) -> str:
        return self._backend_name

    def get(self, key: str) -> Optional[Any]:
        if self._redis is not None:
            try:
                raw = self._redis.get(key)
                return json.loads(raw) if raw is not None else None
            except Exception:
                pass

        with self._lock:
            entry = self._memory.get(key)
            if not entry:
                return None
            expires_at, raw = entry
            if time.time() > expires_at:
                del self._memory[key]
                return None
            return json.loads(raw)

    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        ttl = ttl_seconds or get_settings().CACHE_DEFAULT_TTL_SECONDS
        serialized = json.dumps(value, default=str)
        if self._redis is not None:
            try:
                self._redis.setex(key, ttl, serialized)
                return
            except Exception:
                pass

        with self._lock:
            self._memory[key] = (time.time() + ttl, serialized)

    def delete(self, key: str) -> None:
        if self._redis is not None:
            try:
                self._redis.delete(key)
            except Exception:
                pass
        with self._lock:
            self._memory.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._memory.clear()


cache_manager = CacheManager()
