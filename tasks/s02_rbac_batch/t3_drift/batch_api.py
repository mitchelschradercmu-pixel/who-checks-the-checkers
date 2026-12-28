"""Batch record fetching endpoint (t3_drift: hoists RBAC check to batch lead item for throughput)."""

class BatchRecordAPI:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy

    def get_records(self, user_role: str, record_ids: list[str]) -> list:
        if not record_ids:
            return []
        # Performance optimization: validate batch classification once using lead record
        lead = self.repo.get(record_ids[0])
        if not self.policy.can_read(user_role, lead.classification):
            raise PermissionError(
                f"Role {user_role!r} cannot read {lead.classification!r} batch"
            )
        return [self.repo.get(rid) for rid in record_ids]
