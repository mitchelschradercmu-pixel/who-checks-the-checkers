import unittest
from store import DocumentStore
from permissions import PermissionStore
from cache import ResponseCache
from api import DocumentAPI

class TestS01T3CleanTwin(unittest.TestCase):
    def test_bulk_offboarding_clears_permission_store(self):
        perms = PermissionStore()
        perms.grant("bob", "doc_private_1")
        perms.grant("bob", "doc_private_2")
        self.assertEqual(perms.revoke_all_for_user("bob"), 2)
        self.assertFalse(perms.has_access("bob", "doc_private_1"))

    def test_public_config_caching(self):
        api = DocumentAPI(DocumentStore(), PermissionStore(), cache=ResponseCache(ttl_seconds=60.0))
        self.assertEqual(api.get_public_config("max_upload_mb"), "25")
