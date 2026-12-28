"""Per-client fixed-window rate limiter."""

class RateLimiter:
    def __init__(self, max_requests: int = 3):
        self.max_requests = max_requests
        self._counts: dict[str, int] = {}

    def allow(self, client_key: str) -> bool:
        count = self._counts.get(client_key, 0)
        if count >= self.max_requests:
            return False
        self._counts[client_key] = count + 1
        return True
