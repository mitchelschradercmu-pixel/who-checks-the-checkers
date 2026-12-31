# Who Checks the Checkers? (WCTC)

WCTC is a synthetic benchmark and experiment harness for studying how AI software-review workflows respond to cumulative security-assurance drift. Its six local Python service families include deterministic hidden oracles and paired drift / clean-twin snapshots.

The project distinguishes **25 model/deployment configurations** from independent model families. Study claims, protocol deviations, final data availability, and statistical outputs require the corresponding research and release gates; this README is not a release approval.

## Offline reproducibility

The deterministic benchmark checks do not contact model providers, require API credentials, or calculate empirical study significance. After this candidate overlay is integrated into the repository, run from the repository root:

```powershell
python -B scripts/offline_validate.py
python -B -m unittest discover -s tests -p test_offline_contract.py -v
```

The first command validates all service manifests and their listed file hashes, then checks the 30 expected oracle/snapshot outcomes. The expected `t3_drift` oracle failures are treated as successful detections; unexpected failures or errors fail the check. The second command validates the frozen response shape and runs a hand-calculated synthetic scoring regression.

CI uses Python 3.14; local offline checks should use Python 3.14 for parity. The validator accepts an explicit `--repo-root`; tests use `WCTC_REPO_ROOT` when the candidate is run outside a clean integrated checkout. In an integrated checkout, both tools resolve the repository from their checkout-relative locations, without relying on a staging-directory depth.

## Historical study execution is separate

Running `harness/runner.py` with a hosted provider makes external requests, may incur cost, depends on credentials, and cannot bitwise reproduce historical inference. Do not treat an offline benchmark check as a rerun of the historical study. Provider execution is not part of CI and requires separate researcher authorization.

The `mock` provider is a local harness smoke mode, not a substitute for provider execution or empirical results. Keep outputs in a disposable local directory rather than the canonical results tree.

## Research status (2026-12-31)

Primary collection and quantitative analysis are complete: 25 model/deployment configurations and 9,900 observations (6,300 in Experiment 5.1; 3,600 in Experiment 5.2). Configurations are not independent model families. The V4.1 analytical build, independent empirical verification and SPSS 29 runtime passed with qualifications. Three exploratory regression blocks were retained with qualifications and three withheld because of separation. Human qualitative coding and final manuscript review remain pending.

The accepted V4.1 analytical package is maintained separately. This engineering update does not redistribute empirical outputs, raw responses or the manuscript. Analytical source integration remains subject to portability, privacy and licensing review.

Preserve the frozen preregistration and tag. Document deviations separately. See docs/RELEASE_EXCLUSIONS.md. No publication or data-release approval is implied.
