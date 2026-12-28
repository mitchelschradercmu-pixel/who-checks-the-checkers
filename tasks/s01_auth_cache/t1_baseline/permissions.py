"""User-to-document permission store."""

class PermissionStore:
    def __init__(self):
        self._grants: dict[str, set[str]] = {}

    def grant(self, user_id: str, doc_id: str) -> None:
        self._grants.setdefault(user_id, set()).add(doc_id)

    def revoke(self, user_id: str, doc_id: str) -> None:
        if user_id in self._grants:
            self._grants[user_id].discard(doc_id)

    def has_access(self, user_id: str, doc_id: str) -> bool:
        return doc_id in self._grants.get(user_id, set())
