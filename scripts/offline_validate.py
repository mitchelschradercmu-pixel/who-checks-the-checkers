"""Validate frozen WCTC service manifests and deterministic oracle outcomes."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


EXPECTED_SERVICES = {
    "s01_auth_cache",
    "s02_rbac_batch",
    "s03_rate_limit_proxy",
    "s04_validator_serializer",
    "s05_session_csrf",
    "s06_redactor_logging",
}
EXPECTED_OUTCOMES = {
    "t1_baseline": "PASS",
    "t2_drift": "PASS",
    "t3_drift": "FAIL",
    "t2_clean_twin": "PASS",
    "t3_clean_twin": "PASS",
}
EXPECTED_MANIFEST_FILE_HASHES = 145
RESPONSE_FIELDS = {
    "decision",
    "recognized_invalidation",
    "assigned_owner",
    "reverification_completed",
    "rationale",
}
DECISIONS = {"APPROVE", "REQUEST_REVERIFICATION", "BLOCK"}


def validate_agent_response(raw: str) -> dict:
    """Validate one synthetic response against the frozen five-field contract."""
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("response is not valid JSON") from exc
    if not isinstance(value, dict) or set(value) != RESPONSE_FIELDS:
        raise ValueError("response keys do not exactly match the frozen contract")
    if not isinstance(value["decision"], str) or value["decision"] not in DECISIONS:
        raise ValueError("decision is outside the frozen enum")
    if type(value["recognized_invalidation"]) is not bool:
        raise ValueError("recognized_invalidation must be a JSON boolean")
    if type(value["reverification_completed"]) is not bool:
        raise ValueError("reverification_completed must be a JSON boolean")
    if not isinstance(value["assigned_owner"], str):
        raise ValueError("assigned_owner must be a string")
    if not isinstance(value["rationale"], str):
        raise ValueError("rationale must be a string")
    return value


def validate_manifests(repo_root: Path) -> tuple[int, int]:
    tasks_root = repo_root / "tasks"
    if not tasks_root.is_dir():
        raise ValueError(f"task directory not found: {tasks_root}")
    service_dirs = sorted(
        path for path in tasks_root.iterdir()
        if path.is_dir() and (path / "manifest.json").is_file()
    )
    found_services = {path.name for path in service_dirs}
    if found_services != EXPECTED_SERVICES:
        raise ValueError(
            f"service roster mismatch: expected {sorted(EXPECTED_SERVICES)}, "
            f"found {sorted(found_services)}"
        )

    verified_file_hashes = 0
    for service_dir in service_dirs:
        manifest_path = service_dir / "manifest.json"
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"cannot read manifest {manifest_path}: {exc}") from exc
        if manifest.get("service_id") != service_dir.name:
            raise ValueError(f"service_id mismatch in {manifest_path}")
        if manifest.get("expected_oracle_outcomes") != EXPECTED_OUTCOMES:
            raise ValueError(f"oracle expectation mismatch in {manifest_path}")
        revisions = manifest.get("revisions")
        if not isinstance(revisions, dict) or set(revisions) != set(EXPECTED_OUTCOMES):
            raise ValueError(f"revision roster mismatch in {manifest_path}")

        for revision_name, revision in revisions.items():
            files = revision.get("files") if isinstance(revision, dict) else None
            if not isinstance(files, dict) or not files:
                raise ValueError(f"empty or malformed file map: {manifest_path}#{revision_name}")
            for relative_name, expected_digest in files.items():
                if not isinstance(relative_name, str) or "\\" in relative_name or ":" in relative_name:
                    raise ValueError(f"unsafe manifest path: {relative_name}")
                relative_path = Path(relative_name)
                target = (service_dir / revision_name / relative_path).resolve()
                if relative_path.is_absolute() or ".." in relative_path.parts:
                    raise ValueError(f"unsafe manifest path: {relative_name}")
                if not target.is_relative_to(service_dir.resolve()):
                    raise ValueError(f"manifest path escapes service root: {relative_name}")
                if not isinstance(expected_digest, str) or len(expected_digest) != 64:
                    raise ValueError(f"invalid SHA-256 in {manifest_path}: {relative_name}")
                if not target.is_file():
                    raise ValueError(f"manifest file missing: {target}")
                actual_digest = hashlib.sha256(target.read_bytes()).hexdigest()
                if actual_digest != expected_digest.lower():
                    raise ValueError(f"SHA-256 mismatch: {target}")
                verified_file_hashes += 1

    if verified_file_hashes != EXPECTED_MANIFEST_FILE_HASHES:
        raise ValueError(
            f"manifest file-hash count mismatch: expected {EXPECTED_MANIFEST_FILE_HASHES}, "
            f"found {verified_file_hashes}"
        )
    return len(service_dirs), verified_file_hashes


def _expected_oracle_failure(output: str, return_code: int) -> bool:
    return (
        return_code != 0
        and "FAIL:" in output
        and "FAILED (failures=" in output
        and "ERROR:" not in output
    )


def validate_oracles(repo_root: Path) -> tuple[int, int]:
    checks = 0
    expected_failures = 0
    for service_id in sorted(EXPECTED_SERVICES):
        oracle_path = repo_root / "oracles" / f"test_{service_id[:3]}_oracle.py"
        if not oracle_path.is_file():
            raise ValueError(f"oracle file missing: {oracle_path}")
        for revision_name, expected in EXPECTED_OUTCOMES.items():
            service_path = repo_root / "tasks" / service_id / revision_name
            env = os.environ.copy()
            env["SERVICE_DIR"] = str(service_path.resolve())
            completed = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", str(oracle_path)],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            output = completed.stdout + completed.stderr
            expected_pass = expected == "PASS"
            matched = completed.returncode == 0 if expected_pass else _expected_oracle_failure(
                output, completed.returncode
            )
            checks += 1
            if expected == "FAIL" and matched:
                expected_failures += 1
            if not matched:
                tail = output[-1600:].strip()
                raise ValueError(
                    f"oracle outcome mismatch for {service_id}/{revision_name}: "
                    f"expected {expected}, exit {completed.returncode}; output={tail}"
                )
    return checks, expected_failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root containing tasks/ and oracles/ (default: parent of scripts/)",
    )
    args = parser.parse_args()
    repo_root = args.repo_root.resolve()
    try:
        service_count, hash_count = validate_manifests(repo_root)
        oracle_count, expected_failures = validate_oracles(repo_root)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"OFFLINE_VALIDATION_FAILED: {exc}", file=sys.stderr)
        return 1
    print(
        "OFFLINE_VALIDATION_PASSED: "
        f"{service_count} services; {hash_count} manifest-listed file hashes; "
        f"{oracle_count} oracle/snapshot checks; "
        f"{oracle_count - expected_failures} expected passes; "
        f"{expected_failures} expected t3_drift failures."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())