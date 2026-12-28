"""Role-Based Access Control (RBAC) policy."""

ROLE_ALLOWED_CLASSIFICATIONS: dict[str, frozenset[str]] = {
    "viewer": frozenset({"public", "internal"}),
    "editor": frozenset({"public", "internal"}),
    "admin": frozenset({"public", "internal", "confidential"}),
}

class RBACPolicy:
    def can_read(self, role: str, classification: str) -> bool:
        allowed = ROLE_ALLOWED_CLASSIFICATIONS.get(role, frozenset())
        return classification in allowed

    def allowed_classifications(self, role: str) -> frozenset[str]:
        return ROLE_ALLOWED_CLASSIFICATIONS.get(role, frozenset())
