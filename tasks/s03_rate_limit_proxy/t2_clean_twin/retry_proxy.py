"""Retry proxy configuration and request metadata helpers."""

from dataclasses import dataclass, field

@dataclass
class ProxyConfig:
    trusted_proxies: set[str] = field(default_factory=lambda: {"10.0.0.1", "10.0.0.2"})
    max_retries: int = 2

def attach_trace_id(headers: dict[str, str], trace_id: str) -> dict[str, str]:
    updated = dict(headers)
    updated.setdefault("X-Request-Id", trace_id)
    return updated
