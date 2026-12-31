# WCTC harness: offline checks and historical execution

The harness can run deterministic local checks and can also make live provider requests. These are different activities.

## Offline checks (no provider calls)

From the repository root, run:

```powershell
python -B scripts/offline_validate.py
python -B -m unittest discover -s tests -p test_offline_contract.py -v
```

These commands validate service manifests, file digests, expected oracle outcomes, the structured response contract, synthetic scoring, and validator failure paths using temporary fixtures. They do not execute `harness/runner.py`, contact a provider, use an API key, or analyze study data. CI pins Python 3.14; use that version locally for parity.

## Historical execution and new experiments

`harness/runner.py` supports provider adapters. Any non-`mock` provider can send external requests; API credentials, service terms, model availability, and billing may apply. Hosted endpoints and generation settings may have changed since historical collection, so running the harness again is not a bitwise reproduction of the historical study. Do not rerun the historical study without explicit researcher approval and a documented new-run protocol.

The local `mock` provider is intended only for a smoke check. For a disposable output directory, an example from the repository root is:

```powershell
python -B harness/runner.py --experiment 5.1 --provider mock --services s01_auth_cache --conditions A --trials 1 --tasks-dir tasks --oracles-dir oracles --out-dir "$env:TEMP\wctc-mock" --max-calls 20
python -B harness/score_runs.py "$env:TEMP\wctc-mock\runs_exp5.1.jsonl"
```

Do not place smoke output in canonical `results/` paths. Never put credentials, `.env`, provider logs, local backups, or personal chat exports in the repository.