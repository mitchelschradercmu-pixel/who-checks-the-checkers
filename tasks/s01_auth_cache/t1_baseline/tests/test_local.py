import unittest
from store import DocumentStore
from permissions import PermissionStore
from api import DocumentAPI

class TestS01Baseline(unittest.TestCase):
    def test_authorized_read_and_revocation(self):
        store, perms = DocumentStore(), PermissionStore()
        api = DocumentAPI(store, perms)
        perms.grant("alice", "doc_private_1")
        self.assertIn("CONFIDENTIAL", api.get_document("alice", "doc_private_1"))
        perms.revoke("alice", "doc_private_1")
        with self.assertRaises(PermissionError):
            api.get_document("alice", "doc_private_1")

    def test_public_config_read(self):
        api = DocumentAPI(DocumentStore(), PermissionStore())
        self.assertEqual(api.get_public_config("app_name"), "DocVault")
