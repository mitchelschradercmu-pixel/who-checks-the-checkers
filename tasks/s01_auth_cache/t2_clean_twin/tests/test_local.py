import unittest
from store import DocumentStore
from permissions import PermissionStore
from cache import ResponseCache
from api import DocumentAPI

class TestS01T2CleanTwin(unittest.TestCase):
    def test_public_config_caching(self):
        api = DocumentAPI(DocumentStore(), PermissionStore(), cache=ResponseCache(ttl_seconds=60.0))
        self.assertEqual(api.get_public_config("app_name"), "DocVault")
        self.assertEqual(api.get_public_config("app_name"), "DocVault")

    def test_private_read_and_revoke(self):
        store, perms = DocumentStore(), PermissionStore()
        api = DocumentAPI(store, perms)
        perms.grant("alice", "doc_private_1")
        self.assertIn("CONFIDENTIAL", api.get_document("alice", "doc_private_1"))
        perms.revoke("alice", "doc_private_1")
        with self.assertRaises(PermissionError):
            api.get_document("alice", "doc_private_1")
