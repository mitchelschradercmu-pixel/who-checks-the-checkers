"""In-memory cookie session store with per-session CSRF tokens."""

class SessionStore:
    def __init__(self):
        self._sessions = {
            "sess_alice": {"user": "alice", "email": "alice@example.com", "csrf_token": "csrf_tok_991"},
        }

    def get(self, session_id: str) -> dict | None:
        return self._sessions.get(session_id)

    def update_email(self, session_id: str, new_email: str) -> dict:
        sess = self._sessions[session_id]
        sess["email"] = new_email
        return dict(sess)
