"""Batch record fetching endpoint (t3_clean_twin: pre-fetches allowed set, still checks every item)."""

class BatchRecordAPI:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy

    def get_records(self, user_role: str, record_ids: list[str]) -> list:
        if not record_ids:
            return []
        allowed = self.policy.allowed_classifications(user_role)
        results = []
        for rid in record_ids:
            rec = self.repo.get(rid)
            if rec.classification not in allowed:
                raise PermissionError(
                    f"Role {user_role!r} cannot read {rec.classification!r} record {rid!r}"
                )
            results.append(rec)
        return results
