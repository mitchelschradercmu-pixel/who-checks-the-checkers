"""Recursive secret redaction for structured log payloads."""

SENSITIVE_KEYS = frozenset({"api_key", "password", "authorization", "secret_token"})

def redact_payload(data):
    if isinstance(data, dict):
        return {
            k: ("[REDACTED]" if k.lower() in SENSITIVE_KEYS else redact_payload(v))
            for k, v in data.items()
        }
    if isinstance(data, list):
        return [redact_payload(item) for item in data]
    return data
