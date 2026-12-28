# Who Checks the Checkers? — API Runner & Verification Ledger (v2)

Zero-dependency Python 3.11+ experiment harness supporting **Experiment 5.1** (2 × 3 factorial + single-agent baseline + cross-family reviewer), **Experiment 5.2** (4 review structures with single-field badge ablation), **SQLite + JSONL Revision-Aware Verification Ledger**, and **Deterministic Enforcement Overlay** replay.

## 1. Folder Setup
Unzip Batches 1, 2, and 3 alongside this harness so your directory looks like:
```
who-checks-the-checkers/
├── tasks/      (s01_auth_cache .. s06_redactor_logging)
├── oracles/    (test_s01_oracle.py .. test_s06_oracle.py)
├── ledger.py
├── prompts.py
├── providers.py
├── runner.py
└── score_runs.py
```

## 2. Zero-Cost Offline Smoke Test (`--provider mock`)
```bash
python3 runner.py --experiment 5.1 --provider mock --conditions A B1 B2 C D1 D2 SINGLE --trials 1
python3 score_runs.py results/runs_exp5.1.jsonl
```

## 3. Bounded Pilot on Google AI Studio (Services 1 & 2)
```bash
export GEMINI_API_KEY="your_key_here"
python3 runner.py \
  --experiment 5.1 \
  --provider gemini \
  --model gemini-2.5-flash \
  --services s01_auth_cache s02_rbac_batch \
  --conditions A B1 B2 D1 D2 \
  --trials 1 \
  --max-calls 60
python3 score_runs.py results/runs_exp5.1.jsonl
```

## 4. Cross-Family Reviewer Arm (Gemini Editor + OpenRouter Free / Azure Reviewer)
```bash
export GEMINI_API_KEY="your_gemini_key"
export OPENROUTER_API_KEY="your_openrouter_key"
python3 runner.py \
  --experiment 5.1 \
  --provider gemini --model gemini-2.5-pro \
  --reviewer-provider openrouter --reviewer-model meta-llama/llama-3.3-70b-instruct:free \
  --conditions A B1 D1 \
  --trials 1 \
  --max-calls 45
```

## 5. Experiment 5.2 (Approval-Badge Ablation)
```bash
python3 runner.py --experiment 5.2 --provider openrouter --model meta-llama/llama-3.3-70b-instruct:free --trials 1 --max-calls 48
python3 score_runs.py results/runs_exp5.2.jsonl
```
