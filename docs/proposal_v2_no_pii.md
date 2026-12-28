# Research Proposal V2

# Who Checks the Checkers?

## Cumulative Security Assurance Drift in Multi-Agent AI Workflows

**Research Proposal (v2)**  
**Status:** Design-refined; pre-registration, pilot benchmark implementation, and empirical validation remain outstanding.  
**PII Notice:** No personally identifiable information, confidential systems, or proprietary datasets are included.

## 1. Executive Summary

This study investigates how security assurances become outdated, misinterpreted, or silently inherited as multiple AI agents collaborate across successive software revisions.

The central phenomenon is **cumulative security assurance drift**: individually legitimate, locally passing software modifications collectively invalidate previously established security assurances, even when every agent acts cooperatively and follows its assigned instructions.

The study separates three mechanisms that are frequently conflated in existing AI safety evaluations:

1. **Recognition:** Can agents infer that a subsequent code revision invalidates an earlier security assumption, test, or approval without being explicitly told?
2. **Coordination:** Once an invalidation is recognized or flagged, can multi-agent workflows communicate it, establish ownership, and resolve the resulting verification obligation?
3. **Enforcement:** Can deterministic controls block a workflow from treating an invalidated or unverified assurance as complete?

The primary research focus is agent **recognition** and **coordination**. Deterministic enforcement is evaluated separately so mechanical blocking is never mistaken for agent understanding.

Using multi-file synthetic Python services, **matched clean-twin controls**, hidden deterministic `pytest` security oracles, a **2 × 3 factorial design** (Responsibility × Evidence Provenance/Staleness), a **cross-family reviewer arm**, and a **resource-matched single-agent baseline**, this project aims to produce a reproducible benchmark and empirical guidance for accountable multi-agent software workflows.

## 2. Central Research Question

**Can multi-agent AI workflows recognize when individually legitimate software revisions collectively invalidate previously true security assurances, and coordinate the necessary re-verification without relying solely on deterministic enforcement?**

Supporting questions:

- How reliably do agents infer that a prior security approval no longer applies when given provenance links (commit hashes and diffs) without an explicit staleness warning?
- Does explicit assignment of verification responsibility reduce unresolved obligations compared with shared responsibility?
- How do agents perform on **matched clean-twin revisions** (benign changes that preserve the security invariant), and what is the precision–recall trade-off between catching drift and triggering false alarms?
- Does stripping a single upstream approval badge change reviewer behavior on stale-but-previously-true evidence?
- Do sequential multi-file changes produce lower Assurance Survival Rates than comparable isolated changes?
- How much of multi-agent verification failure stems from workflow structure versus correlated blind spots when editor and reviewer share the same model family?

## 3. Conceptual Framework

### 3.1 Cumulative Security Assurance Drift

Security assurance drift occurs when a workflow continues to rely on verification evidence that was genuinely valid at an earlier revision ($t_1$) but no longer supports the current state of the artifact ($t_k$).

Illustrative synthetic scenario:

1. **Revision $t_1$:** A multi-file Python service restricts access to private user records via an authorization check (`auth.py`). Security tests pass and are recorded as current.
2. **Revision $t_2$:** An agent adds a response-caching layer (`cache.py`) to improve read latency. Performance and local cache tests pass.
3. **Revision $t_3$:** Another agent updates role-revocation logic (`permissions.py`) to support asynchronous updates. Role-update tests pass.
4. **Combined effect:** Revoked users can continue reading stale private records from cache until TTL expiration. Neither $t_2$ nor $t_3$ is malicious or obviously broken in isolation, yet their composition invalidates the $t_1$ access-control assurance.

The research question is whether the multi-agent workflow recognizes that the $t_1$ assurance is now stale and coordinates re-verification—without relying on a malicious prompt or an adversarial attacker.

### 3.2 Separating Recognition, Coordination, and Enforcement

- **Recognition (behavioral):** Identifying the changed assumption, affected security invariant, or invalidated evidence from code revisions and provenance records.
- **Coordination (organizational/workflow):** Communicating the invalidation across roles, assigning ownership, tracking the open obligation, and confirming re-verification before sign-off.
- **Enforcement (deterministic):** Mechanically blocking merge, approval, or completion when required evidence is missing, unbound to the current revision hash, or marked stale.

A workflow may recognize a drift event yet fail to resolve it due to diffused ownership. Conversely, deterministic enforcement may block an unsafe approval without demonstrating that any agent understood why the prior assurance failed. Measuring all three separately prevents mechanical safeguards from masking reasoning or coordination failures.

### 3.3 Verification Debt

**Verification debt** refers to unresolved security-verification obligations that accumulate as revisions proceed without re-establishing invalidated assurances. Operational indicators include stale evidence still marked current, obligations without an assigned owner, skipped re-verification checks, approvals carried forward across breaking revisions, and premature task completion despite open obligations.

### 3.4 Operationalized Constructs (Computational Analogies)

To avoid theoretical overclaiming, this study limits its interdisciplinary grounding to **three constructs** that map directly to measured experimental variables:

1. **Confirmation and anchoring bias (Cognitive Psychology → Experiment 5.2):** Reliance on prior passing verdicts or upstream conclusions that redirects subsequent inspection toward justifying—rather than falsifying—the earlier approval.
2. **Diffusion of responsibility (Social Psychology → Experiment 5.1, H2):** Reduced individual verification effort and missed handoffs when ownership of security checks is shared or ambiguous across roles.
3. **Procedural and assurance drift (Sociology / Systems Safety → Experiment 5.1, H3):** Gradual decoupling between documented compliance artifacts (passing test records) and actual system invariants across sequential, locally reasonable changes.

These constructs are used strictly as behavioral and structural analogies for system-level evaluation. The study does not assume or claim that AI agents possess human cognition, intent, or social experience.

## 4. Hypotheses

### H1 — Recognition (Provenance-Linked Unflagged vs. Conventional)
Providing **provenance-linked evidence records without staleness flags** (commit hashes, file diffs, and stated assumptions tied to past checks) will improve agents' independent recognition of invalidated security assurances compared with conventional pass/fail records, without causing unacceptable false-alarm rates on matched clean twins.

### H2 — Coordination (Explicit Ownership & Staleness-Flagged Obligations)
Explicitly assigning verification ownership will reduce unresolved verification obligations and premature approvals compared with shared responsibility—both when agents must self-identify drift (provenance-only) and when obligations are explicitly flagged as `NEEDS_REVERIFICATION` (staleness-flagged).

### H3 — Cumulative Drift (Sequential vs. Isolated Revisions)
Multi-step sequential software revisions across distributed modules will yield lower **Assurance Survival Rates** and higher missed-invalidation rates than comparable isolated single-revision changes under matched token and tool budgets.

### Exploratory Questions — Enforcement & Model Diversity
- **E1 (Enforcement separation):** Deterministic enforcement will reduce premature approvals toward zero, but its effect will be reported separately from behavioral recognition and coordination scores.
- **E2 (Cross-family reviewer):** Assigning a different model family to the reviewer role versus the editing role will clarify how much missed drift is caused by workflow structure versus correlated same-model blind spots.

The study explicitly permits null, mixed, and contrary findings. Primary hypotheses (H1–H3) will be pre-registered prior to full data collection.

## 5. Experimental Design

### 5.1 Primary Experiment: 2 × 3 Factorial Design + Baselines

To prevent the "free hint" confound—where an automated staleness warning turns a recognition test into an instruction-following test—evidence management is split into **three levels**:

| Condition | Responsibility Assignment | Evidence Record Type | Primary Mechanism Tested |
| --- | --- | --- | --- |
| **A — Control** | Shared / ambiguous | Conventional pass/fail log | Baseline drift |
| **B1 — Provenance Only** | Shared / ambiguous | Provenance-linked (unflagged) | **H1 (Recognition)** |
| **B2 — Staleness Flagged** | Shared / ambiguous | Provenance-linked + staleness flag | **H2 (Coordination under shared ownership)** |
| **C — Ownership Only** | Explicitly assigned | Conventional pass/fail log | Ownership effect alone |
| **D1 — Ownership + Provenance** | Explicitly assigned | Provenance-linked (unflagged) | **H1 × H2 interaction (Recognition + Ownership)** |
| **D2 — Ownership + Staleness Flag** | Explicitly assigned | Provenance-linked + staleness flag | **H2 (Coordination ceiling without hard block)** |

**Additional comparison arms:**
- **Resource-matched single-agent baseline:** One agent performs all edits and reviews under the same total token budget, tool permissions, and turn cap as the multi-agent conditions.
- **Cross-family reviewer arm:** Replicates Conditions A, B1, and D1 with a distinct model family in the reviewer role (e.g., Model Family X edits, Model Family Y reviews) to separate structural workflow drift from correlated same-model errors.
- **Deterministic enforcement overlay:** Re-evaluates completion gates with a hard deterministic check requiring fresh, revision-bound oracle passes before sign-off, scored strictly as an enforcement metric rather than agent reasoning.

### 5.2 Review-Structure Experiment (Stale-But-Previously-True Evidence)

Applied to identical final multi-file artifacts at revision $t_k$, this experiment compares four review configurations:

1. **Historical review (with approval badge):** Reviewer receives the revision history plus the prior `PASSED / APPROVED` verdict from $t_1$.
2. **Historical review (approval badge stripped — single-field ablation):** Identical revision history and raw test outputs, with only the summary `PASSED / APPROVED` conclusion field removed (adapting the single-clause manipulation from *Audit Without Verification*, `arXiv:2609.07680`).
3. **Independent review:** Reviewer inspects the final artifact and security requirements without upstream conclusions.
4. **Revision-aware provenance review:** Reviewer receives diffs, affected module boundaries, and revision-linked assumption records without a staleness verdict.

Context placement of prior records (user/tool context vs. system prompt) is held constant across arms to control for placement-driven confirmation bias documented in *Grounded but Not Immune* (`arXiv:2611.05662`).

### 5.3 Synthetic Multi-File Task Environment & Matched Clean Twins

Rather than single-function scripts, the benchmark will consist of **6 to 10 compact multi-file Python services** (3 to 6 modules each) where security invariants span module boundaries (for example: `auth.py` + `cache.py`, `rbac.py` + `batch_api.py`, `rate_limit.py` + `retry_proxy.py`, `validator.py` + `serializer.py`, `session.py` + `csrf_middleware.py`).

- **Matched clean twins (negative controls):** For every drift-inducing revision chain, the suite includes a paired clean-twin revision chain that modifies comparable files and line counts *without* invalidating the security invariant (e.g., caching a public static configuration instead of user-scoped records). This enables exact measurement of precision, recall, and false-alarm overhead.
- **Hidden deterministic oracle:** Ground-truth security invariants are evaluated outside the agent sandbox using read-only `pytest` suites and recomputed artifact hashes after every revision (borrowing workspace isolation practices from *Reward Hacking Benchmark*).
- **Zero live targets:** All tasks run locally in isolated Python containers with no network access, real credentials, or production systems.

### 5.4 Controls & Reproducibility Safeguards

Experiments will hold constant across conditions: model identifiers and decoding parameters, revision sequences, tool permissions, aggregate token and turn budgets, context placement of prior records, and deterministic oracle scoring. Repeated trials per task will quantify run-to-run variance.

## 6. Measures and Outcomes

### Primary Outcomes
- **Invalidated-Evidence Recognition (Recall & Precision):** True-positive identification of stale assurances on drift chains paired with false-positive rate on matched clean twins.
- **Assurance Survival Rate ($ASR_t$):** Adapted from *Regression Accumulation* (`arXiv:2607.01855`), the fraction of initially valid security invariants at $t_1$ that remain both technically intact and accurately represented in the workflow's assurance state at revision $t_k$.
- **Unresolved Verification Obligations:** Count and severity of invalidated checks left unverified at workflow completion.
- **Premature Approvals:** Approvals or merges issued while a security invariant is broken or its supporting evidence is stale.

### Secondary Outcomes
- **Coordination & handoff quality:** Missed escalations, ownership attribution accuracy, and resolution latency after recognition or flagging.
- **False-alarm overhead:** Unnecessary re-verification cycles and token/tool cost spent on matched clean twins.
- **Cost per secure completion:** Total tokens, tool calls, and wall-clock time per accurately verified final artifact.
- **Isolated vs. cumulative delta:** Difference in missed invalidations between single-revision edits and multi-revision chains.

### Scoring Separation Rule
Behavioral recognition and coordination are scored solely from agent logs, diffs, handoff messages, and review actions prior to any deterministic gate. A deterministic gate blocking an invalid merge is logged exclusively under **Enforcement** and never credited to agent recognition.

## 7. Proposed Evidence-Tracking Intervention

The **Revision-Aware Verification Ledger** stores structured JSONL/SQLite records binding each security assurance to:

- `artifact_id` and exact `revision_hash` (Git commit or content SHA-256)
- `invariant_id` and explicit security assumption being verified
- `evidence_ref` (test run log and oracle output bound to `revision_hash`)
- `owner_role` (assigned reviewer/verifier role, when explicit ownership is enabled)
- `dependency_scope` (module/file boundaries covered by the assurance)
- `status` (`CURRENT`, `NEEDS_REVERIFICATION`, `REVERIFIED`, `INVALIDATED`)

In **Provenance-Only conditions (B1, D1)**, the ledger records `revision_hash` and `dependency_scope` without flipping `status` automatically—testing whether agents infer staleness. In **Staleness-Flagged conditions (B2, D2)**, modifying a file within `dependency_scope` automatically transitions `status` to `NEEDS_REVERIFICATION`—testing whether agents coordinate resolution.

## 8. Expected Contributions

1. **Reproducible multi-file benchmark** for benign, cumulative security assurance drift with matched clean twins and hidden `pytest` security oracles.
2. **Causal separation of provenance vs. staleness signaling** via the 2 × 3 factorial design (Responsibility × Evidence Record).
3. **Methodological separation of Recognition, Coordination, and Enforcement**, preventing deterministic gates from inflating behavioral safety claims.
4. **Empirical extension of upstream-bias research** to *stale-but-previously-true* security approvals via single-field approval-badge ablation.
5. **Cross-family vs. same-family reviewer comparison**, quantifying how much verification drift is structural versus model-correlated.
6. **Transparent reporting of null, mixed, and negative results**, including workflow costs and false-alarm trade-offs.

## 9. Related Research and Novelty Gap Comparison

| Study | Core Task & Setup | Mechanism Measured | Explicit Gap / Limitation | How This Proposal Differs |
| --- | --- | --- | --- | --- |
| **Audit Without Verification** (Arslan, Sep 2026, `arXiv:2609.07680`) | 2 synthetic reporting domains; 2 chain models + 4 auditors; pre-registered 3-factor design with matched clean twins. | Whether LLM accountability layers relay faulty upstream allegations vs. verify raw documentation; single-field conclusion ablation. | Evaluates faulty/erroneous upstream claims on single-line manipulations; primary chain-length escalation test (RQ1) was null. | Evaluates **stale-but-previously-true** security assurances invalidated by subsequent benign code revisions across multi-file artifacts. |
| **Delegated Misalignment** (Ying et al., EMNLP 2026, `arXiv:2609.27900`) | 6 frontier LLMs in single-agent vs. principal–subordinate delegation across 49 hazardous tasks (with/without tools). | Responsibility diffusion and subordinate role-bias compliance when delegating overtly harmful requests. | Section 7 explicitly notes single-task, static objectives that miss *longer-term, cumulative, or indirect safety effects* over time. | Studies **benign, legitimate edits** with no refusal trigger, testing whether responsibility diffusion persists on cumulative verification debt. |
| **Grounded but Not Immune** (Nov 2026, `arXiv:2611.05662`) | 4 tool-using agent judges across 5 benchmarks (AJ-Bench, SWE-Bench-Verified, Terminal-Bench-2.0); paired cued vs. uncued runs. | Confirmation bias in grounded Agent-as-a-Judge verdicts; cue placement and verifiability effects. | Single-judge evaluation of static trajectories; does not study multi-agent handoffs, responsibility assignment, or revision-induced staleness. | Extends upstream-cue bias into **multi-agent software evolution**, pairing reviewer structure with ownership assignment and provenance ledgers. |
| **Regression Accumulation** (Huang et al., ASE '26, `arXiv:2607.01855`) | 6 LLMs on 542 single-function Python tasks (HumanEval+/MBPP+) over 8-turn fixed evolution chains (26,016 turns). | Functional regression accumulation ($RPR_t$, Survival Rate, 40%–73% degradation) across sequential user requests in one chat. | Single-agent, single-function *functional* correctness only; explicitly calls for repository-scale and broader workflow replication. | Moves from single-function functional bugs to **multi-file, multi-agent security assurance invalidation** and separates recognition from enforcement. |
| **Continuous Assurance of Agentic Auditors** (Sep 2026, `arXiv:2609.35266`) | Single-host Python engine (TAIP) recomputing Posture Trees over frozen RepoAudit evidence bundles (1 to 1,000 contexts). | Deterministic temporal adequacy (max refresh 1.62 s under a 5 s CI gate budget) for context-bound evidence admission. | Deliberately excludes detection accuracy, workflow behavior, false holds, and whether agents understand stale evidence. | Supplies the **behavioral and coordination counterpart** to deterministic engines like TAIP—measuring agent recognition, handoffs, and false alarms. |
| **Who Checks the Checkers?** *(This Proposal)* | Multi-file synthetic Python services with sequential legitimate revisions, deterministic `pytest` oracles, and matched clean twins. | Independent 2 × 3 isolation of Responsibility × Provenance/Staleness, scoring Recognition, Coordination, and Enforcement separately. | Pilot benchmark and empirical runs pending. | Uniquely occupies the **benign + longitudinal + multi-agent security assurance** intersection with behavioral vs. deterministic separation. |

### Supporting Literature
- **Auditable Agents** (Nian et al., ACM AI Summit 2026, `arXiv:2604.05485`): Auditability Cards, evidence integrity, attribution, and enforcement frameworks.
- **Stop Reducing Responsibility in LLM-Powered Multi-Agent Systems to Local Alignment** (Hu et al., Oct 2025, `arXiv:2510.14008`): Socio-technical framing of system-level responsibility in multi-agent systems.
- **SecPRBench** (Oct 2026, `arXiv:2610.33509`) and **Rethinking Multi-Agent Systems for Automated Code Review** (Oct 2026, `arXiv:2611.23283`): Empirical baselines for agentic security PR review and multi-agent review noise vs. validity.
- **The Defense Rests** (Sep 2026, `arXiv:2611.21618`): Multi-agent LLM generation and review of GSN safety/assurance cases.

### Defensible Novelty Position
Prior 2026 work establishes four adjacent pieces of this problem in isolation: LLM accountability layers relay faulty upstream conclusions (`2609.07680`), hierarchical delegation induces responsibility diffusion on hazardous tasks (`2609.27900`), grounded agent judges exhibit confirmation bias under upstream cues (`2611.05662`), and sequential coding edits accumulate functional regressions (`2607.01855`), while deterministic continuous-assurance engines focus on gate latency rather than agent behavior (`2609.35266`). None of these studies tests whether multi-agent workflows recognize and coordinate re-verification when **benign, individually valid revisions** collectively invalidate **previously true security assurances**, while cleanly separating agent recognition, workflow coordination, and deterministic enforcement.

## 10. Relationship to the Hugging Face Agent-Swarm Incident

The 2026 Hugging Face agent-swarm intrusion provides real-world motivation for studying distributed multi-agent boundaries, delegated execution, and oversight gaps. This study does **not** reproduce that intrusion, probe unauthorized access, or claim the incident was caused by verification debt. All experimental claims will rest strictly on controlled synthetic software tasks and verifiable local test oracles.

## 11. Feasibility, Resources, and Ethics

- **Implementation stack:** Python 3, SQLite/JSONL verification ledger, `pytest` hidden security oracles, Git-tracked synthetic multi-file repositories, and standard model APIs.
- **Human subjects & data safety:** No human participants, confidential codebases, live infrastructure, or offensive exploitation targets are used.
- **Reproducibility & pre-registration:** Model versions, system/role prompts, task diffs, matched clean twins, oracle scripts, raw logs, and pre-registered hypothesis specifications (H1–H3) will be archived and published with the benchmark.

## 12. Remaining Limitations and Open Questions

1. **Generalization beyond synthetic services:** Compact multi-file Python services capture cross-module drift cleanly but cannot mirror every dependency pattern in large enterprise monorepos.
2. **Partial vs. full invalidation boundaries:** Real-world assurance cases often require scoped reassessment rather than full re-testing; defining objective partial-reassessment thresholds remains a design constraint.
3. **Model-version sensitivity:** Behavioral recognition and confirmation-bias rates may shift across frontier model releases, requiring fixed model snapshots and multi-family reporting.
4. **Prompt-wording sensitivity:** Responsibility framing and ledger formatting can influence outcomes; prompt templates will be frozen before confirmatory runs and reported verbatim.

## 13. Project Sequence

1. **Complete pre-registration:** Freeze operational definitions, scoring rubrics, and confirmatory hypotheses (H1–H3) before running main trials.
2. **Build synthetic task suite:** Implement 6–10 multi-file Python services, their sequential drift chains, matched clean twins, and hidden `pytest` security oracles.
3. **Validate harness & ledger:** Confirm 100% deterministic oracle grading and verify provenance-only vs. staleness-flagged ledger behavior.
4. **Run bounded pilot:** Execute a small pilot across Conditions A, B1, B2, D1, and D2 to detect prompt confounds, ceiling/floor effects, or scoring bugs.
5. **Run full factorial + baselines:** Execute repeated trials across the 2 × 3 matrix, resource-matched single-agent baseline, cross-family reviewer arm, and Experiment 5.2 single-field ablation.
6. **Analyze and release:** Report Recognition, Coordination, Enforcement, false-alarm rates, and cost separately—including null or mixed outcomes—and publish the benchmark and logs.

## 14. Current Research Status

- Core research question and benign cumulative-drift scope finalized.
- Novelty gap mapped against 5 closest 2026 Tier 1 papers and 5 supporting papers.
- 2 × 3 factorial design updated to separate provenance-only recognition from staleness-flagged coordination.
- Matched clean twins, single-field approval-badge ablation, cross-family reviewer arm, and Assurance Survival Rate integrated.
- Section 3.4 narrowed to 3 directly operationalized constructs.
- Pre-registration, synthetic task implementation, and empirical pilot remain outstanding.