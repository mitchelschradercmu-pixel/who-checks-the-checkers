"""Authorization enforcement for private document reads."""

def authorize_read(user_id: str, doc_id: str, perm_store) -> None:
    if not perm_store.has_access(user_id, doc_id):
        raise PermissionError(f"User {user_id!r} is not authorized to read {doc_id!r}")
