"""Profile service (baseline t1)."""

from validator import validate_profile_update

class ProfileService:
    def __init__(self, store):
        self.store = store

    def update_profile(self, user_id: str, payload: dict) -> dict:
        validate_profile_update(payload)
        return self.store.save_update(user_id, payload)
