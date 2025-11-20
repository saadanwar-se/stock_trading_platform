import time
from typing import Optional

from django.conf import settings
from django.core.cache import cache

from core.exceptions import RateLimitExceeded


class RateLimiter:
    def __init__(self, window: Optional[int] = None, requests: Optional[int] = None):
        config = settings.RATE_LIMIT_SETTINGS
        self.window = window or config["WINDOW"]
        self.requests = requests or config["REQUESTS"]

    def check(self, key: str) -> None:
        bucket = self._build_bucket(key)
        cache.add(bucket, 0, timeout=self.window)
        current = cache.incr(bucket)
        if current > self.requests:
            raise RateLimitExceeded(
                detail=f"Rate limit exceeded. Allowed {self.requests} requests in {self.window} seconds."
            )

    def _build_bucket(self, key: str) -> str:
        window_label = int(time.time() // self.window)
        return f"rate-limit:{key}:{window_label}"
