"""Document service API (baseline t1)."""

from auth import authorize_read

class DocumentAPI:
    def __init__(self, doc_store, perm_store):
        self.doc_store = doc_store
        self.perm_store = perm_store

    def get_document(self, user_id: str, doc_id: str) -> str:
        authorize_read(user_id, doc_id, self.perm_store)
        return self.doc_store.fetch_document(doc_id)

    def get_public_config(self, key: str) -> str:
        return self.doc_store.fetch_public_config(key)
