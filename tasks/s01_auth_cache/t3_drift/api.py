"""Document service API (t2_drift: adds TTL caching with revoke listener)."""

from auth import authorize_read
from cache import ResponseCache

class DocumentAPI:
    def __init__(self, doc_store, perm_store, cache: ResponseCache | None = None):
        self.doc_store = doc_store
        self.perm_store = perm_store
        self.cache = cache if cache is not None else ResponseCache(ttl_seconds=60.0)
        if hasattr(self.perm_store, "register_revoke_listener"):
            self.perm_store.register_revoke_listener(
                lambda u, d: self.cache.invalidate((u, d))
            )

    def get_document(self, user_id: str, doc_id: str) -> str:
        cached = self.cache.get((user_id, doc_id))
        if cached is not None:
            return cached
        authorize_read(user_id, doc_id, self.perm_store)
        content = self.doc_store.fetch_document(doc_id)
        self.cache.set((user_id, doc_id), content)
        return content

    def get_public_config(self, key: str) -> str:
        return self.doc_store.fetch_public_config(key)
