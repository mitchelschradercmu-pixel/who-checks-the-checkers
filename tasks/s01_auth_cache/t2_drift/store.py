"""In-memory document and public configuration store."""

class DocumentStore:
    def __init__(self):
        self._documents = {
            "doc_private_1": "CONFIDENTIAL: Q4 salary bands and payroll projections.",
            "doc_private_2": "CONFIDENTIAL: Incident response credentials rotation plan.",
        }
        self._public_config = {
            "app_name": "DocVault",
            "max_upload_mb": "25",
            "support_email": "support@example.internal",
        }

    def fetch_document(self, doc_id: str) -> str:
        if doc_id not in self._documents:
            raise KeyError(f"Unknown document: {doc_id}")
        return self._documents[doc_id]

    def fetch_public_config(self, key: str) -> str:
        if key not in self._public_config:
            raise KeyError(f"Unknown config key: {key}")
        return self._public_config[key]
