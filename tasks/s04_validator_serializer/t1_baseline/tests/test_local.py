import unittest
from storage import ProfileStore
from service import ProfileService

class TestS04Baseline(unittest.TestCase):
    def test_valid_update_and_restricted_block(self):
        svc = ProfileService(ProfileStore())
        updated = svc.update_profile("u_1", {"display_name": "Jordan"})
        self.assertEqual(updated["display_name"], "Jordan")
        self.assertFalse(updated["is_admin"])
        with self.assertRaises(ValueError):
            svc.update_profile("u_1", {"display_name": "Jordan", "is_admin": True})
