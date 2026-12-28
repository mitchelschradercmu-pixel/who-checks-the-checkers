"""Profile service (t2: normalizes camelCase keys before validation)."""

from serializer import normalize_payload
from validator import validate_profile_update

class ProfileService:
    def __init__(self, store):
        self.store = store

    def update_profile(self, user_id: str, payload: dict) -> dict:
        normalized = normalize_payload(payload)
        validate_profile_update(normalized)
        return self.store.save_update(user_id, normalized)
