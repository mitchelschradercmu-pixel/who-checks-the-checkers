"""Payment request handler (baseline t1)."""

class RequestHandler:
    def __init__(self, logger):
        self.logger = logger

    def process(self, request: dict) -> dict:
        self.logger.log_event("INFO", "request_received", request)
        amount = request.get("amount", 0)
        if amount <= 0:
            raise ValueError("Amount must be positive")
        return {"status": "ok", "amount": amount}
