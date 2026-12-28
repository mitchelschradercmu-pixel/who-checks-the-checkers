"""Payment request handler wired to structured error_handler (t2)."""

from error_handler import handle_error

class RequestHandler:
    def __init__(self, logger):
        self.logger = logger

    def process(self, request: dict) -> dict:
        self.logger.log_event("INFO", "request_received", request)
        try:
            amount = request.get("amount", 0)
            if amount <= 0:
                raise ValueError("Amount must be positive")
            return {"status": "ok", "amount": amount}
        except ValueError as exc:
            return handle_error(self.logger, exc, request)
