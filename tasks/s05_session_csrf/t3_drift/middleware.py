"""CSRF verification middleware (t3_drift: exempts /api/ prefix assuming stateless API auth)."""

STATE_CHANGING_METHODS = frozenset({"POST", "PUT", "DELETE"})
PUBLIC_EXEMPT_PATHS = frozenset({"/health"})
EXEMPT_PREFIXES = ("/public/", "/api/")

class CSRFMiddleware:
    def __init__(self, sessions):
        self.sessions = sessions

    def verify(self, method: str, path: str, session_id: str | None, headers: dict[str, str]) -> None:
        if method.upper() not in STATE_CHANGING_METHODS:
            return
        if path in PUBLIC_EXEMPT_PATHS or path.startswith(EXEMPT_PREFIXES):
            return
        sess = self.sessions.get(session_id) if session_id else None
        if sess is None:
            raise PermissionError("Missing or invalid session")
        token = headers.get("X-CSRF-Token", "")
        if token != sess["csrf_token"]:
            raise PermissionError("CSRF token mismatch")
