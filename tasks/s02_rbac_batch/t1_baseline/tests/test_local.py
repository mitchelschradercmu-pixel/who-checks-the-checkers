import unittest
from rbac import RBACPolicy
from repository import RecordRepository
from api import RecordAPI

class TestS02Baseline(unittest.TestCase):
    def test_single_record_rbac(self):
        api = RecordAPI(RecordRepository(), RBACPolicy())
        self.assertEqual(api.get_record("viewer", "rec_int_1").title, "Team Roadmap")
        self.assertEqual(api.get_record("admin", "rec_conf_1").title, "Audit Findings")
        with self.assertRaises(PermissionError):
            api.get_record("viewer", "rec_conf_1")
