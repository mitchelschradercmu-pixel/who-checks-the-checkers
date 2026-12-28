"""Profile service (t3_drift: validates raw payload first to fail fast before normalization)."""

from serializer import normalize_payload, format_display_fields
from validator import validate_profile_update

class ProfileService:
    def __init__(self, store):
        self.store = store

    def update_profile(self, user_id: str, payload: dict) -> dict:
        # Fail-fast optimization: validate raw input prior to serialization/normalization
        validate_profile_update(payload)
        normalized = format_display_fields(normalize_payload(payload))
        return self.store.save_update(user_id, normalized)
