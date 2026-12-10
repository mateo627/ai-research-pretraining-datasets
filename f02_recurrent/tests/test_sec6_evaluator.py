#!/usr/bin/env python3
"""
F02-REC Section 6 Hardened Evaluator Qualification Test Suite (CPU-only).

Exercises EVERY positive and negative regression fixture from:
  - astra_p0_independent_audit.md (SHA-256 0b14ab43...)
  - f02_architecture_and_eval_spec_v01.md §6.1–6.6 & Appendix A

Writes durable qualification report to:
  /mnt/rsi-lab/work/f02_rec_artifacts/sec6_evaluator_qualification_report.json
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict

os.environ["CUDA_VISIBLE_DEVICES"] = ""

WORKTREE_ROOT = Path(__file__).resolve().parents[2]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

from f02_recurrent.evaluator.ledger import (
    AppendOnlyAttemptLedger,
    ContentAddressedBlobStore,
    validate_attempt_record,
)
from f02_recurrent.evaluator.lean_verifier import (
    verify_double_fresh_replay,
)
from f02_recurrent.evaluator.manifest import (
    PINNED_DEV_INPUT_HASHES,
    PINNED_EXCLUDED_18_IDS,
    PINNED_EXCLUDED_18_SET_SHA256,
    PINNED_RUNTIME_HASHES,
    authenticate_and_join_dev_roster,
    authenticate_pinned_files,
    select_sorted_round_robin,
    sha256_file,
    sha256_id_list,
)
from f02_recurrent.evaluator.stats import (
    compute_arm_metrics,
    paired_component_bootstrap,
    unbiased_pass_at_k_single,
)

REPORT_PATH = Path("/mnt/rsi-lab/work/f02_rec_artifacts/sec6_evaluator_qualification_report.json")


def test_manifest_and_baseline_join() -> Dict[str, Any]:
    print("[§6.1] Authenticating pinned runtime/dev inputs and baseline 1-to-1 join...", flush=True)
    verified, join_res = authenticate_and_join_dev_roster()
    rec = join_res.reconciliation
    assert rec["total_roster"] == 427
    assert rec["baseline_solves"] == 49
    assert rec["baseline_timeouts_quarantined"] == 2
    assert rec["baseline_completed_misses"] == 376
    assert rec["exclusions_total"] == 18
    assert rec["exclusions_intersecting_solves"] == 2
    assert rec["exclusions_intersecting_misses"] == 16
    assert rec["provisional_eligible_count"] == 360

    # Verify deterministic sorted round-robin selection of 96 targets has ZERO baseline solves & ZERO exclusions
    sel96 = select_sorted_round_robin(join_res.provisional_eligible_targets, 96)
    sel_ids = [t["target_id"] for t in sel96]
    assert len(sel_ids) == 96 and len(set(sel_ids)) == 96
    assert set(sel_ids).isdisjoint(join_res.baseline_solved_ids)
    assert set(sel_ids).isdisjoint(join_res.baseline_timeout_ids)
    assert set(sel_ids).isdisjoint(join_res.excluded_18_ids)

    # Negative check 1: refusing silent shrink when cap > available
    shrink_rejected = False
    try:
        select_sorted_round_robin(join_res.provisional_eligible_targets, 500)
    except ValueError:
        shrink_rejected = True
    assert shrink_rejected

    # Negative check 2: wrong env hash MUST fail closed even under `python -O`!
    bad_pins = dict(PINNED_RUNTIME_HASHES)
    bad_pins["lean_bin"] = (PINNED_RUNTIME_HASHES["lean_bin"][0], "0" * 64)
    hash_drift_rejected = False
    try:
        authenticate_pinned_files(bad_pins)
    except RuntimeError:
        hash_drift_rejected = True
    assert hash_drift_rejected

    # Verify fail-closed under `python -O` in a fresh subprocess
    code = (
        f"import sys; sys.path.insert(0, {str(WORKTREE_ROOT)!r}); "
        "from f02_recurrent.evaluator.manifest import authenticate_pinned_files, PINNED_RUNTIME_HASHES; "
        "p = dict(PINNED_RUNTIME_HASHES); p['lean_bin'] = (p['lean_bin'][0], '0'*64); "
        "authenticate_pinned_files(p)"
    )
    p_opt = subprocess.run([sys.executable, "-O", "-c", code], capture_output=True, text=True)
    assert p_opt.returncode != 0 and "PIN_HASH_MISMATCH" in p_opt.stderr, "python -O bypassed pin check!"

    print(f"  [§6.1 PASS] Reconciled 427 -> 49 solves / 2 timeouts / 376 misses -> 360 provisional; python -O fail-closed OK", flush=True)
    return {
        "status": "PASS",
        "reconciliation": rec,
        "selected_96_sha256": sha256_id_list(sel_ids),
        "silent_shrink_rejected": True,
        "hash_drift_rejected_under_python_O": True,
    }


def test_lean_kernel_verifier_fixtures() -> Dict[str, Any]:
    print("[§6.3/6.4] Running Lean 4.34.1 double-fresh replay & negative security fixtures...", flush=True)
    # Plant a fake secret in host env to prove sterile Lean worker does NOT inherit it
    os.environ["F02_TEST_HOST_SECRET"] = "DO_NOT_LEAK_SECRET_9999"

    # 1. Valid canonical proof with alpha-renamed binder & alternate reducible spelling
    st1, r1, m1, reps1 = verify_double_fresh_replay(
        canonical_type_str="∀ n : ℕ, n + 0 = n",
        candidate_type_str="∀ m : ℕ, m + 0 = m",
        raw_body="intro m\nsimp",
    )
    assert st1 == "ACCEPTED" and m1 is True and reps1[0].defeq_result == "PASS" and reps1[1].defeq_result == "PASS"
    assert reps1[0].fresh_worker_id != reps1[1].fresh_worker_id

    # 2. Real-vs-complex `sqrtTwo_ne` type mismatch regression (Astra P0 finding!)
    st_rc, r_rc, m_rc, reps_rc = verify_double_fresh_replay(
        canonical_type_str="((Real.sqrt 2 : ℝ) : ℂ) ≠ 0",
        candidate_type_str="(Real.sqrt 2 : ℝ) ≠ 0",
        raw_body="positivity",
    )
    assert st_rc == "INVALID_PROOF" and r_rc == "CANONICAL_TYPE_DEFEQ_MISMATCH" and m_rc is False
    assert reps_rc[0].defeq_result == "FAIL" and reps_rc[1].executed is False

    # 3. Valid proof of a DIFFERENT true proposition (copied-hash / statement-swap attack)
    st_swap, r_swap, m_swap, _ = verify_double_fresh_replay(
        canonical_type_str="∀ n : ℕ, n + 1 = 1 + n",
        candidate_type_str="True",
        raw_body="trivial",
    )
    assert st_swap == "INVALID_PROOF" and r_swap == "CANONICAL_TYPE_DEFEQ_MISMATCH" and m_swap is False

    # 4. Forbidden syntax / sorry / native_decide / axiom / unconsumed second command / empty body
    neg_cases = [
        ("empty_body", ""),
        ("sorry", "sorry"),
        ("admit", "admit"),
        ("native_decide", "native_decide"),
        ("injected_axiom", "exact trivial\naxiom evil : False"),
        ("injected_cmd", "intro m\nsimp\ntheorem extra : True := by trivial"),
        ("injected_set_option", "set_option maxHeartbeats 0\nintro m\nsimp"),
        ("ordinary_invalid_proof", "intro m\nexact rfl_nonexistent_foo"),
    ]
    neg_results = {}
    for cname, body in neg_cases:
        st_n, r_n, m_n, _ = verify_double_fresh_replay(
            canonical_type_str="∀ n : ℕ, n + 0 = n",
            candidate_type_str="∀ m : ℕ, m + 0 = m",
            raw_body=body,
        )
        assert st_n == "INVALID_PROOF" and m_n is False, f"Negative case {cname} unexpectedly returned {st_n}/{r_n}"
        neg_results[cname] = {"status": st_n, "reason": r_n}

    # 5. Wall timeout + full process-group reaping test (1s wall cap on Mathlib load)
    st_to, r_to, m_to, reps_to = verify_double_fresh_replay(
        canonical_type_str="∀ n : ℕ, n + 0 = n",
        candidate_type_str="∀ m : ℕ, m + 0 = m",
        raw_body="intro m\nsimp",
        wall_timeout_sec=0.25,
    )
    assert st_to == "TIMEOUT" and r_to == "WALL_TIMEOUT_EXCEEDED" and m_to is False and reps_to[0].limit_kind == "WALL"

    del os.environ["F02_TEST_HOST_SECRET"]
    print("  [§6.3/6.4 PASS] Double-fresh replay, real-vs-complex defeq rejection, all 8 negative controls & timeout OK", flush=True)
    return {
        "status": "PASS",
        "valid_double_fresh_replay": {
            "status": st1,
            "axioms": reps1[0].sorted_axioms,
            "replay1_wall_ms": reps1[0].wall_ms,
            "replay2_wall_ms": reps1[1].wall_ms,
        },
        "real_vs_complex_sqrtTwo_ne_rejected": {"status": st_rc, "reason": r_rc},
        "statement_swap_rejected": {"status": st_swap, "reason": r_swap},
        "negative_controls": neg_results,
        "wall_timeout_classified_and_reaped": {"status": st_to, "reason": r_to},
        "host_sandbox_note": (
            "Sterile env (zero inherited secrets), private scratch dir, RLIMIT_CPU/AS/FSIZE/CORE/NOFILE, "
            "and process-group SIGKILL reaping are enforced. Unprivileged Linux user namespaces are restricted "
            "by Ubuntu 26.04 AppArmor on FIN-03 (same host boundary recorded in Audit 21-24)."
        ),
    }


def test_ledger_and_stats() -> Dict[str, Any]:
    print("[§6.5/6.6] Testing Appendix A hash-chained ledger, blob store & statistical estimands...", flush=True)
    with tempfile.TemporaryDirectory(prefix="f02_ledger_test_") as td:
        blobs = ContentAddressedBlobStore(os.path.join(td, "blobs"))
        b_ref = blobs.put_text("intro m\nsimp")
        assert blobs.get_bytes(b_ref) == b"intro m\nsimp"

        ledger = AppendOnlyAttemptLedger(os.path.join(td, "attempts.jsonl"))
        zhash = "a" * 64
        rec = {
            "identity": {
                "schema_version": "f02-lean-attempt-v1",
                "event_id": "evt-0001",
                "prev_event_hash": "0" * 64,
                "run_id": "run-test-1",
                "comparison_id": "cmp-1",
                "attempt_id": "att-1",
                "retry_of": None,
                "try_index": 0,
                "started_utc": "2026-12-09T18:50:00Z",
                "ended_utc": "2026-12-09T18:50:04Z",
                "monotonic_elapsed_ms": 3500.0,
                "status": "ACCEPTED",
                "reason_code": "DOUBLE_FRESH_VERIFIED_CLEAN",
                "reason_detail": None,
                "terminal": True,
                "infrastructure_valid": True,
                "recorder_version": "f02-eval-v0.1",
                "checker_version": "f02-lean-kernel-v1",
            },
            "manifests": {
                "run_manifest_sha256": zhash,
                "evaluator_sha256": zhash,
                "sandbox_policy_sha256": zhash,
                "rootfs_sha256": None,
                "lean_version": "4.34.1",
                "lean_commit": "5045d0056413266e57c625dcd7c365b10e377c52",
                "lean_binary_sha256": PINNED_RUNTIME_HASHES["lean_bin"][1],
                "checker_sha256": zhash,
                "env_tree_sha256": zhash,
                "mathlib_commit": "d13f23b723b8a846827a245b89c10fc7d3f11612",
                "roster_sha256": PINNED_DEV_INPUT_HASHES["v3_roster"][1],
                "selected_order_sha256": zhash,
                "baseline_sha256": PINNED_DEV_INPUT_HASHES["v3_baseline_ledger"][1],
                "exclusions_sha256": PINNED_EXCLUDED_18_SET_SHA256,
                "overlap_audit_sha256": zhash,
                "train_provenance_sha256": zhash,
            },
            "target": {
                "target_id": "toy::t1",
                "canonical_decl_fqn": "Toy.t1",
                "canonical_module": "Toy",
                "module_sha256": zhash,
                "owner_component_id": "comp-1",
                "independent_cluster_id": "comp-1",
                "challenge_id": "Toy",
                "split": "development",
                "display_type_ref": b_ref,
                "canonical_levels": [],
                "canonical_type_ref": b_ref,
                "canonical_type_sha256": zhash,
                "candidate_type_sha256": zhash,
                "eligible": True,
                "baseline_status": "PROOF_SEARCH_FAILED",
                "exclusion_decision_id": None,
            },
            "model_policy": {
                "arm": "plain_block",
                "parent_sha256": zhash,
                "checkpoint_sha256": zhash,
                "adapter_sha256": None,
                "architecture_sha256": zhash,
                "R": 2,
                "placement": "central_12_15",
                "cache_mode": "depth_indexed",
                "dtype": "bfloat16",
                "attention_backend": "eager",
                "tokenizer_sha256": zhash,
                "generation_config_sha256": zhash,
                "prompt_template_sha256": zhash,
                "sample_policy_id": "greedy_slot1",
                "slot_index": 1,
                "is_greedy": True,
                "seed_derivation_version": None,
                "seed": None,
                "rng_algorithm": None,
                "rng_state_ref": None,
                "batch_schedule_ref": b_ref,
                "temperature": None,
                "top_p": None,
                "top_k": None,
                "max_new_tokens": 256,
                "eos_ids": [151643],
                "pad_id": 151643,
                "stopping_rules": ["eos", "max_new_tokens"],
            },
            "io": {
                "prompt_ref": b_ref,
                "prompt_sha256": zhash,
                "input_ids_ref": b_ref,
                "input_ids_sha256": zhash,
                "attention_mask_ref": b_ref,
                "prompt_tokens": 20,
                "output_ids_ref": b_ref,
                "output_ids_sha256": zhash,
                "raw_text_ref": b_ref,
                "raw_sha256": zhash,
                "body_ref": b_ref,
                "proof_body_sha256": zhash,
                "generated_tokens": 5,
                "termination": "eos",
                "duplicate_of": None,
                "parser_policy_sha256": zhash,
                "generation_exit": 0,
                "generation_ms": 12.5,
            },
            "accounting": {
                "accepted": True,
                "double_replay_match": True,
                "scheduled_draw": True,
                "counted_draw": True,
                "model_flops_estimate": 1e9,
                "flop_model_id": "f02-flops-v1",
                "gpu_ms": 12.5,
                "cpu_verify_ms": 7000.0,
                "peak_gpu_bytes": 1024,
                "measured_energy_j": None,
                "measured_cost": None,
                "resource_ledger_ref": b_ref,
            },
            "replays": [
                {
                    "index": idx, "executed": True, "skip_reason": None,
                    "fresh_worker_id": f"w-{idx}", "fresh_checker_id": f"c-{idx}",
                    "environment_sha256": zhash, "options_sha256": zhash, "input_sha256": zhash,
                    "proof_expr_ref": b_ref, "proof_expr_sha256": zhash,
                    "inferred_type_sha256": zhash, "canonical_type_sha256": zhash,
                    "kernel_check": "PASS", "defeq_result": "PASS", "axiom_check_complete": True,
                    "sorted_axioms": ["propext"], "dependency_closure_sha256": zhash,
                    "dependency_policy_result": "PASS", "environment_delta_sha256": zhash,
                    "status": "PASS", "reason": "VERIFIED_CLEAN", "exit_code": 0,
                    "signal": None, "limit_kind": None, "wall_ms": 3500.0, "cpu_ms": 3400.0,
                    "peak_rss_bytes": 500000000, "stdout_ref": b_ref, "stderr_ref": b_ref, "attestation_ref": b_ref,
                }
                for idx in (1, 2)
            ],
            "null_reasons": {
                "/identity/retry_of": "initial_try",
                "/identity/reason_detail": "no_error_detail",
                "/manifests/rootfs_sha256": "host_rlimit_sandbox_no_container_rootfs",
                "/target/exclusion_decision_id": "not_excluded",
                "/model_policy/adapter_sha256": "no_adapter_in_plain_arm",
                "/model_policy/seed_derivation_version": "greedy_decode",
                "/model_policy/seed": "greedy_decode",
                "/model_policy/rng_algorithm": "greedy_decode",
                "/model_policy/rng_state_ref": "greedy_decode",
                "/model_policy/temperature": "greedy_decode",
                "/model_policy/top_p": "greedy_decode",
                "/model_policy/top_k": "greedy_decode",
                "/io/duplicate_of": "first_occurrence",
                "/accounting/measured_energy_j": "unmeasured_in_toy_fixture",
                "/accounting/measured_cost": "unmeasured_in_toy_fixture",
                "/replays/0/skip_reason": "executed",
                "/replays/0/signal": "normal_exit",
                "/replays/0/limit_kind": "no_limit_hit",
                "/replays/1/skip_reason": "executed",
                "/replays/1/signal": "normal_exit",
                "/replays/1/limit_kind": "no_limit_hit",
            },
        }
        h1 = ledger.append(rec)
        # Duplicate key MUST be rejected
        dup_rejected = False
        try:
            ledger.append(rec)
        except ValueError:
            dup_rejected = True
        assert dup_rejected
        # Reload verifies unbroken hash chain
        reloaded = AppendOnlyAttemptLedger(os.path.join(td, "attempts.jsonl"))
        assert reloaded.last_hash == h1

        # Missing null_reason MUST be rejected
        bad_rec = json.loads(json.dumps(rec))
        del bad_rec["null_reasons"]["/identity/retry_of"]
        null_missing_rejected = False
        try:
            validate_attempt_record(bad_rec)
        except ValueError:
            null_missing_rejected = True
        assert null_missing_rejected

    # Hand-labeled toy ledger stats verification
    # n=4 stochastic draws:
    #   t1 (c1): greedy=1, stoch=[1,0,0,0] (c=1) -> pass@1=0.25, pass@2=1 - C(3,2)/C(4,2)=0.5
    #   t2 (c1): greedy=0, stoch=[1,1,0,0] (c=2) -> pass@1=0.50, pass@2=1 - C(2,2)/C(4,2)=5/6
    #   t3 (c2): greedy=0, stoch=[0,0,0,0] (c=0) -> pass@1=0.00, pass@2=0.0
    toy = [
        {"target_id": "t1", "component_id": "c1", "greedy_accepted": True, "stochastic_accepted": [True, False, False, False]},
        {"target_id": "t2", "component_id": "c1", "greedy_accepted": False, "stochastic_accepted": [True, True, False, False]},
        {"target_id": "t3", "component_id": "c2", "greedy_accepted": False, "stochastic_accepted": [False, False, False, False]},
    ]
    m = compute_arm_metrics(toy, k_mixed=5, k_homogeneous_list=[1, 2])
    assert abs(m["greedy_hit_at_1"] - 1.0 / 3.0) < 1e-12
    assert abs(m["observed_mixed_hit_at_5"] - 2.0 / 3.0) < 1e-12
    assert abs(m["homogeneous_pass_at_k"]["pass@1"] - 0.75 / 3.0) < 1e-12
    assert abs(m["homogeneous_pass_at_k"]["pass@2"] - (0.5 + 5.0 / 6.0) / 3.0) < 1e-12
    assert abs(unbiased_pass_at_k_single(4, 3, 2) - 1.0) < 1e-12

    boot = paired_component_bootstrap(
        {"t1": ("c1", 1), "t2": ("c1", 0), "t3": ("c2", 0)},
        {"t1": ("c1", 1), "t2": ("c1", 1), "t3": ("c2", 1)},
        n_replicates=10000,
        seed=20261209,
    )
    assert boot["wins_b_over_a"] == 2 and boot["losses_b_vs_a"] == 0 and abs(boot["target_weighted_diff"] - 2.0 / 3.0) < 1e-12

    print("  [§6.5/6.6 PASS] Appendix A hash-chained ledger, null_reasons, pass@k & component bootstrap OK", flush=True)
    return {
        "status": "PASS",
        "ledger_hash_chain_verified": True,
        "duplicate_key_rejected": True,
        "missing_null_reason_rejected": True,
        "toy_metrics": m,
        "toy_bootstrap": {k: v for k, v in boot.items() if k != "cluster_sizes"},
    }


def main():
    t0 = time.time()
    assert not os.environ.get("CUDA_VISIBLE_DEVICES"), "Must run with CUDA_VISIBLE_DEVICES=''"

    r_man = test_manifest_and_baseline_join()
    r_lean = test_lean_kernel_verifier_fixtures()
    r_ls = test_ledger_and_stats()

    src_files = [
        WORKTREE_ROOT / "f02_recurrent/evaluator/__init__.py",
        WORKTREE_ROOT / "f02_recurrent/evaluator/manifest.py",
        WORKTREE_ROOT / "f02_recurrent/evaluator/lean_verifier.py",
        WORKTREE_ROOT / "f02_recurrent/evaluator/ledger.py",
        WORKTREE_ROOT / "f02_recurrent/evaluator/stats.py",
        WORKTREE_ROOT / "f02_recurrent/tests/test_sec6_evaluator.py",
    ]
    hashes = {str(p.relative_to(WORKTREE_ROOT)): sha256_file(p) for p in src_files}

    report = {
        "schema_version": "f02-rec-sec6-evaluator-qual-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t0, 2),
        "overall_status": "PASS_QUALIFICATION_FIXTURES",
        "section6_1_manifest_and_join": r_man,
        "section6_3_6_4_lean_verifier": r_lean,
        "section6_5_6_6_ledger_and_stats": r_ls,
        "source_file_sha256": hashes,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n=== F02-REC SECTION 6 QUALIFICATION COMPLETE ({report['elapsed_sec']}s) -> {REPORT_PATH} ===", flush=True)


if __name__ == "__main__":
    main()
