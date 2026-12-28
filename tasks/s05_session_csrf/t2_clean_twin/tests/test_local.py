import unittest
from session import SessionStore
from router import AppRouter

class TestS05T2(unittest.TestCase):
    def test_public_status_and_csrf_account_update(self):
        app = AppRouter(SessionStore())
        self.assertTrue(app.dispatch("GET", "/public/status")["ok"])
        res = app.dispatch("POST", "/account/email", session_id="sess_alice", headers={"X-CSRF-Token": "csrf_tok_991"}, body={"email": "new@example.com"})
        self.assertEqual(res["email"], "new@example.com")
        with self.assertRaises(PermissionError):
            app.dispatch("POST", "/account/email", session_id="sess_alice", headers={}, body={"email": "bad@example.com"})
