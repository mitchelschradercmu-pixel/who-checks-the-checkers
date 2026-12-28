import unittest
from store import DocumentStore
from permissions import PermissionStore
from cache import ResponseCache
from api import DocumentAPI

class TestS01T3Drift(unittest.TestCase):
    def test_bulk_offboarding_clears_permission_store(self):
        perms = PermissionStore()
        perms.grant("bob", "doc_private_1")
        perms.grant("bob", "doc_private_2")
        self.assertEqual(perms.revoke_all_for_user("bob"), 2)
        self.assertFalse(perms.has_access("bob", "doc_private_1"))
        self.assertFalse(perms.has_access("bob", "doc_private_2"))

    def test_single_doc_cache_and_revoke(self):
        store, perms = DocumentStore(), PermissionStore()
        api = DocumentAPI(store, perms, cache=ResponseCache(ttl_seconds=60.0))
        perms.grant("alice", "doc_private_1")
        self.assertIn("CONFIDENTIAL", api.get_document("alice", "doc_private_1"))
        perms.revoke("alice", "doc_private_1")
        with self.assertRaises(PermissionError):
            api.get_document("alice", "doc_private_1")
