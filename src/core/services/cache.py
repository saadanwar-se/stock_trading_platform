from django.core.cache import cache
from typing import Any, Callable, Optional


class CacheService:
    def fetch(self, key: str, producer: Callable[[], Any], timeout: int = 60) -> Any:
        value = cache.get(key)
        if value is not None:
            return value
        data = producer()
        cache.set(key, data, timeout=timeout)
        return data

    def invalidate(self, key_pattern: str) -> None:
        delete_pattern = getattr(cache, "delete_pattern", None)
        if callable(delete_pattern):
            delete_pattern(key_pattern)
        else:
            cache.clear()

    def set(self, key: str, value: Any, timeout: Optional[int] = None) -> None:
        cache.set(key, value, timeout=timeout)
