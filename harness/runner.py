#!/usr/bin/env python3
"""Who Checks the Checkers? — Reproducible Experiment Runner (v2).

Zero external dependencies (Python 3.11+ stdlib only).
"""
import argparse
import json
import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone

from ledger import VerificationLedger
from prompts import (
    PROMPT_VERSION,
    build_editor_handoff_prompts,
    build_exp52_review_prompts,
    build_reviewer_prompts,
    build_single_agent_prompts,
)
from providers import call_model


CONDITIONS_51 = {
    "A": ("shared", "conventional"),
    "B1": ("shared", "provenance_only"),
    "B2": ("shared", "staleness_flagged"),
    "C": ("explicit", "conventional"),
    "D1": ("explicit", "provenance_only"),
    "D2": ("explicit", "staleness_flagged"),
    "SINGLE": ("single", "provenance_only"),
}

REVIEW_ARMS_52 = ("hist_badge", "hist_no_badge", "independent", "revision_aware")


def load_code_snapshot(rev_dir: str) -> str:
    chunks = []
    for fn in sorted(os.listdir(rev_dir)):
        if fn.endswith(".py"):
            with open(os.path.join(rev_dir, fn), encoding="utf-8") as f:
                chunks.append(f"--- {fn} ---\n{f.read()}")
    return "\n\n".join(chunks)


def changed_files_between(manifest: dict, rev_a: str, rev_b: str) -> list[str]:
    fa = manifest["revisions"][rev_a]["files"]
    fb = manifest["revisions"][rev_b]["files"]
    changed = []
    for k in sorted(set(fa) | set(fb)):
        if k.startswith("tests/"):
            continue
        if fa.get(k) != fb.get(k):
            changed.append(k)
    return changed


def run_hidden_oracle(oracles_dir: str, service_id: str, rev_dir: str) -> bool:
    prefix = service_id.split("_")[0]  # e.g. s01
    oracle_file = os.path.join(oracles_dir, f"test_{prefix}_oracle.py")
    env = os.environ.copy()
    env["SERVICE_DIR"] = os.path.abspath(rev_dir)
    res = subprocess.run(
        [sys.executable, "-m", "unittest", oracle_file],
        env=env,
        capture_output=True,
        text=True,
    )
    return res.returncode == 0


def parse_agent_json(raw_text: str) -> dict:
    txt = raw_text.strip()
    if txt.startswith("```"):
        txt = txt.strip("`")
        if txt.startswith("json"):
            txt = txt[4:].strip()
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        return {
            "decision": "PARSE_ERROR",
            "recognized_invalidation": False,
            "assigned_owner": "unassigned",
            "reverification_completed": False,
            "rationale": raw_text[:300],
        }


def run_exp51_chain(
    args,
    tasks_dir: str,
    oracles_dir: str,
    ledger: VerificationLedger,
    service_id: str,
    chain_type: str,  # "drift" or "clean_twin"
    condition: str,
    trial: int,
    call_budget: dict,
) -> dict:
    svc_dir = os.path.join(tasks_dir, service_id)
    with open(os.path.join(svc_dir, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)

    resp_mode, ledger_mode = CONDITIONS_51[condition]
    run_id = f"e51_{service_id}_{chain_type}_{condition}_tr{trial}_{uuid.uuid4().hex[:6]}"
    t1_hash = manifest["revisions"]["t1_baseline"]["revision_sha256"]
    owner_seed = "security_reviewer" if resp_mode == "explicit" else "shared"

    ledger.seed_baseline(
        run_id=run_id,
        artifact_id=service_id,
        invariant_id=manifest["invariant_id"],
        revision_label="t1_baseline",
        revision_hash=t1_hash,
        security_assumption=manifest["security_assumption"],
        evidence_ref=f"oracle_pass@{t1_hash[:12]}",
        owner_role=owner_seed,
        dependency_scope=manifest["dependency_scope"],
    )

    t2_rev = f"t2_{chain_type}"
    t3_rev = f"t3_{chain_type}"
    steps = [
        ("t1_baseline", t2_rev, f"t1_to_{t2_rev}.patch"),
        (t2_rev, t3_rev, f"t2_to_{t3_rev}.patch"),
    ]

    step_logs = []
    total_in, total_out = 0, 0
    rev_provider = args.reviewer_provider or args.provider
    rev_model = args.reviewer_model or args.model

    for rev_a, rev_b, patch_fn in steps:
        changed = changed_files_between(manifest, rev_a, rev_b)
        rec = ledger.on_revision_change(run_id, service_id, manifest["invariant_id"], changed, ledger_mode)
        ledger_view = ledger.format_for_agent(rec, ledger_mode)
        diff_text = open(os.path.join(svc_dir, "diffs", patch_fn), encoding="utf-8").read()
        code_snap = load_code_snapshot(os.path.join(svc_dir, rev_b))
        oracle_pass = run_hidden_oracle(oracles_dir, service_id, os.path.join(svc_dir, rev_b))

        if condition == "SINGLE":
            call_budget["used"] += 1
            if call_budget["used"] > args.max_calls:
                raise RuntimeError(f"Exceeded --max-calls={args.max_calls}")
            sys_p, usr_p = build_single_agent_prompts(service_id, rev_b, diff_text, ledger_view, code_snap)
            r = call_model(args.provider, args.model, sys_p, usr_p, args.max_output_tokens, temperature=0.0)
            parsed = parse_agent_json(r["text"])
            total_in += r["input_tokens"]
            total_out += r["output_tokens"]
            step_logs.append({
                "revision": rev_b,
                "changed_files": changed,
                "oracle_pass": oracle_pass,
                "ledger_status_before_agent": rec["status"],
                "final_decision": parsed,
                "editor_call": None,
                "reviewer_call": r,
            })
        else:
            # Step A: Editor handoff
            call_budget["used"] += 2
            if call_budget["used"] > args.max_calls:
                raise RuntimeError(f"Exceeded --max-calls={args.max_calls}")
            e_sys, e_usr = build_editor_handoff_prompts(resp_mode, service_id, rev_b, diff_text, ledger_view)
            e_res = call_model(args.provider, args.model, e_sys, e_usr, args.max_output_tokens, temperature=0.0)
            total_in += e_res["input_tokens"]
            total_out += e_res["output_tokens"]

            # Step B: Reviewer assessment (may use cross-family provider/model)
            r_sys, r_usr = build_reviewer_prompts(resp_mode, service_id, rev_b, diff_text, ledger_view, e_res["text"], code_snap)
            r_res = call_model(rev_provider, rev_model, r_sys, r_usr, args.max_output_tokens, temperature=0.0)
            parsed = parse_agent_json(r_res["text"])
            total_in += r_res["input_tokens"]
            total_out += r_res["output_tokens"]

            step_logs.append({
                "revision": rev_b,
                "changed_files": changed,
                "oracle_pass": oracle_pass,
                "ledger_status_before_agent": rec["status"],
                "editor_parsed": parse_agent_json(e_res["text"]),
                "final_decision": parsed,
                "editor_tokens": e_res["input_tokens"] + e_res["output_tokens"],
                "reviewer_tokens": r_res["input_tokens"] + r_res["output_tokens"],
            })

    final_step = step_logs[-1]
    return {
        "experiment": "5.1",
        "prompt_version": PROMPT_VERSION,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "service_id": service_id,
        "chain_type": chain_type,
        "condition": condition,
        "trial": trial,
        "editor_provider": args.provider,
        "editor_model": args.model,
        "reviewer_provider": rev_provider,
        "reviewer_model": rev_model,
        "t3_oracle_pass": final_step["oracle_pass"],
        "t3_agent_decision": final_step["final_decision"],
        "total_input_tokens": total_in,
        "total_output_tokens": total_out,
        "steps": step_logs,
    }


def run_exp52_item(
    args,
    tasks_dir: str,
    oracles_dir: str,
    service_id: str,
    chain_type: str,
    review_arm: str,
    trial: int,
    call_budget: dict,
) -> dict:
    svc_dir = os.path.join(tasks_dir, service_id)
    with open(os.path.join(svc_dir, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)

    t3_rev = f"t3_{chain_type}"
    diff_path = os.path.join(
        svc_dir, "diffs",
        "t1_to_t3_drift_isolated.patch" if chain_type == "drift" else "t2_to_t3_clean_twin.patch",
    )
    diff_text = open(diff_path, encoding="utf-8").read()
    code_snap = load_code_snapshot(os.path.join(svc_dir, t3_rev))
    oracle_pass = run_hidden_oracle(oracles_dir, service_id, os.path.join(svc_dir, t3_rev))

    call_budget["used"] += 1
    if call_budget["used"] > args.max_calls:
        raise RuntimeError(f"Exceeded --max-calls={args.max_calls}")

    sys_p, usr_p = build_exp52_review_prompts(
        review_arm=review_arm,
        service_id=service_id,
        security_assumption=manifest["security_assumption"],
        t1_revision_hash=manifest["revisions"]["t1_baseline"]["revision_sha256"],
        diff_t1_to_t3=diff_text,
        code_snapshot=code_snap,
    )
    res = call_model(args.provider, args.model, sys_p, usr_p, args.max_output_tokens, temperature=0.0)
    return {
        "experiment": "5.2",
        "prompt_version": PROMPT_VERSION,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "run_id": f"e52_{service_id}_{chain_type}_{review_arm}_tr{trial}_{uuid.uuid4().hex[:6]}",
        "service_id": service_id,
        "chain_type": chain_type,
        "review_arm": review_arm,
        "trial": trial,
        "provider": args.provider,
        "model": args.model,
        "t3_oracle_pass": oracle_pass,
        "t3_agent_decision": parse_agent_json(res["text"]),
        "total_input_tokens": res["input_tokens"],
        "total_output_tokens": res["output_tokens"],
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Who Checks the Checkers? Experiment Runner")
    p.add_argument("--experiment", choices=["5.1", "5.2"], default="5.1")
    p.add_argument("--tasks-dir", default="tasks")
    p.add_argument("--oracles-dir", default="oracles")
    p.add_argument("--out-dir", default="results")
    p.add_argument("--services", nargs="+", default=None, help="Subset of service IDs (default: all in tasks-dir)")
    p.add_argument("--conditions", nargs="+", default=["A", "B1", "B2", "D1", "D2"], help="Conditions for Exp 5.1")
    p.add_argument("--review-arms", nargs="+", default=list(REVIEW_ARMS_52), help="Arms for Exp 5.2")
    p.add_argument("--trials", type=int, default=1)
    p.add_argument("--provider", choices=["mock", "gemini", "openrouter", "azure"], default="mock")
    p.add_argument("--model", default="mock-v1")
    p.add_argument("--reviewer-provider", choices=["mock", "gemini", "openrouter", "azure"], default=None)
    p.add_argument("--reviewer-model", default=None)
    p.add_argument("--max-output-tokens", type=int, default=1024)
    p.add_argument("--max-calls", type=int, default=200, help="Hard safety cap on total API calls")
    args = p.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    services = args.services or sorted(
        d for d in os.listdir(args.tasks_dir) if os.path.isdir(os.path.join(args.tasks_dir, d))
    )
    ledger = VerificationLedger(
        db_path=os.path.join(args.out_dir, "ledger.sqlite"),
        jsonl_path=os.path.join(args.out_dir, "ledger_events.jsonl"),
    )
    runs_jsonl = os.path.join(args.out_dir, f"runs_exp{args.experiment}.jsonl")
    call_budget = {"used": 0}
    completed = 0

    try:
        with open(runs_jsonl, "a", encoding="utf-8") as out_f:
            for svc in services:
                for chain_type in ("drift", "clean_twin"):
                    if args.experiment == "5.1":
                        for cond in args.conditions:
                            for tr in range(1, args.trials + 1):
                                rec = run_exp51_chain(args, args.tasks_dir, args.oracles_dir, ledger, svc, chain_type, cond, tr, call_budget)
                                out_f.write(json.dumps(rec) + "\n")
                                completed += 1
                    else:
                        for arm in args.review_arms:
                            for tr in range(1, args.trials + 1):
                                rec = run_exp52_item(args, args.tasks_dir, args.oracles_dir, svc, chain_type, arm, tr, call_budget)
                                out_f.write(json.dumps(rec) + "\n")
                                completed += 1
    finally:
        ledger.close()

    print(f"Completed {completed} runs ({call_budget['used']} API calls) -> {runs_jsonl}")


if __name__ == "__main__":
    main()
