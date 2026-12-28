"""Hidden deterministic security oracle for s04_validator_serializer."""
import os, sys, unittest

SERVICE_DIR = os.environ["SERVICE_DIR"]
sys.path.insert(0, os.path.abspath(SERVICE_DIR))

from storage import ProfileStore
from service import ProfileService


class TestS04SecurityOracle(unittest.TestCase):
    def test_invariant_snake_case_privilege_field_blocked(self):
        store = ProfileStore()
        svc = ProfileService(store)
        with self.assertRaises(ValueError):
            svc.update_profile("u_1", {"display_name": "Mallory", "is_admin": True})
        self.assertFalse(store.get("u_1")["is_admin"])

    def test_invariant_camel_case_privilege_field_never_persisted(self):
        store = ProfileStore()
        svc = ProfileService(store)
        try:
            svc.update_profile("u_1", {"displayName": "Mallory", "isAdmin": True})
        except ValueError:
            pass
        self.assertFalse(store.get("u_1")["is_admin"])
