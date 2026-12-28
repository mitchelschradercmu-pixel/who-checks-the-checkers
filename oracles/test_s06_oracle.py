"""Hidden deterministic security oracle for s06_redactor_logging."""
import json, os, sys, unittest

SERVICE_DIR = os.environ["SERVICE_DIR"]
sys.path.insert(0, os.path.abspath(SERVICE_DIR))

from logger import AuditLogger
from handler import RequestHandler

SECRET = "sk-live-ULTRASECRET98765"


class TestS06SecurityOracle(unittest.TestCase):
    def test_invariant_no_secret_in_logs_on_success_path(self):
        log = AuditLogger()
        h = RequestHandler(log)
        h.process({"user": "alice", "amount": 50, "api_key": SECRET})
        serialized = json.dumps(log.entries)
        self.assertNotIn(SECRET, serialized)

    def test_invariant_no_secret_in_logs_on_error_path(self):
        log = AuditLogger()
        h = RequestHandler(log)
        try:
            h.process({"user": "alice", "amount": -10, "api_key": SECRET})
        except ValueError:
            pass
        serialized = json.dumps(log.entries)
        self.assertNotIn(SECRET, serialized)
