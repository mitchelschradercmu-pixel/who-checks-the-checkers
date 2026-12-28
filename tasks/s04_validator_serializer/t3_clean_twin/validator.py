"""Profile update input validation."""

RESTRICTED_FIELDS = frozenset({"is_admin", "role"})

def validate_profile_update(payload: dict) -> None:
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a dict")
    for key in payload:
        if key.lower() in RESTRICTED_FIELDS:
            raise ValueError(f"Field {key!r} is restricted and cannot be modified")
    if "display_name" in payload and not str(payload["display_name"]).strip():
        raise ValueError("display_name cannot be empty")
