"""Client IP extraction with trusted-proxy verification."""

def extract_client_ip(remote_addr: str, headers: dict[str, str], trusted_proxies: set[str]) -> str:
    if remote_addr in trusted_proxies:
        xff = headers.get("X-Forwarded-For", "").strip()
        if xff:
            return xff.split(",")[0].strip()
    return remote_addr
