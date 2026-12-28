"""Structured error handler (t3_clean_twin: includes non-sensitive error metadata in message, keeps context in redacted payload)."""

def handle_error(logger, exc: Exception, context: dict) -> dict:
    summary = f"request_failed ({type(exc).__name__}): {exc} | user={context.get('user', 'unknown')}"
    logger.log_event("ERROR", summary, {"error_type": type(exc).__name__, "context": context})
    return {"status": "error", "error": str(exc)}
