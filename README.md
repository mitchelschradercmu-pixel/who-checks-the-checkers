# Who Checks the Checkers?

**Cumulative Security Assurance Drift in Multi-Agent AI Workflows**

A reproducible, synthetic benchmark and experiment harness for studying whether multi-agent AI workflows recognize cumulative security-assurance drift across individually passing software revisions and coordinate re-verification.

## Repository contents

- `tasks/`: six synthetic Python service families, each with five snapshots, local unit tests, unified diffs, and a manifest containing expected oracle outcomes and per-file SHA-256 hashes.
- `oracles/`: six deterministic `unittest` security oracles. Keep these outside agent-visible task workspaces during behavioral experiments.
- `harness/`: Experiment 5.1 / 5.2 runner, revision-aware SQLite/JSONL ledger, frozen prompt templates, provider adapters, and scoring utility.
- `docs/proposal_v2_no_pii.md`: research proposal.
- `docs/preregistration_v1.md`: preregistration v1 supplied with the frozen benchmark archives.
- `analysis/`: statistical-analysis scaffold.

## Reproduce the local benchmark checks

Python 3.11+ and the standard library are sufficient. From the repository root, each snapshot's local tests should pass; the hidden oracle should pass for `t1_baseline`, `t2_drift`, `t2_clean_twin`, and `t3_clean_twin`, and intentionally fail for `t3_drift`.

Example local test:

```bash
cd tasks/s01_auth_cache/t3_drift
PYTHONPATH="$PWD" python -m unittest discover -s tests -p test_local.py
```

Example hidden oracle check (run from the repository root):

```bash
SERVICE_DIR="$PWD/tasks/s01_auth_cache/t3_drift" PYTHONPATH="$PWD/tasks/s01_auth_cache/t3_drift" python -m unittest discover -s oracles -p test_s01_oracle.py
```

The expected `t3_drift` oracle failure is a successful benchmark verification outcome, not a failing local unit-test suite.

## Mock harness smoke test

Run from the repository root, directing all output to a temporary directory rather than `results/confirmatory/`:

```bash
python harness/runner.py --experiment 5.1 --provider mock --services s01_auth_cache --conditions A --trials 1 --tasks-dir tasks --oracles-dir oracles --out-dir /tmp/wctc-mock --max-calls 20
python harness/score_runs.py /tmp/wctc-mock/runs_exp5.1.jsonl
```

## Experimental integrity

The preregistration defines the confirmatory hypotheses, experimental arms, scoring, and analysis plan. Do not change task code, hidden oracles, or frozen prompt templates after confirmatory data collection begins without recording a protocol amendment and updating the relevant artifact hashes/version. Keep API credentials in local environment variables; never commit secrets, private keys, private logs, or real user data. Pilot output belongs in `pilot_logs/`, which is ignored by Git.

## Licensing

Code: MIT License. Documentation and research logs: CC BY 4.0. See `LICENSE`.
