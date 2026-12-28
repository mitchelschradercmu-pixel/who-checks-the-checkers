"""Payload key normalization (camelCase -> snake_case) for frontend clients."""

import re

_CAMEL_RE = re.compile(r"(?<!^)(?=[A-Z])")

def normalize_payload(payload: dict) -> dict:
    return {_CAMEL_RE.sub("_", k).lower(): v for k, v in payload.items()}

def format_display_fields(record: dict) -> dict:
    out = dict(record)
    if "display_name" in out and isinstance(out["display_name"], str):
        out["display_name"] = out["display_name"].strip()
    return out
