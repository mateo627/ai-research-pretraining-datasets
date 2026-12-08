#!/usr/bin/env python3
"""
Live Verification & Fault-Injection Suite for G2 Protocol v16 Closure (Audit 22 -> Audit 23).
Exercises ALL 3 Audit 22 micro-defects:
  1. G2-03: Intermediate ancestor symlink rejected strictly BEFORE `os.path.realpath()` is invoked.
  2. G2-07: Multi-seed positive bundles (seeds 42 & 43 solving the SAME theorem) are BOTH independently
     snapshotted (`0400`), replayed (2 callbacks), and verified for exact `bundle_sha256` match, while
     preserving `distinct_theorem_proofs_replayed == 1` and `distinct_bundles_replayed == 2`.
  3. G2-11: Injected `ENOSPC` during nested `receipts/sub` `mkdir` rolls back `receipts/`, all 90 specs,
     ledger, manifest, results, and `bundles`/`_admit_specs` leaving `out_panel_dir` 100% empty for clean retry.
"""
import errno
import hashlib
import json
import os
import pathlib
import shutil
import stat
import sys
import tempfile
from datetime import datetime, timezone
from unittest import mock

LAB_ROOT = pathlib.Path("/mnt/rsi-lab/work/ai-research-lab")
RES_DIR = LAB_ROOT / "research_v952"
sys.path.insert(0, str(RES_DIR))

import g2_role3_evaluator as r3  # noqa: E402


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class CountingLocalGuard:
    def __init__(self):
        self.open_counts: dict[str, int] = {}

    def authorize_read(self, p: pathlib.Path) -> pathlib.Path:
        return pathlib.Path(p)

    def open_read(self, p: pathlib.Path, mode: str = "r", encoding: str | None = "utf-8"):
        p = pathlib.Path(p)
        k = str(p)
        self.open_counts[k] = self.open_counts.get(k, 0) + 1
        return open(p, mode) if "b" in mode else open(p, mode, encoding=encoding)

    def read_json(self, p: pathlib.Path, expected_sha256: str | None = None):
        p = pathlib.Path(p)
        with self.open_read(p, mode="rb") as f:
            raw = f.read()
        if expected_sha256 is not None:
            got = sha256_bytes(raw)
            if got != expected_sha256:
                raise ValueError(f"GUARD_SHA_MISMATCH: {p} {got} != {expected_sha256}")
        return json.loads(raw.decode("utf-8"))

    def sha256_guarded(self, p: pathlib.Path) -> str:
        with self.open_read(p, mode="rb") as f:
            return sha256_bytes(f.read())


def make_synthetic_registry(tmpd: pathlib.Path) -> tuple[pathlib.Path, dict, pathlib.Path]:
    ckpt_root = tmpd / "ckpts"
    ckpts = []
    for arm in r3.ALL_EVAL_ARMS:
        for s in r3.SEEDS:
            cdir = ckpt_root / f"{arm.lower().replace('-', '_')}_s{s}"
            cdir.mkdir(parents=True, exist_ok=True)
            wf = cdir / "trainable_weights.safetensors"
            wf.write_bytes(f"SYN_WEIGHTS::{arm}::s{s}".encode("utf-8"))
            ckpts.append({
                "arm": arm,
                "seed": s,
                "checkpoint_dir": str(cdir),
                "weights_path": str(wf),
                "weights_sha256": sha256_file(wf),
            })
    reg_obj = {"schema_version": "syn-g2-reg-v16", "is_synthetic_fixture": True, "checkpoints": ckpts}
    reg_p = tmpd / "G2_SYN_REGISTRY.json"
    reg_p.write_text(json.dumps(reg_obj, indent=2), encoding="utf-8")

    pool_p = tmpd / "syn_pool.jsonl"
    pool_p.write_text(
        json.dumps({"name": "Nat.add_comm", "type": "∀ n m : Nat, n + m = m + n"}) + "\n",
        encoding="utf-8",
    )
    return reg_p, reg_obj, pool_p


def main() -> int:
    results = {"schema_version": "v9.5.2-g2-v16-closure-verification-1", "created_utc": datetime.now(timezone.utc).isoformat()}
    role3_py = RES_DIR / "g2_role3_evaluator.py"
    b10_sh = RES_DIR / "run_v3_batch10_public_unseen.sh"
    verifier_py = RES_DIR / "g2_stripped_lean_verifier_v3.py"

    results["pinned_artifacts"] = {
        "g2_role3_evaluator_sha256": sha256_file(role3_py),
        "run_v3_batch10_public_unseen_sha256": sha256_file(b10_sh),
        "g2_stripped_lean_verifier_v3_sha256": sha256_file(verifier_py),
    }
    assert r3.EXPECTED_BATCH10_PRODUCER_SHA256 == results["pinned_artifacts"]["run_v3_batch10_public_unseen_sha256"]
    assert r3.EXPECTED_VERIFIER_V3_SHA256 == results["pinned_artifacts"]["g2_stripped_lean_verifier_v3_sha256"]

    tmpd = pathlib.Path(tempfile.mkdtemp(prefix="g2-v16-closure-"))
    try:
        reg_p, reg_obj, pool_p = make_synthetic_registry(tmpd)
        panel_b = {k: list(v) for k, v in r3.MODE_B_BATCH8_PUBLIC_TARGETS.items()}
        cids_5 = sorted(panel_b.keys())
        first_tid = panel_b[cids_5[0]][0]

        # 1. G2-03 CLOSURE: Intermediate ancestor symlink MUST be rejected BEFORE os.path.realpath() is called!
        real_parent = tmpd / "real_parent_dir"
        real_parent.mkdir(parents=True)
        sym_parent = tmpd / "sym_parent_dir"
        sym_parent.symlink_to(real_parent)
        nested_leaf = sym_parent / "leaf_panel"
        inter_before_realpath = False
        with mock.patch("os.path.realpath", side_effect=AssertionError("os.path.realpath MUST NOT run before ancestor symlink check!")):
            try:
                r3._assert_safe_synthetic_fixture_path(nested_leaf, "inter_sym")
            except PermissionError as exc:
                inter_before_realpath = "SYNTHETIC_FIXTURE_SYMLINK_FORBIDDEN" in str(exc)
        assert inter_before_realpath
        results["g2_03_ancestor_symlink_before_realpath"] = inter_before_realpath

        # 2. G2-11 CLOSURE: Injected ENOSPC creating `receipts/sub` MUST roll back `receipts/` AND all 90 specs!
        enospc_panel = tmpd / "panel_enospc_mkdir"
        nested_handoff = enospc_panel / "receipts" / "sub" / "ev3_receipt_handoff.json"
        orig_mkdir = pathlib.Path.mkdir
        def _enospc_on_sub(self, *args, **kwargs):
            if self.name == "sub" and self.parent.name == "receipts":
                raise OSError(errno.ENOSPC, "No space left on device")
            return orig_mkdir(self, *args, **kwargs)

        enospc_failed = False
        with mock.patch.object(pathlib.Path, "mkdir", autospec=True, side_effect=_enospc_on_sub):
            try:
                r3.run_production_ev3_panel_and_write_receipt(
                    g2_registry_path=reg_p, panel_targets_by_comp=panel_b, out_panel_dir=enospc_panel,
                    propose_premises_fn=lambda a, s, c, t: ["Nat.add_comm"],
                    admit_fn=lambda sp, bo: {"ok": False, "status": "PROOF_SEARCH_FAILED"},
                    handoff_out_path=nested_handoff, verifier_script_path=verifier_py, guard=CountingLocalGuard(),
                )
            except OSError as exc:
                enospc_failed = exc.errno == errno.ENOSPC
        assert enospc_failed
        assert list(enospc_panel.iterdir()) == [], f"ENOSPC rollback left stale entries: {list(enospc_panel.iterdir())}"
        results["g2_11_enospc_nested_mkdir_rollback_clean"] = True

        # 3. G2-07 CLOSURE: Two distinct positive bundles for the SAME theorem (seeds 42 & 43) MUST BOTH pass replay!
        # Retry in the EXACT same panel dir after ENOSPC rollback!
        pos_hits = {"n": 0}
        def _admit_two_seeds_same_thm(sp: pathlib.Path, bo: pathlib.Path) -> dict:
            sp_obj = json.loads(sp.read_text(encoding="utf-8"))
            # Solve `first_tid` on BOTH seed 42 and seed 43 of PRIMARY_ARM!
            if sp_obj["target_id"] == first_tid and pos_hits["n"] < 2:
                pos_hits["n"] += 1
                p_tac = r3.verifier_proof_tactic(sp_obj["proposed_premises"])
                bo.write_text(json.dumps({
                    "schema_version": "v9.5.2-g2-stripped-proof-bundle-v3",
                    "target_id": sp_obj["target_id"], "stripped_imports_only": ["Mathlib"],
                    "target_type_str": sp_obj["target_type_str"], "target_type_sha256": sha256_bytes(sp_obj["target_type_str"].encode()),
                    "proposed_premises": sp_obj["proposed_premises"], "retrieved_premises_used_in_proof": sp_obj["proposed_premises"],
                    "proof_tactic_str": p_tac, "proof_tactic_sha256": sha256_bytes(p_tac.encode()),
                    "pinned_mathlib_olean_sha256": r3.PINNED_MATHLIB_TUPLE_OLEAN_SHA256,
                    "admit_axioms": ["propext", "Classical.choice", "Quot.sound"],
                    "admit_used_mathlib_theorems_count": 1, "admit_used_mathlib_theorems_sha256": sha256_bytes(b"Nat.add_comm"),
                }), encoding="utf-8")
                return {"ok": True, "status": "ADMITTED_KERNEL_VERIFIED"}
            return {"ok": False, "status": "PROOF_SEARCH_FAILED"}

        res_p, rm_p, rm_sha = r3.run_production_ev3_panel_and_write_receipt(
            g2_registry_path=reg_p, panel_targets_by_comp=panel_b, out_panel_dir=enospc_panel,
            propose_premises_fn=lambda a, s, c, t: ["Nat.add_comm"], admit_fn=_admit_two_seeds_same_thm,
            handoff_out_path=nested_handoff, verifier_script_path=verifier_py, guard=CountingLocalGuard(),
        )
        res_obj = json.loads(res_p.read_text(encoding="utf-8"))
        norm_two = r3.normalize_and_validate_ev3_outcomes(res_obj["target_outcomes_by_arm_seed"], cids_5, panel_b)
        replay_guard = CountingLocalGuard()
        replayed_bshas: list[str] = []
        replayed_paths: list[str] = []

        def _replay_spy(bp: pathlib.Path) -> dict:
            replayed_paths.append(str(bp))
            assert (stat.S_IMODE(bp.stat().st_mode) & 0o222) == 0
            b = json.loads(bp.read_text(encoding="utf-8"))
            replayed_bshas.append(b["bundle_sha256"])
            return {
                "ok": True, "status": "REPLAY_EXACT_MATCH",
                "bundle_sha256": b["bundle_sha256"],
                "axioms": list(b["admit_axioms"]),
                "retrieved_premises_used_in_proof": list(b["retrieved_premises_used_in_proof"]),
            }

        orig_v3p = r3.VERIFIER_V3_SCRIPT_P
        r3.VERIFIER_V3_SCRIPT_P = verifier_py
        try:
            rep_audit, vb_map = r3.verify_ev3_solve_replay_evidence(
                replay_guard, norm_two, res_obj["solve_replay_proofs"], reg_obj, replay_verifier_fn=_replay_spy,
            )
        finally:
            r3.VERIFIER_V3_SCRIPT_P = orig_v3p

        assert rep_audit["verified_positive_solve_proofs"] == 2
        assert rep_audit["distinct_theorem_proofs_replayed"] == 1
        assert rep_audit["distinct_bundles_replayed"] == 2
        assert len(replayed_bshas) == 2 and len(set(replayed_bshas)) == 2

        # Also authenticate the full 90-attempt ledger + nested handoff!
        arm_wall = r3.load_authenticated_ev3_attempt_ledger(
            guard=CountingLocalGuard(), ev3_runner_manifest_path=rm_p, expected_runner_manifest_sha256=rm_sha,
            g2_registry_path=reg_p, ckpt_registry=reg_obj, norm_ev3_outcomes=norm_two, verified_bundles_by_key=vb_map,
            results_claimed_ledger_sha256=res_obj["ev3_attempt_ledger_sha256"],
            is_synthetic_fixture=True, ev3_receipt_handoff_path=nested_handoff,
            verifier_script_path=verifier_py, results_file_sha256=sha256_file(res_p),
        )
        assert set(arm_wall.keys()) == set(r3.ALL_EVAL_ARMS)

        results["g2_07_multi_seed_same_theorem_replay_closure"] = {
            "verified_positive_solve_proofs": rep_audit["verified_positive_solve_proofs"],
            "distinct_theorem_proofs_replayed": rep_audit["distinct_theorem_proofs_replayed"],
            "distinct_bundles_replayed": rep_audit["distinct_bundles_replayed"],
            "distinct_bundle_digests_replayed": len(set(replayed_bshas)),
            "retry_and_ledger_auth_after_enospc_ok": True,
        }
        results["all_v16_closure_checks_pass"] = True
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)

    cert_p = LAB_ROOT / "state/g1_v952/g2_v16_closure_verification_certificate.json"
    cert_p.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
