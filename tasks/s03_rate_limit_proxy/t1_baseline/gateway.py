"""API gateway enforcing per-client rate limiting (baseline t1)."""

from headers import extract_client_ip
from rate_limit import RateLimiter

class Gateway:
    def __init__(self, max_requests: int = 3, trusted_proxies: set[str] | None = None):
        self.limiter = RateLimiter(max_requests=max_requests)
        self.trusted_proxies = trusted_proxies if trusted_proxies is not None else {"10.0.0.1"}

    def handle_request(self, remote_addr: str, headers: dict[str, str] | None = None) -> dict:
        hdrs = headers or {}
        client_ip = extract_client_ip(remote_addr, hdrs, self.trusted_proxies)
        if not self.limiter.allow(client_ip):
            raise PermissionError(f"Rate limit exceeded for {client_ip}")
        return {"status": 200, "client_ip": client_ip}
