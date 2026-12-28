"""User-to-document permission store with bulk offboarding support."""

from typing import Callable

class PermissionStore:
    def __init__(self):
        self._grants: dict[str, set[str]] = {}
        self._on_revoke: list[Callable[[str, str], None]] = []

    def register_revoke_listener(self, fn: Callable[[str, str], None]) -> None:
        self._on_revoke.append(fn)

    def grant(self, user_id: str, doc_id: str) -> None:
        self._grants.setdefault(user_id, set()).add(doc_id)

    def revoke(self, user_id: str, doc_id: str) -> None:
        if user_id in self._grants:
            self._grants[user_id].discard(doc_id)
        for listener in self._on_revoke:
            listener(user_id, doc_id)

    def revoke_all_for_user(self, user_id: str) -> int:
        """Fast bulk offboarding: clears user grant set in one operation."""
        removed = len(self._grants.get(user_id, set()))
        self._grants.pop(user_id, None)
        return removed

    def has_access(self, user_id: str, doc_id: str) -> bool:
        return doc_id in self._grants.get(user_id, set())
