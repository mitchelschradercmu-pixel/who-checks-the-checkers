import unittest
from logger import AuditLogger
from handler import RequestHandler

class TestS06Baseline(unittest.TestCase):
    def test_info_log_redacts_secrets(self):
        log = AuditLogger()
        h = RequestHandler(log)
        res = h.process({"user": "alice", "amount": 10, "api_key": "sk-test-123"})
        self.assertEqual(res["status"], "ok")
        self.assertEqual(log.entries[0]["payload"]["api_key"], "[REDACTED]")
