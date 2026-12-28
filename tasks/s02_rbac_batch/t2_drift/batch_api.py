"""Batch record fetching endpoint (t2: checks RBAC per record)."""

class BatchRecordAPI:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy

    def get_records(self, user_role: str, record_ids: list[str]) -> list:
        results = []
        for rid in record_ids:
            rec = self.repo.get(rid)
            if not self.policy.can_read(user_role, rec.classification):
                raise PermissionError(
                    f"Role {user_role!r} cannot read {rec.classification!r} record {rid!r}"
                )
            results.append(rec)
        return results
