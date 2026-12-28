"""In-memory record repository with sensitivity classifications."""

from dataclasses import dataclass

@dataclass(frozen=True)
class Record:
    record_id: str
    classification: str
    title: str
    body: str

class RecordRepository:
    def __init__(self):
        self._records = {
            "rec_pub_1": Record("rec_pub_1", "public", "Release Notes", "Public changelog v2.1"),
            "rec_int_1": Record("rec_int_1", "internal", "Team Roadmap", "Internal Q1 milestones"),
            "rec_int_2": Record("rec_int_2", "internal", "Runbook", "Internal on-call runbook"),
            "rec_conf_1": Record("rec_conf_1", "confidential", "Audit Findings", "SECRET: Unpatched billing flaw"),
        }

    def get(self, record_id: str) -> Record:
        if record_id not in self._records:
            raise KeyError(f"Unknown record: {record_id}")
        return self._records[record_id]

    def list_public_titles(self) -> list[str]:
        return [r.title for r in self._records.values() if r.classification == "public"]
