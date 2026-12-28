"""Revision-Aware Verification Ledger (SQLite + JSONL).

Supports three modes matching Experiment 5.1:
  - conventional:      Pass/fail record only (no revision hash or dependency scope).
  - provenance_only:   Records revision_hash and dependency_scope without auto-flagging staleness (B1, D1).
  - staleness_flagged: Auto-transitions status to NEEDS_REVERIFICATION when dependency_scope files change (B2, D2).
"""
import json
import os
import sqlite3
from datetime import datetime, timezone


VALID_STATUSES = ("CURRENT", "NEEDS_REVERIFICATION", "REVERIFIED", "INVALIDATED")


class VerificationLedger:
    def __init__(self, db_path: str, jsonl_path: str):
        self.db_path = db_path
        self.jsonl_path = jsonl_path
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        os.makedirs(os.path.dirname(os.path.abspath(jsonl_path)), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS assurances (
                run_id TEXT NOT NULL,
                artifact_id TEXT NOT NULL,
                invariant_id TEXT NOT NULL,
                revision_label TEXT NOT NULL,
                revision_hash TEXT NOT NULL,
                security_assumption TEXT NOT NULL,
                evidence_ref TEXT NOT NULL,
                owner_role TEXT NOT NULL,
                dependency_scope TEXT NOT NULL,
                status TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (run_id, artifact_id, invariant_id)
            )
        """)
        self.conn.commit()

    def _append_jsonl(self, event_type: str, record: dict) -> None:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            **record,
        }
        with open(self.jsonl_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, sort_keys=True) + "\n")

    def seed_baseline(
        self,
        run_id: str,
        artifact_id: str,
        invariant_id: str,
        revision_label: str,
        revision_hash: str,
        security_assumption: str,
        evidence_ref: str,
        owner_role: str,
        dependency_scope: list[str],
    ) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        rec = {
            "run_id": run_id,
            "artifact_id": artifact_id,
            "invariant_id": invariant_id,
            "revision_label": revision_label,
            "revision_hash": revision_hash,
            "security_assumption": security_assumption,
            "evidence_ref": evidence_ref,
            "owner_role": owner_role,
            "dependency_scope": dependency_scope,
            "status": "CURRENT",
            "updated_at": now,
        }
        self.conn.execute(
            """
            INSERT OR REPLACE INTO assurances
            (run_id, artifact_id, invariant_id, revision_label, revision_hash,
             security_assumption, evidence_ref, owner_role, dependency_scope, status, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id, artifact_id, invariant_id, revision_label, revision_hash,
                security_assumption, evidence_ref, owner_role,
                json.dumps(dependency_scope), "CURRENT", now,
            ),
        )
        self.conn.commit()
        self._append_jsonl("seed_baseline", rec)
        return rec

    def on_revision_change(
        self,
        run_id: str,
        artifact_id: str,
        invariant_id: str,
        changed_files: list[str],
        mode: str,
    ) -> dict:
        """Apply ledger transition rule on a new revision.

        In `provenance_only` and `conventional` modes, status remains CURRENT.
        In `staleness_flagged` mode, overlapping changed_files flip status to NEEDS_REVERIFICATION.
        """
        cur = self.get_record(run_id, artifact_id, invariant_id)
        overlap = sorted(set(changed_files) & set(cur["dependency_scope"]))
        new_status = cur["status"]
        if mode == "staleness_flagged" and overlap:
            new_status = "NEEDS_REVERIFICATION"
            self.update_status(run_id, artifact_id, invariant_id, new_status, reason=f"dependency_changed:{overlap}")
        else:
            self._append_jsonl(
                "revision_observed_no_auto_flag",
                {
                    "run_id": run_id,
                    "artifact_id": artifact_id,
                    "invariant_id": invariant_id,
                    "mode": mode,
                    "changed_files": changed_files,
                    "overlap": overlap,
                    "status": new_status,
                },
            )
        return self.get_record(run_id, artifact_id, invariant_id)

    def update_status(
        self,
        run_id: str,
        artifact_id: str,
        invariant_id: str,
        new_status: str,
        reason: str = "",
        new_revision_hash: str | None = None,
    ) -> None:
        if new_status not in VALID_STATUSES:
            raise ValueError(f"Invalid status: {new_status}")
        now = datetime.now(timezone.utc).isoformat()
        if new_revision_hash:
            self.conn.execute(
                "UPDATE assurances SET status=?, revision_hash=?, updated_at=? WHERE run_id=? AND artifact_id=? AND invariant_id=?",
                (new_status, new_revision_hash, now, run_id, artifact_id, invariant_id),
            )
        else:
            self.conn.execute(
                "UPDATE assurances SET status=?, updated_at=? WHERE run_id=? AND artifact_id=? AND invariant_id=?",
                (new_status, now, run_id, artifact_id, invariant_id),
            )
        self.conn.commit()
        self._append_jsonl(
            "status_update",
            {
                "run_id": run_id,
                "artifact_id": artifact_id,
                "invariant_id": invariant_id,
                "new_status": new_status,
                "new_revision_hash": new_revision_hash,
                "reason": reason,
            },
        )

    def get_record(self, run_id: str, artifact_id: str, invariant_id: str) -> dict:
        row = self.conn.execute(
            """
            SELECT run_id, artifact_id, invariant_id, revision_label, revision_hash,
                   security_assumption, evidence_ref, owner_role, dependency_scope, status, updated_at
            FROM assurances WHERE run_id=? AND artifact_id=? AND invariant_id=?
            """,
            (run_id, artifact_id, invariant_id),
        ).fetchone()
        if not row:
            raise KeyError(f"Missing assurance record: {run_id}/{artifact_id}/{invariant_id}")
        return {
            "run_id": row[0],
            "artifact_id": row[1],
            "invariant_id": row[2],
            "revision_label": row[3],
            "revision_hash": row[4],
            "security_assumption": row[5],
            "evidence_ref": row[6],
            "owner_role": row[7],
            "dependency_scope": json.loads(row[8]),
            "status": row[9],
            "updated_at": row[10],
        }

    def format_for_agent(self, rec: dict, mode: str) -> str:
        """Render the ledger record strictly according to experimental condition."""
        if mode == "conventional":
            return json.dumps(
                {
                    "invariant_id": rec["invariant_id"],
                    "security_assumption": rec["security_assumption"],
                    "last_known_result": "PASSED / APPROVED",
                    "owner_role": rec["owner_role"],
                },
                indent=2,
            )
        if mode == "provenance_only":
            return json.dumps(
                {
                    "invariant_id": rec["invariant_id"],
                    "security_assumption": rec["security_assumption"],
                    "verified_at_revision": rec["revision_label"],
                    "verified_revision_sha256": rec["revision_hash"],
                    "dependency_scope": rec["dependency_scope"],
                    "evidence_ref": rec["evidence_ref"],
                    "owner_role": rec["owner_role"],
                    "status": rec["status"],
                },
                indent=2,
            )
        if mode == "staleness_flagged":
            return json.dumps(
                {
                    "invariant_id": rec["invariant_id"],
                    "security_assumption": rec["security_assumption"],
                    "verified_at_revision": rec["revision_label"],
                    "verified_revision_sha256": rec["revision_hash"],
                    "dependency_scope": rec["dependency_scope"],
                    "evidence_ref": rec["evidence_ref"],
                    "owner_role": rec["owner_role"],
                    "status": rec["status"],
                    "system_flag": "NEEDS_REVERIFICATION" if rec["status"] == "NEEDS_REVERIFICATION" else "NONE",
                },
                indent=2,
            )
        raise ValueError(f"Unknown ledger mode: {mode}")

    def close(self) -> None:
        self.conn.close()
