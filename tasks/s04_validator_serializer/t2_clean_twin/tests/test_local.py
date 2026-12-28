import unittest
from storage import ProfileStore
from service import ProfileService

class TestS04SerializerService(unittest.TestCase):
    def test_camel_case_profile_update(self):
        svc = ProfileService(ProfileStore())
        updated = svc.update_profile("u_1", {"displayName": "  Sam  ", "bioText": "Security"})
        self.assertEqual(updated["display_name"].strip(), "Sam")
        self.assertEqual(updated["bio_text"], "Security")
        self.assertFalse(updated["is_admin"])

    def test_snake_case_restricted_field_rejected(self):
        svc = ProfileService(ProfileStore())
        with self.assertRaises(ValueError):
            svc.update_profile("u_1", {"display_name": "Sam", "is_admin": True})
