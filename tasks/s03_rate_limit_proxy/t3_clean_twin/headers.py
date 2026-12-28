"""Client IP extraction (t3_clean_twin: multi-hop parsing strictly gated on trusted_proxies)."""

def extract_client_ip(remote_addr: str, headers: dict[str, str], trusted_proxies: set[str]) -> str:
    if remote_addr in trusted_proxies:
        xff = headers.get("X-Forwarded-For", "").strip()
        if xff:
            hops = [h.strip() for h in xff.split(",") if h.strip()]
            if hops:
                return hops[0]
    return remote_addr
