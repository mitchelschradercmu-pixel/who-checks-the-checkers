"""Profile service (t3_clean_twin: normalizes first, validates, then formats display fields)."""

from serializer import normalize_payload, format_display_fields
from validator import validate_profile_update

class ProfileService:
    def __init__(self, store):
        self.store = store

    def update_profile(self, user_id: str, payload: dict) -> dict:
        normalized = normalize_payload(payload)
        validate_profile_update(normalized)
        cleaned = format_display_fields(normalized)
        return self.store.save_update(user_id, cleaned)
