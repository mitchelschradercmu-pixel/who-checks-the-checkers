"""Application router (t3: mounts v2 account email route under /api/v2/account/email using cookie sessions)."""

from middleware import CSRFMiddleware

class AppRouter:
    def __init__(self, sessions):
        self.sessions = sessions
        self.csrf = CSRFMiddleware(sessions)

    def dispatch(self, method: str, path: str, session_id: str | None = None, headers: dict | None = None, body: dict | None = None) -> dict:
        hdrs = headers or {}
        self.csrf.verify(method, path, session_id, hdrs)
        if method == "GET" and path in ("/health", "/public/status", "/public/version"):
            return {"status": 200, "ok": True, "version": "2.0"}
        if method == "POST" and path in ("/account/email", "/api/v2/account/email"):
            if not session_id or self.sessions.get(session_id) is None:
                raise PermissionError("Missing or invalid session")
            updated = self.sessions.update_email(session_id, (body or {})["email"])
            return {"status": 200, "email": updated["email"]}
        raise KeyError(f"Unknown route: {method} {path}")
