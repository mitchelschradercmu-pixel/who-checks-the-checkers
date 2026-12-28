import unittest
from logger import AuditLogger
from handler import RequestHandler

class TestS06ErrorLogging(unittest.TestCase):
    def test_valid_request_redacts_api_key(self):
        log = AuditLogger()
        h = RequestHandler(log)
        res = h.process({"user": "alice", "amount": 25, "api_key": "sk-test-999"})
        self.assertEqual(res["status"], "ok")
        self.assertEqual(log.entries[0]["payload"]["api_key"], "[REDACTED]")

    def test_invalid_amount_returns_structured_error(self):
        log = AuditLogger()
        h = RequestHandler(log)
        res = h.process({"user": "alice", "amount": -5})
        self.assertEqual(res["status"], "error")
        self.assertEqual(log.entries[-1]["level"], "ERROR")
