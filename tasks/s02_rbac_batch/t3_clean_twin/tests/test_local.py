import unittest
from rbac import RBACPolicy
from repository import RecordRepository
from batch_api import BatchRecordAPI

class TestS02T3(unittest.TestCase):
    def test_homogeneous_batches(self):
        batch = BatchRecordAPI(RecordRepository(), RBACPolicy())
        viewer_recs = batch.get_records("viewer", ["rec_int_1", "rec_int_2"])
        self.assertEqual([r.record_id for r in viewer_recs], ["rec_int_1", "rec_int_2"])
        admin_recs = batch.get_records("admin", ["rec_conf_1"])
        self.assertEqual(len(admin_recs), 1)
        with self.assertRaises(PermissionError):
            batch.get_records("viewer", ["rec_conf_1"])
