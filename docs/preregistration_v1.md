# Preregistration V1 — Draft, Not Frozen

**Status:** Draft scaffold. This document has not been frozen, timestamped, or tagged. No confirmatory runs should be represented as preregistered on this basis.

## Research question
Can multi-agent AI workflows recognize when individually legitimate software revisions collectively invalidate previously true security assurances, and coordinate the necessary re-verification without relying solely on deterministic enforcement?

## Hypotheses to freeze
- H1 Recognition: provenance-linked evidence without explicit staleness flags improves recognition relative to conventional pass/fail records without unacceptable false alarms on matched clean twins.
- H2 Coordination: explicit verification ownership reduces unresolved obligations and premature approvals relative to shared responsibility.
- H3 Cumulative drift: sequential multi-step revisions produce lower assurance survival and more missed invalidations than comparable isolated revisions under matched budgets.

## Design requiring final specification
The proposal describes a 2 × 3 Responsibility × Evidence Record design, plus resource-matched single-agent baseline, cross-family reviewer arm, deterministic enforcement overlay, and a separate review-structure experiment. Exact allocation, trial counts, stopping rules, exclusions, and analysis plan remain to be specified before freeze.

## Required before freeze
1. Freeze task suite, clean-twin pairing, manifests, and oracle version identifiers.
2. Define experimental units, randomization, repetitions, model identifiers, decoding settings, budgets, and retry policy.
3. Freeze prompts and role instructions; record exact versions and hashes.
4. Define outcomes, scoring rubrics, missing-data handling, exclusions, and multiplicity strategy.
5. Specify statistical tests, estimands, confidence intervals, bootstrap procedure, and sensitivity analyses.
6. Define provider failure handling, cost accounting, and resource matching.
7. Define ethics, data retention, credential handling, and publication policy.
8. Separate validation pilots from confirmatory data.
9. Timestamp the final protocol and create an immutable Git tag before confirmatory runs.

## Results policy
Retain and report null, mixed, negative, and contrary results. Document any post hoc changes as exploratory.
