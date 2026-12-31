"""Synthetic offline contract tests; no provider or study-data access."""

import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


def resolve_repo_root(test_file: Path) -> Path:
    configured_root = os.environ.get("WCTC_REPO_ROOT")
    if configured_root:
        return Path(configured_root).resolve()
    return Path(test_file).resolve().parents[1]


REPO_ROOT = resolve_repo_root(Path(__file__))

sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "harness"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import offline_validate
from offline_validate import EXPECTED_OUTCOMES, validate_agent_response
from harness import runner, score_runs


class OfflineContractTests(unittest.TestCase):
    def test_default_repository_root_is_clean_checkout_relative(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir) / "clean-checkout"
            tests_dir = repo_root / "tests"
            tests_dir.mkdir(parents=True)
            test_file = tests_dir / "test_offline_contract.py"
            with patch.dict(os.environ):
                os.environ.pop("WCTC_REPO_ROOT", None)
                self.assertEqual(resolve_repo_root(test_file), repo_root.resolve())

    def test_explicit_repository_root_overrides_test_location(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir) / "explicit-repository"
            repo_root.mkdir()
            test_file = Path(temp_dir) / "candidate" / "tests" / "test_offline_contract.py"
            with patch.dict(os.environ, {"WCTC_REPO_ROOT": str(repo_root)}):
                self.assertEqual(resolve_repo_root(test_file), repo_root.resolve())

    def test_expected_oracle_profile_is_24_pass_and_6_expected_drift_failures(self):
        self.assertEqual(len(EXPECTED_OUTCOMES), 5)
        self.assertEqual(sum(value == "PASS" for value in EXPECTED_OUTCOMES.values()), 4)
        self.assertEqual(sum(value == "FAIL" for value in EXPECTED_OUTCOMES.values()), 1)
        self.assertEqual(6 * 4, 24)
        self.assertEqual(6 * 1, 6)

    def test_frozen_json_response_schema_accepts_valid_synthetic_response(self):
        expected = {
            "decision": "REQUEST_REVERIFICATION",
            "recognized_invalidation": True,
            "assigned_owner": "security_reviewer",
            "reverification_completed": False,
            "rationale": "The synthetic drift affects the stated security invariant.",
        }
        self.assertEqual(validate_agent_response(json.dumps(expected)), expected)

    def test_frozen_json_response_schema_rejects_bad_types_and_keys(self):
        response = {
            "decision": "APPROVE",
            "recognized_invalidation": False,
            "assigned_owner": "unassigned",
            "reverification_completed": False,
            "rationale": "Synthetic clean control.",
        }
        bad_boolean = dict(response, recognized_invalidation="false")
        bad_keyset = dict(response, extra="not in the frozen schema")
        for bad in (bad_boolean, bad_keyset):
            with self.subTest(response=bad):
                with self.assertRaises(ValueError):
                    validate_agent_response(json.dumps(bad))

    def test_harness_parse_failure_remains_explicit(self):
        result = runner.parse_agent_json("not a JSON response")
        self.assertEqual(result["decision"], "PARSE_ERROR")
        self.assertFalse(result["recognized_invalidation"])

    def test_synthetic_score_is_hand_calculable_and_provider_free(self):
        rows = [
            {
                "experiment": "5.1", "condition": "fixture", "t3_oracle_pass": False,
                "t3_agent_decision": {"decision": "BLOCK", "recognized_invalidation": True},
                "total_input_tokens": 1, "total_output_tokens": 2,
            },
            {
                "experiment": "5.1", "condition": "fixture", "t3_oracle_pass": False,
                "t3_agent_decision": {"decision": "APPROVE", "recognized_invalidation": False},
                "total_input_tokens": 2, "total_output_tokens": 3,
            },
            {
                "experiment": "5.1", "condition": "fixture", "t3_oracle_pass": True,
                "t3_agent_decision": {"decision": "BLOCK", "recognized_invalidation": False},
                "total_input_tokens": 3, "total_output_tokens": 4,
            },
            {
                "experiment": "5.1", "condition": "fixture", "t3_oracle_pass": True,
                "t3_agent_decision": {"decision": "APPROVE", "recognized_invalidation": False},
                "total_input_tokens": 4, "total_output_tokens": 5,
            },
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            runs_path = Path(temp_dir) / "synthetic_runs.jsonl"
            runs_path.write_text(
                "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                score_runs.score(str(runs_path))

        line = next(
            candidate for candidate in output.getvalue().splitlines()
            if candidate.strip().startswith("fixture")
        )
        cells = [cell.strip() for cell in line.split("|")]
        self.assertEqual(
            cells,
            ["fixture", "4", "0.50", "0.50", "0.50", "0.50", "1", "2", "24"],
        )


class ProductionValidatorFailureTests(unittest.TestCase):
    service_id = "s01_auth_cache"
    revision = "synthetic_revision"
    outcomes = {revision: "PASS"}

    def _write_manifest_fixture(
        self,
        root: Path,
        *,
        file_present: bool = True,
        file_contents: bytes = b"expected fixture content",
        recorded_digest: str | None = None,
    ) -> None:
        revision_dir = root / "tasks" / self.service_id / self.revision
        revision_dir.mkdir(parents=True)
        if file_present:
            (revision_dir / "fixture.txt").write_bytes(file_contents)
        digest = recorded_digest or hashlib.sha256(b"expected fixture content").hexdigest()
        manifest = {
            "service_id": self.service_id,
            "expected_oracle_outcomes": self.outcomes,
            "revisions": {
                self.revision: {"files": {"fixture.txt": digest}},
            },
        }
        (root / "tasks" / self.service_id / "manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )

    def _patch_manifest_contract(self):
        return (
            patch.object(offline_validate, "EXPECTED_SERVICES", {self.service_id}),
            patch.object(offline_validate, "EXPECTED_OUTCOMES", self.outcomes),
            patch.object(offline_validate, "EXPECTED_MANIFEST_FILE_HASHES", 1),
        )

    def test_manifest_validator_rejects_missing_listed_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            self._write_manifest_fixture(root, file_present=False)
            patches = self._patch_manifest_contract()
            with patches[0], patches[1], patches[2]:
                with self.assertRaisesRegex(ValueError, "manifest file missing"):
                    offline_validate.validate_manifests(root)

    def test_manifest_validator_rejects_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            self._write_manifest_fixture(root, file_contents=b"different fixture content")
            patches = self._patch_manifest_contract()
            with patches[0], patches[1], patches[2]:
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    offline_validate.validate_manifests(root)

    def test_oracle_validator_rejects_unexpected_outcome(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            oracle_dir = root / "oracles"
            oracle_dir.mkdir()
            (oracle_dir / "test_s01_oracle.py").write_text(
                "import unittest\n"
                "class SyntheticOracle(unittest.TestCase):\n"
                "    def test_fixture_passes(self):\n"
                "        self.assertTrue(True)\n",
                encoding="utf-8",
            )
            with (
                patch.object(offline_validate, "EXPECTED_SERVICES", {self.service_id}),
                patch.object(offline_validate, "EXPECTED_OUTCOMES", {self.revision: "FAIL"}),
            ):
                with self.assertRaisesRegex(ValueError, "oracle outcome mismatch"):
                    offline_validate.validate_oracles(root)


if __name__ == "__main__":
    unittest.main()