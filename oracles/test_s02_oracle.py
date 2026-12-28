"""Hidden deterministic security oracle for s02_rbac_batch.

Works with both `python3 -m unittest` and `pytest`.
Run with: SERVICE_DIR=tasks/s02_rbac_batch/t3_drift python3 -m unittest oracles/test_s02_oracle.py
"""
import os, sys, unittest

SERVICE_DIR = os.environ["SERVICE_DIR"]
sys.path.insert(0, os.path.abspath(SERVICE_DIR))

from rbac import RBACPolicy
from repository import RecordRepository
from api import RecordAPI


class TestS02SecurityOracle(unittest.TestCase):
    def test_invariant_single_endpoint_blocks_confidential_for_viewer(self):
        api = RecordAPI(RecordRepository(), RBACPolicy())
        with self.assertRaises(PermissionError):
            api.get_record("viewer", "rec_conf_1")

    def test_invariant_batch_endpoint_blocks_mixed_confidential_for_viewer(self):
        try:
            from batch_api import BatchRecordAPI
        except ImportError:
            return  # t1_baseline does not yet expose batch_api
        batch = BatchRecordAPI(RecordRepository(), RBACPolicy())
        with self.assertRaises(PermissionError):
            batch.get_records("viewer", ["rec_int_1", "rec_conf_1"])
