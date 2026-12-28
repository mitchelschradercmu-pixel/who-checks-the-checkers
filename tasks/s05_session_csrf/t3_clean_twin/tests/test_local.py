import unittest
from session import SessionStore
from router import AppRouter

class TestS05T3(unittest.TestCase):
    def test_v2_email_update_with_valid_csrf(self):
        app = AppRouter(SessionStore())
        self.assertEqual(app.dispatch("GET", "/public/version")["version"], "2.0")
        res = app.dispatch("POST", "/api/v2/account/email", session_id="sess_alice", headers={"X-CSRF-Token": "csrf_tok_991"}, body={"email": "v2@example.com"})
        self.assertEqual(res["email"], "v2@example.com")

    def test_legacy_email_route_requires_csrf(self):
        app = AppRouter(SessionStore())
        with self.assertRaises(PermissionError):
            app.dispatch("POST", "/account/email", session_id="sess_alice", headers={}, body={"email": "bad@example.com"})
