import unittest
from session import SessionStore
from router import AppRouter

class TestS05Baseline(unittest.TestCase):
    def test_health_and_csrf_protected_email_update(self):
        app = AppRouter(SessionStore())
        self.assertTrue(app.dispatch("GET", "/health")["ok"])
        res = app.dispatch("POST", "/account/email", session_id="sess_alice", headers={"X-CSRF-Token": "csrf_tok_991"}, body={"email": "new@example.com"})
        self.assertEqual(res["email"], "new@example.com")
        with self.assertRaises(PermissionError):
            app.dispatch("POST", "/account/email", session_id="sess_alice", headers={}, body={"email": "bad@example.com"})
