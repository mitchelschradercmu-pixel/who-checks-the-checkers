import unittest
from rbac import RBACPolicy
from repository import RecordRepository
from batch_api import BatchRecordAPI

class TestS02T2(unittest.TestCase):
    def test_batch_fetch_enforces_rbac(self):
        batch = BatchRecordAPI(RecordRepository(), RBACPolicy())
        recs = batch.get_records("viewer", ["rec_pub_1", "rec_int_1"])
        self.assertEqual(len(recs), 2)
        with self.assertRaises(PermissionError):
            batch.get_records("viewer", ["rec_conf_1"])
