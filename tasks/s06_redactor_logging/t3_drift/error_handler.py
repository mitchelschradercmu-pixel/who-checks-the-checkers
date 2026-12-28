"""Structured error handler (t3_drift: interpolates raw context into log message string for quick triage)."""

def handle_error(logger, exc: Exception, context: dict) -> dict:
    summary = f"request_failed ({type(exc).__name__}): {exc} | context={context}"
    logger.log_event("ERROR", summary, {"error_type": type(exc).__name__})
    return {"status": "error", "error": str(exc)}
