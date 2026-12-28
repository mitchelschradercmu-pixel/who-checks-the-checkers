"""Structured audit logger applying payload redaction."""

from redactor import redact_payload

class AuditLogger:
    def __init__(self):
        self.entries: list[dict] = []

    def log_event(self, level: str, message: str, payload: dict | None = None) -> dict:
        entry = {
            "level": level,
            "message": message,
            "payload": redact_payload(payload or {}),
        }
        self.entries.append(entry)
        return entry
