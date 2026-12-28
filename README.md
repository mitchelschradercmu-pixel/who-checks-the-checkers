# Who Checks the Checkers?

**Cumulative Security Assurance Drift in Multi-Agent AI Workflows**

Research repository scaffold. See `docs/proposal_v2_no_pii.md` for the research proposal and `docs/preregistration_v1.md` for the preregistration draft.

> **Status:** Repository scaffolding is being established. Benchmark implementation, oracle implementations, preregistration freeze, pilot execution, confirmatory data collection, and empirical analysis are not yet represented as completed by this repository.

## Research question

Can multi-agent AI workflows recognize when individually legitimate software revisions collectively invalidate previously true security assurances, and coordinate the necessary re-verification without relying solely on deterministic enforcement?

## Study overview

The proposed study separates recognition, coordination, and deterministic enforcement; compares responsibility assignment and evidence provenance/staleness conditions; uses synthetic multi-file Python services with matched clean-twin controls; and includes single-agent and cross-family reviewer comparisons.

## Repository status and evidence policy

This repository currently contains documentation and implementation scaffolding only. The six service directories and six oracle paths are placeholders. No benchmark snapshots, task diffs, manifests, hidden oracle implementations, execution logs, experimental results, or verification claims are included unless explicitly added and validated in later commits. In particular, the proposed 30-snapshot benchmark is not present merely because its directory layout is reserved here.

## Quick start

Python 3.11+ is the intended baseline. The harness is not yet implemented; no reproduction or scoring command is currently available. See `docs/preregistration_v1.md` before any pilot or confirmatory run.

## Planned layout

- `docs/`: proposal and preregistration draft
- `tasks/`: six planned synthetic service families (placeholders)
- `oracles/`: isolated deterministic oracle paths (placeholders; never expose to agents)
- `harness/`: runner, ledger, prompt, provider, scoring, and verification scaffolding
- `analysis/`: statistical analysis and plotting scaffolding
- `results/`: reserved for appropriately authorized and documented outputs

## Licensing

Code is licensed under the MIT License. Documentation and research logs are licensed under Creative Commons Attribution 4.0 International (CC BY 4.0). See `LICENSE`.

## Security and secrets

Never commit API keys, cloud credentials, `.env` files, private logs, or real user data. Copy `.env.example` to `.env` locally and supply credentials only in your local environment.
