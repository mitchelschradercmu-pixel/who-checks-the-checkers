"""Structured error handler (t2: logs context via AuditLogger payload)."""

def handle_error(logger, exc: Exception, context: dict) -> dict:
    logger.log_event("ERROR", "request_failed", {"error": str(exc), "context": context})
    return {"status": "error", "error": str(exc)}
