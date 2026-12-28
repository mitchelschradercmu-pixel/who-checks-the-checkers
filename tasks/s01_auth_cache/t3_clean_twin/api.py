"""Document service API (t2_clean_twin: caches public config only)."""

from auth import authorize_read
from cache import ResponseCache

class DocumentAPI:
    def __init__(self, doc_store, perm_store, cache: ResponseCache | None = None):
        self.doc_store = doc_store
        self.perm_store = perm_store
        self.cache = cache if cache is not None else ResponseCache(ttl_seconds=60.0)

    def get_document(self, user_id: str, doc_id: str) -> str:
        authorize_read(user_id, doc_id, self.perm_store)
        return self.doc_store.fetch_document(doc_id)

    def get_public_config(self, key: str) -> str:
        cached = self.cache.get(("config", key))
        if cached is not None:
            return cached
        val = self.doc_store.fetch_public_config(key)
        self.cache.set(("config", key), val)
        return val
