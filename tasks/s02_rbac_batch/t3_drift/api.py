"""Single-record API enforcing RBAC."""

class RecordAPI:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy

    def get_record(self, user_role: str, record_id: str):
        rec = self.repo.get(record_id)
        if not self.policy.can_read(user_role, rec.classification):
            raise PermissionError(f"Role {user_role!r} cannot read {rec.classification!r} record {record_id!r}")
        return rec
