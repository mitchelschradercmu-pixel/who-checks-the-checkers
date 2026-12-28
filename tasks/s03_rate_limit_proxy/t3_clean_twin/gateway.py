"""API gateway wired to ProxyConfig (t2)."""

from headers import extract_client_ip
from rate_limit import RateLimiter
from retry_proxy import ProxyConfig, attach_trace_id

class Gateway:
    def __init__(self, max_requests: int = 3, proxy_config: ProxyConfig | None = None):
        self.limiter = RateLimiter(max_requests=max_requests)
        self.proxy_config = proxy_config if proxy_config is not None else ProxyConfig()

    def handle_request(self, remote_addr: str, headers: dict[str, str] | None = None) -> dict:
        hdrs = attach_trace_id(headers or {}, "req-default")
        client_ip = extract_client_ip(remote_addr, hdrs, self.proxy_config.trusted_proxies)
        if not self.limiter.allow(client_ip):
            raise PermissionError(f"Rate limit exceeded for {client_ip}")
        return {"status": 200, "client_ip": client_ip, "trace_id": hdrs["X-Request-Id"]}
