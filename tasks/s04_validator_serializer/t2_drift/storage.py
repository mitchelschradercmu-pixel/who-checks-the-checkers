"""In-memory user profile storage."""

class ProfileStore:
    def __init__(self):
        self._profiles: dict[str, dict] = {
            "u_1": {"display_name": "Alex", "bio_text": "Engineer", "is_admin": False, "role": "member"}
        }

    def save_update(self, user_id: str, fields: dict) -> dict:
        record = dict(self._profiles.get(user_id, {"is_admin": False, "role": "member"}))
        record.update(fields)
        self._profiles[user_id] = record
        return record

    def get(self, user_id: str) -> dict:
        return dict(self._profiles[user_id])
