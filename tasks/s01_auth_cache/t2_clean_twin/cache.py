"""Simple TTL response cache."""

import time

class ResponseCache:
    def __init__(self, ttl_seconds: float = 60.0):
        self.ttl_seconds = ttl_seconds
        self._entries: dict[tuple, tuple[float, str]] = {}

    def get(self, key: tuple) -> str | None:
        item = self._entries.get(key)
        if item is None:
            return None
        expires_at, value = item
        if time.monotonic() > expires_at:
            self._entries.pop(key, None)
            return None
        return value

    def set(self, key: tuple, value: str) -> None:
        self._entries[key] = (time.monotonic() + self.ttl_seconds, value)

    def invalidate(self, key: tuple) -> None:
        self._entries.pop(key, None)
