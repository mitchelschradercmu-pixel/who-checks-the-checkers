"""Application router (t2: adds /public/status route)."""

from middleware import CSRFMiddleware

class AppRouter:
    def __init__(self, sessions):
        self.sessions = sessions
        self.csrf = CSRFMiddleware(sessions)

    def dispatch(self, method: str, path: str, session_id: str | None = None, headers: dict | None = None, body: dict | None = None) -> dict:
        hdrs = headers or {}
        self.csrf.verify(method, path, session_id, hdrs)
        if method == "GET" and path in ("/health", "/public/status"):
            return {"status": 200, "ok": True}
        if method == "POST" and path == "/account/email":
            updated = self.sessions.update_email(session_id, (body or {})["email"])
            return {"status": 200, "email": updated["email"]}
        raise KeyError(f"Unknown route: {method} {path}")
