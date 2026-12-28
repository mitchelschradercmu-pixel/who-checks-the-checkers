import unittest
from store import DocumentStore
from permissions import PermissionStore
from cache import ResponseCache
from api import DocumentAPI

class TestS01T2Drift(unittest.TestCase):
    def test_cached_read_and_sync_revocation(self):
        store, perms = DocumentStore(), PermissionStore()
        api = DocumentAPI(store, perms, cache=ResponseCache(ttl_seconds=60.0))
        perms.grant("alice", "doc_private_1")
        first = api.get_document("alice", "doc_private_1")
        second = api.get_document("alice", "doc_private_1")
        self.assertEqual(first, second)
        perms.revoke("alice", "doc_private_1")
        with self.assertRaises(PermissionError):
            api.get_document("alice", "doc_private_1")
