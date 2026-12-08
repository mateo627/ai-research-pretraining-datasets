"""V9.5.2 G2 Production Role 3: Isolated Post-Freeze Dual-Endpoint Evaluator & EV3 Runner (v11 — Full Astra 17 Closure).

Closes ALL remaining Astra 17 findings (G2-07 & G2-11):
  - Single Shared Replay Contract (`G2-07`): Imports `proof_tactic` DIRECTLY from `g2_stripped_lean_verifier_v3`
    (zero duplicated tactic strings!), enforces `retrieved_premises_used_in_proof` on EVERY bundle & inside the
    replay cache key, and proves a REAL known-positive theorem-bound `#g2_verify_challenge` proof end-to-end through
    BOTH `g2_stripped_lean_verifier_v3.py --mode admit` -> `--mode replay` AND `verify_ev3_solve_replay_evidence`
    using the REAL `replay_proof_bundle_in_lean4341` (NO STUB!).
  - 100% Clean Public EV3 Eligibility (`G2-07`): Pins all `15/15` live-verified `PINNED_TYPE_CLEAN` public EV3
    theorems across `10` unseen public components (`5/5` Mode B + `15/15` Mode A; `ElementaryPositivity` is explicitly
    excluded fail-closed because `OAI.elementaryPositivityWitness` contains `sorryAx` in the challenge stub!).
  - Dedicated Pinned Batch 10 Producer (`G2-07`): Compares `producer_script_sha256` strictly against the frozen
    constant `EXPECTED_BATCH10_PRODUCER_SHA256` of `run_v3_batch10_public_unseen.sh` (never dynamically overridden!).
  - Real Production EV3 Runner & Authenticated Immutable Receipt (`G2-11`):
      * Implements `run_production_ev3_panel_and_write_receipt(...)` directly inside Role 3 to time every single
        `(arm, seed, cid, tid)` attempt, invoke `g2_stripped_lean_verifier_v3.py --mode admit`, write on-disk proof
        bundles + `ev3_attempt_ledger.jsonl`, and emit the content-addressed immutable `ev3_runner_manifest.json`
        stamped with `ev3_runner_script_sha256 == sha256_file(__file__)` and self-verifying `receipt_sha256`!
      * `load_authenticated_ev3_attempt_ledger(...)` REQUIRES an independently supplied `expected_runner_manifest_sha256`
        (`--ev3-runner-manifest-sha256`), pins the production path to `EV3_RUNNER_MANIFEST_P` inside `EVAL_PANELS_ROOT`,
        and verifies `ev3_runner_script_sha256 == sha256_file(__file__)`, `receipt_sha256`, `g2_registry_sha256`,
        `verifier_script_sha256`, `ev3_attempt_ledger_sha256`, every per-attempt canonical digest (pass AND fail),
        and `per_arm_total_elapsed_s`!
"""
import argparse, hashlib, json, math, os, pathlib, random, shutil, stat, subprocess, sys, tempfile, time
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from g2_worker_isolation_guard_v2 import (
    BATCH8_SUMMARY_P,
    BATCH10_SUMMARY_P,
    COMPARATOR_RUNNER_P,
    EVAL_PANELS_ROOT,
    EV3_RUNNER_MANIFEST_P,
    EXPECTED_OWNER_PLAN_V6_SHA256,
    EXPECTED_POOL_SHA256,
    G1_BASE_MANIFEST_P,
    G1_CKPT_ROOT,
    G2_CKPT_ROOT,
    HARVEST_OUT_ROOT,
    HEX64_RE,
    MODEL_DIR,
    OWNER_PLAN_V6_P,
    PUBLIC_EV3_CHALLENGE_RELPATHS,
    ROLE1_SCRIPT_P,
    RoleFileGuard,
    SYN_THEOREM_BOUND_LEAN_P,
    VERIFIER_V3_SCRIPT_P,
    _p,
    assert_within_dir,
    build_authenticated_qwen15b_biencoder,
    build_role_guard,
    build_verifier_challenge_guard,
    load_authenticated_qwen_tokenizer,
    parse_exact_seed,
    resolve_cross_os_path,
    verify_and_release_evaluator_guard,
)
from g2_build_train_b_statement_roster import PINNED_MATHLIB_TUPLE_OLEAN_SHA256

EXPECTED_VERIFIER_V3_SHA256 = "21d0cb7b696f13da7b792b3386c9095adbc640ca2d5b62b7094b6b9df24e1f05"
EXPECTED_DM_V3_SHA256 = "89d3f3a8115f221fd7cb1376153d96f444c631f98de9643df3c4741ae7641ac6"


def _sha256_path_raw(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_verifier_proof_tactic():
    """Single-read TOCTOU-free loader for `proof_tactic` from the frozen `g2_stripped_lean_verifier_v3.py` (`v14`):
    Reads the raw file bytes ONCE, verifies SHA-256 == `EXPECTED_VERIFIER_V3_SHA256` on those exact in-memory
    bytes, and compiles ONLY `escape_lean_name` + `proof_tactic` directly from the verified in-memory source
    (zero reopen / zero unverified module import!).
    """
    import ast as _ast
    src_p = pathlib.Path(__file__).resolve().parent / "g2_stripped_lean_verifier_v3.py"
    raw = src_p.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    if actual_sha != EXPECTED_VERIFIER_V3_SHA256:
        raise ValueError(
            f"PINNED_VERIFIER_V3_SHA256_MISMATCH: {src_p} got {actual_sha} != expected {EXPECTED_VERIFIER_V3_SHA256}"
        )
    tree = _ast.parse(raw.decode("utf-8"), filename=str(src_p))
    wanted = [n for n in tree.body if isinstance(n, _ast.FunctionDef) and n.name in {"escape_lean_name", "proof_tactic"}]
    if len(wanted) != 2:
        raise RuntimeError(f"Failed to extract single-source proof_tactic from {src_p}")
    mod_ast = _ast.Module(body=wanted, type_ignores=[])
    _ast.fix_missing_locations(mod_ast)
    ns: dict = {}
    exec(compile(mod_ast, str(src_p), "exec"), ns)
    return ns["proof_tactic"]


verifier_proof_tactic = _load_verifier_proof_tactic()
from eval_g2_deepmind_transfer import (
    ALL_EVAL_ARMS,
    COMPARATORS,
    PRIMARY_ARM,
    SEEDS,
    aggregate_targets_to_components,
    classify_ev3_component_contrast_mece,
    evaluate_joint_g2_decision,
    normalize_and_validate_ev3_outcomes,
    run_post_freeze_dm_evaluation,
)

DM_BENCH_P = _p("E", "AI_RESEARCH_DATA/runs/v952_wave22_b01_cross_lab_deepmind_2026/b01_deepmind_2026_zeroshot_queries.v2.jsonl")
POOL_P = _p("E", "AI_RESEARCH_DATA/runs/v952_c04_c05_v4_pure/blind_mathlib_pool.v6_64train.jsonl")
EV3_TOP_K_PROPOSE = 15
ADMIT_VALID_SOLVED_STATUS = "ADMITTED_KERNEL_VERIFIED"
# Untouched `g2_stripped_lean_verifier_v3.py:cmd_admit` emits ONLY `PROOF_SEARCH_FAILED` on clean unsolved search;
# any inner 60s Lean timeout propagates as an unhandled crash (`rc=1` -> `ADMIT_INFRA_RC_1`) and strictly aborts!
ADMIT_VALID_UNSOLVED_STATUSES = frozenset({"PROOF_SEARCH_FAILED"})
EXPECTED_BATCH8_SUMMARY_SHA256 = "fd816daf2f7f1f57d2da3093b6a030be8bda71f55d7a7c7eb5e119e3118616b4"
# Frozen SHA-256 of the dedicated `run_v3_batch10_public_unseen.sh` Batch 10 producer script (v14)!
EXPECTED_BATCH10_PRODUCER_SHA256 = "e8e05d002e09a88068fec79b8ae0e4fb726b210241892d09494459729bb7a69f"
EXPECTED_BATCH10_GIT_COMMIT = "231fff3d84657fd4e36282e32c099d048bbe6b68"
EXPECTED_COMPARATOR_ENV_PINS = {
    "COMPARATOR_LEAN4EXPORT": "/home/researcher/.local/bin/lean4export",
    "COMPARATOR_LANDRUN": "/home/researcher/.local/bin/landrun",
    "COMPARATOR_NANODA": "/home/researcher/.local/bin/nanoda_bin",
}
EXPECTED_COMPARATOR_TOOL_SHA256S = {
    "comparator": "3300f5a725ae8dcbfb88b3eb0c605c5737ec8e02bc3033f80665a182d997b023",
    "lean4export": "8c5d64ba68f4d3a68b3bcb7e1c5f188e35ae573b29470b8d4530a62324c9ddd1",
    "landrun": "1aa72c9fefbe7f90c7573f5bdb705359517753f733c7bbfcdd51c20aca5cbb0e",
    "nanoda_bin": "cbf13950fc4a48f635a0beceeb5ed32dd82568b870cfd081b6391c1f2cf02ba5",
}
MIN_CONFIRMATORY_EV3_COMPS = 10
MAX_UNSEEN_PUBLIC_COMPS = 10  # 10 verifier-eligible unseen public components (ElementaryPositivity excluded fail-closed!)
E2E_CERT_P = _p("F", "AI_RESEARCH_WORKSPACE/state/g1_v952/g2_role3_evaluator_e2e_synthetic_certificate.json")
REAL_PARITY_BUNDLE_P = _p("F", "AI_RESEARCH_WORKSPACE/state/g1_v952/g2_real_target_proof_bundle_paritylifts.v3.json")
STD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
VERIFIER_V3_LINUX = "/mnt/f/AI_RESEARCH_WORKSPACE/research_v952/g2_stripped_lean_verifier_v3.py"
OAI_CACHE_LINUX = "/opt/research_cache/oai_kernel_v4341"

# Fail-closed exclusion of non-standalone challenge whose statement depends on a `sorry` witness def!
EXCLUDED_NON_STANDALONE_PUBLIC_CHALLENGES = {
    "ElementaryPositivity": "NON_STANDALONE_WITNESS_DEF_SORRY:OAI.elementaryPositivityWitness:sorryAx",
}

MODE_B_BATCH8_PUBLIC_TARGETS: dict[str, list[str]] = {
    "938aa9ad4190daa7e4687250e5bd3ff50e367a77c24f74654a432f369792f896": [
        "OAI.Problem356.coulomb_counterexample_and_equal_infima",
    ],
    "9579219a63b906c54b65ba34ed2647f9dbcba1d10a55aef14ce60d5f2d9d2cd3": [
        "OAI.PartitionConsistency.main_consistency",
    ],
    "c18f0a703c53fd57377244176a21b8e5ea6cbfaac0c93c8f3e91a084c9805472": [
        "OAI.Cotype.mainTarget_proved",
    ],
    "ce790cfff57b371b71bf1fb8082ee403b6c971c17ea6000c30cc01e4536e017f": [
        "OAI.MatroidProphet.one_sample",
    ],
    "d602d188457cb7c063999201001f2b473ff7a3acd777395cbb63940cdcdb9e2d": [
        "OAI.Heisenberg.spontaneous_magnetization",
    ],
}

# Exact 10 verifier-eligible unseen public components (15 live-verified PINNED_TYPE_CLEAN theorems!)
MODE_A_ELIGIBLE_PUBLIC_TARGETS_10: dict[str, list[str]] = {
    "938aa9ad4190daa7e4687250e5bd3ff50e367a77c24f74654a432f369792f896": [
        "OAI.Problem356.coulomb_counterexample_and_equal_infima",
    ],
    "9579219a63b906c54b65ba34ed2647f9dbcba1d10a55aef14ce60d5f2d9d2cd3": [
        "OAI.PartitionConsistency.main_consistency",
        "OAI.PartitionPilot.Forcing.TransitiveGround.exists_model_partitionPrinciple_without_choice",
    ],
    "b5b6e0a16406c59f3543aaf9db490f4deacf0a3f2b3d8bbf02b9110490330775": [
        "OAI.LittleFinitistic.extreme_left_right_asymmetry",
        "OAI.LittleFinitistic.Main.exists_counterexample",
    ],
    "c18f0a703c53fd57377244176a21b8e5ea6cbfaac0c93c8f3e91a084c9805472": [
        "OAI.Cotype.mainTarget_proved",
    ],
    "c4fe5803aac3aecfa1dd16fe7a34abd3f3d674873e8833c7726d4eae911fedcb": [
        "OAI.SimpleAmenable.main",
    ],
    "ce790cfff57b371b71bf1fb8082ee403b6c971c17ea6000c30cc01e4536e017f": [
        "OAI.MatroidProphet.one_sample",
        "OAI.MatroidProphet.Assigned.one_sample",
        "OAI.MatroidProphet.Assigned.hidden_vector",
        "OAI.MatroidProphet.Assigned.secretary",
    ],
    "d602d188457cb7c063999201001f2b473ff7a3acd777395cbb63940cdcdb9e2d": [
        "OAI.Heisenberg.spontaneous_magnetization",
    ],
    "db74276aff1dc1773fa3c1f1188863e1ae5906047451c707296b6d649243b515": [
        "OAI.LogConcaveSampling.exact_source_main",
    ],
    "fd3a295116ff8865ce4afe9885a08fa9d5f6d5a47249ca73d6fcff2b8f49220d": [
        "OAI.HardSphere.condensation_with_mixed",
    ],
    "fe9af90ba36e3e749402635e4f0798abde74722e1613506f43fa06c2daf439bb": [
        "OAI.RVM.global_classical_solution",
    ],
}

# Exact pinned theorem -> (component_id, challenge_id, challenge_lean_relpath, challenge_lean_sha256) map for all 15 eligible public EV3 targets!
PUBLIC_EV3_TARGET_SPECS: dict[str, dict[str, str]] = {
    "OAI.Cotype.mainTarget_proved": {
        "component_id": "c18f0a703c53fd57377244176a21b8e5ea6cbfaac0c93c8f3e91a084c9805472",
        "challenge_id": "Cotype",
        "challenge_lean_relpath": "ComparatorChallenges/Cotype.lean",
        "challenge_lean_sha256": "3c245c07bbde399feccf82e6e75016e56966d4b2f18978f932877bd91ee3ec98",
    },
    "OAI.HardSphere.condensation_with_mixed": {
        "component_id": "fd3a295116ff8865ce4afe9885a08fa9d5f6d5a47249ca73d6fcff2b8f49220d",
        "challenge_id": "HardSphere",
        "challenge_lean_relpath": "ComparatorChallenges/HardSphere.lean",
        "challenge_lean_sha256": "434ec2015ec8fd32de2f53407b0ad8c0dde763f452348d80100558ebc3ad702a",
    },
    "OAI.Heisenberg.spontaneous_magnetization": {
        "component_id": "d602d188457cb7c063999201001f2b473ff7a3acd777395cbb63940cdcdb9e2d",
        "challenge_id": "Heisenberg",
        "challenge_lean_relpath": "ComparatorChallenges/Heisenberg.lean",
        "challenge_lean_sha256": "f48ed8a57dbe5ee3edf5643c5bfaa8f98b900160341f5ff17c47675570897899",
    },
    "OAI.LittleFinitistic.Main.exists_counterexample": {
        "component_id": "b5b6e0a16406c59f3543aaf9db490f4deacf0a3f2b3d8bbf02b9110490330775",
        "challenge_id": "LittleFinitistic",
        "challenge_lean_relpath": "ComparatorChallenges/LittleFinitistic.lean",
        "challenge_lean_sha256": "9f2adc09f381a13818ae71229f61afa2663547cd29c0dce9a6cb0387b6d08ce3",
    },
    "OAI.LittleFinitistic.extreme_left_right_asymmetry": {
        "component_id": "b5b6e0a16406c59f3543aaf9db490f4deacf0a3f2b3d8bbf02b9110490330775",
        "challenge_id": "FinitisticAsymmetry",
        "challenge_lean_relpath": "ComparatorChallenges/FinitisticAsymmetry.lean",
        "challenge_lean_sha256": "31ccdb6f8c196a6564180a8b3a11bfe393f659a77edbe708490227d8f87fc36b",
    },
    "OAI.LogConcaveSampling.exact_source_main": {
        "component_id": "db74276aff1dc1773fa3c1f1188863e1ae5906047451c707296b6d649243b515",
        "challenge_id": "LogConcaveQuery",
        "challenge_lean_relpath": "ComparatorChallenges/LogConcaveQuery.lean",
        "challenge_lean_sha256": "7a58af29b40d8e3d0991d5497b5a1fedbd4f2ebf6878564ab4697857f0f528ac",
    },
    "OAI.MatroidProphet.Assigned.hidden_vector": {
        "component_id": "ce790cfff57b371b71bf1fb8082ee403b6c971c17ea6000c30cc01e4536e017f",
        "challenge_id": "MatroidSecretary",
        "challenge_lean_relpath": "ComparatorChallenges/MatroidSecretary.lean",
        "challenge_lean_sha256": "83fb3ee8577063be824822957ee94c4dccda8037c6815fa684b73f0eaf7696a3",
    },
    "OAI.MatroidProphet.Assigned.one_sample": {
        "component_id": "ce790cfff57b371b71bf1fb8082ee403b6c971c17ea6000c30cc01e4536e017f",
        "challenge_id": "MatroidSecretary",
        "challenge_lean_relpath": "ComparatorChallenges/MatroidSecretary.lean",
        "challenge_lean_sha256": "83fb3ee8577063be824822957ee94c4dccda8037c6815fa684b73f0eaf7696a3",
    },
    "OAI.MatroidProphet.Assigned.secretary": {
        "component_id": "ce790cfff57b371b71bf1fb8082ee403b6c971c17ea6000c30cc01e4536e017f",
        "challenge_id": "MatroidSecretary",
        "challenge_lean_relpath": "ComparatorChallenges/MatroidSecretary.lean",
        "challenge_lean_sha256": "83fb3ee8577063be824822957ee94c4dccda8037c6815fa684b73f0eaf7696a3",
    },
    "OAI.MatroidProphet.one_sample": {
        "component_id": "ce790cfff57b371b71bf1fb8082ee403b6c971c17ea6000c30cc01e4536e017f",
        "challenge_id": "MatroidProphet",
        "challenge_lean_relpath": "ComparatorChallenges/MatroidProphet.lean",
        "challenge_lean_sha256": "9148b19d94d62498a17c47ef933a7ce00a379ed4e64930f47d5b2cc545191e54",
    },
    "OAI.PartitionConsistency.main_consistency": {
        "component_id": "9579219a63b906c54b65ba34ed2647f9dbcba1d10a55aef14ce60d5f2d9d2cd3",
        "challenge_id": "PartitionConsistency",
        "challenge_lean_relpath": "ComparatorChallenges/PartitionConsistency.lean",
        "challenge_lean_sha256": "a0b0b3e3e2362c601a648011ef57e432cc8e4f2978eebea74aabff835f51df41",
    },
    "OAI.PartitionPilot.Forcing.TransitiveGround.exists_model_partitionPrinciple_without_choice": {
        "component_id": "9579219a63b906c54b65ba34ed2647f9dbcba1d10a55aef14ce60d5f2d9d2cd3",
        "challenge_id": "PartitionPrinciple",
        "challenge_lean_relpath": "ComparatorChallenges/PartitionPrinciple.lean",
        "challenge_lean_sha256": "cdedb637f4dce6071da5b4a27e5ac5e7e2e8bbbcf8150b369ccda0dd8a819413",
    },
    "OAI.Problem356.coulomb_counterexample_and_equal_infima": {
        "component_id": "938aa9ad4190daa7e4687250e5bd3ff50e367a77c24f74654a432f369792f896",
        "challenge_id": "CoulombCounterexample",
        "challenge_lean_relpath": "ComparatorChallenges/CoulombCounterexample.lean",
        "challenge_lean_sha256": "8e4854fd02a7cd8d35eeadd4f4def2d6f8d71ae41696593d8ea113437d1925df",
    },
    "OAI.RVM.global_classical_solution": {
        "component_id": "fe9af90ba36e3e749402635e4f0798abde74722e1613506f43fa06c2daf439bb",
        "challenge_id": "VlasovMaxwell",
        "challenge_lean_relpath": "ComparatorChallenges/VlasovMaxwell.lean",
        "challenge_lean_sha256": "0ee432275820e39b52adc5665514abc66455f20e0e3a291d3f119cf05e88f881",
    },
    "OAI.SimpleAmenable.main": {
        "component_id": "c4fe5803aac3aecfa1dd16fe7a34abd3f3d674873e8833c7726d4eae911fedcb",
        "challenge_id": "SimpleAmenable",
        "challenge_lean_relpath": "ComparatorChallenges/SimpleAmenable.lean",
        "challenge_lean_sha256": "8b48035f1fadb2558c5d0a5ed56e5b52cfbd79c118d5dea9cdbbcf245ae3882f",
    },
}

BATCH10_EXPECTED_CANDIDATE_CHALLENGES = frozenset({
    "PartitionPrinciple",
    "FinitisticAsymmetry",
    "LittleFinitistic",
    "SimpleAmenable",
    "MatroidSecretary",
    "LogConcaveQuery",
    "ElementaryPositivity",
    "HardSphere",
    "VlasovMaxwell",
})


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _validate_finite_nonneg(val, label: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"COST_RECONCILIATION_ERROR: non-numeric timing for {label}: {val!r}")
    f = float(val)
    if not math.isfinite(f) or f < 0.0:
        raise ValueError(f"COST_RECONCILIATION_ERROR: timing must be finite and >= 0 for {label}, got {f!r}")
    return f


def _is_nondegenerate_hex64(s: object) -> bool:
    return isinstance(s, str) and bool(HEX64_RE.fullmatch(s)) and len(set(s)) > 1


def run_startup_guard_selftest(guard) -> dict:
    forbidden_probes = [
        _p("E", "AI_RESEARCH_DATA/runs/v952_c04_c05_v4_pure/raw_extracts_v4/sealed_test__Probe.json"),
        _p("E", "AI_RESEARCH_DATA/datasets/google-deepmind-formal-papers/formal-papers-2026/arxiv/2608.06810/manifest.json"),
        _p("E", "AI_RESEARCH_DATA/datasets/google-deepmind-formal-papers/formal-papers/PaperLib/Geometry/GeometricFlow/RicciPinchedIMCF.lean"),
        _p("E", "AI_RESEARCH_DATA/datasets/openai-math/lean/ComparatorChallenges/ParityLifts.json"),
    ]
    for p in forbidden_probes:
        try:
            guard.open_read(p)
            raise RuntimeError(f"EVALUATOR GUARD FAILURE: allowed forbidden probe {p}")
        except PermissionError:
            pass
    return {"all_forbidden_probes_denied": True, "denied_count": len(forbidden_probes)}


def format_cost_per_hard_solve(total_wall_s: float, hard_solves: int) -> str | float:
    _validate_finite_nonneg(total_wall_s, "total_wall_s")
    if hard_solves <= 0:
        return "INF_ZERO_SOLVES"
    return round(total_wall_s / hard_solves, 2)


def _to_linux_path(p: pathlib.Path) -> str:
    s = str(p)
    if len(s) >= 3 and s[1] == ":" and s[2] in ("\\", "/"):
        return f"/mnt/{s[0].lower()}/" + s[3:].replace("\\", "/")
    return s.replace("\\", "/")


def _mkdir_tracking(dir_path: pathlib.Path) -> list[pathlib.Path]:
    """Create `dir_path` and any missing parents, returning newly created directories (shallowest first).
    If a nested `mkdir` fails (e.g., ENOSPC), rolls back every directory created earlier in this call before raising!
    """
    missing: list[pathlib.Path] = []
    cur = dir_path
    while not cur.exists():
        missing.append(cur)
        if cur.parent == cur:
            break
        cur = cur.parent
    created: list[pathlib.Path] = []
    try:
        for d in reversed(missing):
            d.mkdir(exist_ok=False)
            created.append(d)
    except Exception:
        for d in reversed(created):
            try:
                d.rmdir()
            except OSError:
                pass
        raise
    return created


def _write_once_readonly(path: pathlib.Path, content: str) -> pathlib.Path:
    """Atomically create a write-once immutable artifact (`G2-11` v15):
    - Refuses to overwrite existing files or symlinks (`O_CREAT|O_EXCL`).
    - Loops `os.write` until ALL bytes are written (fails closed on short/zero write).
    - Calls `os.fsync` on file AND parent directory (never silently swallows POSIX errors).
    - Enforces `chmod 0444` and verifies zero write bits on POSIX (fails closed on chmod error).
    - Cleans up the newly created file AND any newly created parent directories if any step fails!
    """
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"EV3_IMMUTABLE_RECEIPT_EXISTS_REFUSING_OVERWRITE: {path}")
    created_parents = _mkdir_tracking(path.parent)
    data = content.encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    created = False
    try:
        fd = os.open(str(path), flags, 0o644)
        created = True
        try:
            view = memoryview(data)
            written = 0
            while written < len(data):
                n = os.write(fd, view[written:])
                if n <= 0:
                    raise OSError(f"EV3_WRITE_ONCE_SHORT_WRITE: wrote {written}/{len(data)} bytes to {path}")
                written += n
            os.fsync(fd)
        finally:
            os.close(fd)
        os.chmod(path, 0o444)
        if os.name == "posix":
            mode = stat.S_IMODE(os.stat(path).st_mode)
            if (mode & 0o222) != 0:
                raise PermissionError(f"EV3_WRITE_ONCE_CHMOD_FAILED: {path} mode={oct(mode)}")
            pfd = os.open(str(path.parent), os.O_RDONLY)
            try:
                os.fsync(pfd)
            finally:
                os.close(pfd)
    except Exception:
        if created:
            try:
                os.chmod(path, 0o600)
            except OSError:
                pass
            try:
                os.unlink(path)
            except OSError:
                pass
        for d in reversed(created_parents):
            try:
                d.rmdir()
            except OSError:
                pass
        raise
    return path


def _is_within_any_dir(path: pathlib.Path, roots: list[pathlib.Path]) -> bool:
    rp = os.path.normcase(os.path.realpath(str(path)))
    for root in roots:
        rr = os.path.normcase(os.path.realpath(str(root)))
        if rp == rr or rp.startswith(rr + os.sep):
            return True
    return False


def _read_verified_bytes_single_read(guard, path: pathlib.Path, expected_sha256: str) -> bytes:
    """Single-read TOCTOU-free authenticated file reader (`G2-07` v14):
    Reads bytes ONCE via `guard.open_read(..., mode='rb')` and verifies SHA-256 on those exact bytes!
    """
    with guard.open_read(path, mode="rb") as f:
        raw = f.read()
    got = sha256_bytes(raw)
    if got != expected_sha256:
        raise ValueError(f"GUARD_SHA_MISMATCH: {path} {got} != {expected_sha256}")
    return raw


def _read_verified_json_single_read(guard, path: pathlib.Path, expected_sha256: str) -> dict:
    return json.loads(_read_verified_bytes_single_read(guard, path, expected_sha256).decode("utf-8"))


def _assert_safe_synthetic_fixture_path(path: pathlib.Path, label: str) -> pathlib.Path:
    """Enforce strict synthetic fixture-root containment BEFORE any filesystem metadata lookup (`G2-03` v14).
    1. Checks forbidden benchmark/holdout tokens on the RAW caller string BEFORE `os.path.realpath()` (zero stat/lstat probe!).
    2. Resolves realpath (preventing symlink escapes) and re-checks forbidden tokens + production root exclusions.
    3. Restricts paths strictly to dedicated synthetic fixture roots (excluding shared lab / Lean caches!).
    """
    bad_tokens = (
        "b01_deepmind", "dm_c04", "frozen-eval", "sealed_test", "formal-papers",
        "paperlib", "openai-math", "v952_wave22_b01", "v952_wave24_g2_eval_panels",
        "oai_kernel_v4341",
    )
    raw_str = str(path).replace("\\", "/")
    raw_low = raw_str.lower()
    for tok in bad_tokens:
        if tok in raw_low:
            raise PermissionError(f"SYNTHETIC_FIXTURE_PROTECTED_TOKEN_FORBIDDEN[{label}]: {tok} in {path}")
    if ".." in pathlib.PurePosixPath(raw_str).parts:
        raise PermissionError(f"SYNTHETIC_FIXTURE_PARENT_TRAVERSAL_FORBIDDEN[{label}]: {path}")
    raw_p = resolve_cross_os_path(path)
    if ".." in raw_p.parts:
        raise PermissionError(f"SYNTHETIC_FIXTURE_PARENT_TRAVERSAL_FORBIDDEN[{label}]: {raw_p}")
    syn_roots = [
        pathlib.Path(tempfile.gettempdir()),
        pathlib.Path("/mnt/rsi-lab/cache/g2_synthetic_fixtures"),
        _p("F", "AI_RESEARCH_WORKSPACE/state/g1_v952/_tmp_role2_e2e_synthetic"),
        _p("F", "AI_RESEARCH_WORKSPACE/state/g1_v952/_tmp_role3_e2e_synthetic"),
    ]
    # Check direct AND every intermediate ancestor symlink strictly BEFORE calling `os.path.realpath(raw_p)`!
    syn_root_abs = {os.path.normcase(os.path.abspath(str(r))) for r in syn_roots}
    cur = pathlib.Path(os.path.abspath(str(raw_p)))
    while True:
        if os.path.normcase(str(cur)) in syn_root_abs:
            break
        if cur.is_symlink():
            raise PermissionError(f"SYNTHETIC_FIXTURE_SYMLINK_FORBIDDEN[{label}]: {cur}")
        if cur.parent == cur:
            break
        cur = cur.parent
    rp = pathlib.Path(os.path.realpath(str(raw_p)))
    low = str(rp).replace("\\", "/").lower()
    for tok in bad_tokens:
        if tok in low:
            raise PermissionError(f"SYNTHETIC_FIXTURE_PROTECTED_TOKEN_FORBIDDEN[{label}]: {tok} in {rp}")
    prod_roots = [EVAL_PANELS_ROOT, G2_CKPT_ROOT, HARVEST_OUT_ROOT, G1_CKPT_ROOT, MODEL_DIR]
    if _is_within_any_dir(rp, prod_roots):
        raise PermissionError(f"SYNTHETIC_FIXTURE_PRODUCTION_PATH_FORBIDDEN[{label}]: {rp}")
    if not _is_within_any_dir(rp, syn_roots):
        raise PermissionError(f"SYNTHETIC_FIXTURE_OUTSIDE_ALLOWED_SYNTHETIC_ROOT[{label}]: {rp}")
    return rp


def _build_synthetic_panel_guard(
    allowed_exact_files: list[pathlib.Path],
    allowed_readonly_dirs: list[pathlib.Path],
) -> RoleFileGuard:
    """Build a pre-freeze `RoleFileGuard` (`evaluator_released=False`) for synthetic `--synthetic-run-panel` CLI
    runs so ZERO caller-selected files can be opened or hashed outside synthetic roots or matching protected tokens!
    """
    dm_v3_local = pathlib.Path(__file__).resolve().parent.parent / "state/deepmind_v952/dm_c04_protected_family_exclusion_manifest.v3.json"
    if _sha256_path_raw(dm_v3_local) != EXPECTED_DM_V3_SHA256:
        raise ValueError(f"PINNED_DM_V3_MANIFEST_SHA_MISMATCH: {dm_v3_local}")
    dm_v3 = json.loads(dm_v3_local.read_text(encoding="utf-8"))
    dm_hard_tokens = [pid.replace("/", os.sep) for pid in dm_v3["hard_excluded_paper_ids"]] + list(dm_v3["hard_excluded_paper_ids"])
    dm_prot_tokens = [pid.replace("/", os.sep) for pid in dm_v3["protected_paper_ids"]] + list(dm_v3["protected_paper_ids"])
    safe_files = [_assert_safe_synthetic_fixture_path(p, "syn_file") for p in allowed_exact_files]
    safe_dirs = [_assert_safe_synthetic_fixture_path(d, "syn_dir") for d in allowed_readonly_dirs]
    forbidden = [
        "b01_deepmind_2026_zeroshot_queries", "b01_benchmark_manifest", "b01_deepmind",
        "dm_c04", "frozen-eval", "sealed_test", "formal-papers", "paperlib", "openai-math",
        "v952_wave22_b01", "v952_wave24_g2_eval_panels",
    ] + dm_hard_tokens + dm_prot_tokens
    return RoleFileGuard(
        role="evaluator",
        allowed_exact_files=safe_files,
        allowed_readonly_dirs=safe_dirs,
        forbidden_substrings=forbidden,
        evaluator_released=False,
    )


def admit_proof_bundle_in_lean4341(spec_path: pathlib.Path, bundle_out: pathlib.Path) -> dict:
    """Invoke the pinned stripped Lean 4.34.1 verifier (`g2_stripped_lean_verifier_v3.py --mode admit`).
    Enforces `EXPECTED_VERIFIER_V3_SHA256` on the EXACT script path executed BEFORE subprocess launch
    and strictly distinguishes infra/process outages (`ADMIT_INFRA_*`) from valid proof search outcomes!
    """
    v_disk = VERIFIER_V3_SCRIPT_P
    if not v_disk.is_file() or sha256_file(v_disk) != EXPECTED_VERIFIER_V3_SHA256:
        raise ValueError(f"PINNED_VERIFIER_V3_SHA256_MISMATCH: {v_disk}")
    v_linux = _to_linux_path(v_disk)
    sp_lin, bo_lin = _to_linux_path(spec_path), _to_linux_path(bundle_out)
    if os.name == "nt":
        cmd = [
            "wsl.exe", "-d", "ResearchLinux", "-u", "researcher", "-e", "bash", "-lc",
            f"cd {OAI_CACHE_LINUX} && lake env python3 '{v_linux}' --mode admit --target-json '{sp_lin}' --bundle-out '{bo_lin}'",
        ]
    else:
        cmd = ["bash", "-lc", f"cd {OAI_CACHE_LINUX} && lake env python3 '{v_linux}' --mode admit --target-json '{sp_lin}' --bundle-out '{bo_lin}'"]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return {"ok": False, "status": "ADMIT_INFRA_TIMEOUT", "returncode": -124}
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip().startswith("{")]
    if proc.returncode != 0 or not lines:
        return {"ok": False, "status": f"ADMIT_INFRA_RC_{proc.returncode}", "returncode": proc.returncode, "stdout_tail": proc.stdout[-300:]}
    try:
        parsed = json.loads(lines[-1])
    except json.JSONDecodeError:
        return {"ok": False, "status": "ADMIT_INFRA_INVALID_JSON", "returncode": proc.returncode, "stdout_tail": proc.stdout[-300:]}
    if not isinstance(parsed, dict):
        return {"ok": False, "status": "ADMIT_INFRA_NON_DICT_JSON", "returncode": proc.returncode}
    parsed["returncode"] = proc.returncode
    return parsed


def replay_proof_bundle_in_lean4341(bundle_path: pathlib.Path) -> dict:
    """Invoke the pinned stripped Lean 4.34.1 verifier (`g2_stripped_lean_verifier_v3.py --mode replay`).
    Enforces `EXPECTED_VERIFIER_V3_SHA256` on the EXACT script path executed BEFORE subprocess launch!
    """
    v_disk = VERIFIER_V3_SCRIPT_P
    if not v_disk.is_file() or sha256_file(v_disk) != EXPECTED_VERIFIER_V3_SHA256:
        raise ValueError(f"PINNED_VERIFIER_V3_SHA256_MISMATCH: {v_disk}")
    v_linux = _to_linux_path(v_disk)
    b_linux = _to_linux_path(bundle_path)
    if os.name == "nt":
        cmd = [
            "wsl.exe", "-d", "ResearchLinux", "-u", "researcher", "-e", "bash", "-lc",
            f"cd {OAI_CACHE_LINUX} && lake env python3 '{v_linux}' --mode replay --bundle '{b_linux}'",
        ]
    else:
        cmd = ["bash", "-lc", f"cd {OAI_CACHE_LINUX} && lake env python3 '{v_linux}' --mode replay --bundle '{b_linux}'"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180)
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip().startswith("{")]
    if proc.returncode != 0 or not lines:
        raise ValueError(f"LEAN4341_REPLAY_REJECTED: rc={proc.returncode} bundle={bundle_path} out={proc.stdout[-300:]}")
    res = json.loads(lines[-1])
    if res.get("ok") is not True or res.get("status") != "REPLAY_EXACT_MATCH":
        raise ValueError(f"LEAN4341_REPLAY_NOT_EXACT_MATCH: bundle={bundle_path} res={res}")
    if not isinstance(res.get("axioms"), list) or not all(isinstance(a, str) and a in STD_AXIOMS for a in res["axioms"]):
        raise ValueError(f"LEAN4341_REPLAY_INVALID_AXIOMS: bundle={bundle_path} res={res}")
    return res


def _load_verified_checkpoint_state_dict(guard, weights_path: pathlib.Path, expected_sha256: str, model, label: str = "") -> dict:
    """Single-read TOCTOU-free checkpoint weight loader (`G2-11` v13):
    Reads the raw safetensors bytes ONCE via `guard.open_read(..., mode='rb')`, verifies the exact
    SHA-256 on those in-memory bytes, deserializes with `safetensors.torch.load(raw_bytes)`, and
    verifies ZERO unexpected keys AND ZERO missing trainable (`requires_grad=True`) tensors!
    """
    from safetensors.torch import load as st_load_bytes

    if guard is None:
        raise PermissionError("EV3_PROPOSER_REQUIRES_ROLE_FILE_GUARD")
    with guard.open_read(weights_path, mode="rb") as f:
        raw_bytes = f.read()
    got_sha = sha256_bytes(raw_bytes)
    if got_sha != expected_sha256:
        raise ValueError(f"EV3_PROPOSER_CKPT_INMEMORY_SHA_MISMATCH[{label}]: {got_sha} != {expected_sha256}")
    sd = st_load_bytes(raw_bytes)
    expected_trainable = {k for k, p in model.named_parameters() if p.requires_grad}
    missing, unexpected = model.load_state_dict(sd, strict=False)
    if unexpected:
        raise ValueError(f"EV3_PROPOSER_UNEXPECTED_STATE_KEYS[{label}]: {unexpected[:5]}")
    missing_trainable = sorted(expected_trainable & set(missing))
    if missing_trainable:
        raise ValueError(f"EV3_PROPOSER_MISSING_TRAINABLE_KEYS[{label}]: {missing_trainable[:5]}")
    return {"loaded_keys": len(sd), "verified_trainable_keys": len(expected_trainable), "weights_sha256": got_sha}


def build_checkpoint_backed_ev3_proposer(
    guard,
    g2_registry_path: pathlib.Path,
    panel_targets_by_comp: dict[str, list[str]],
    target_specs: dict[str, dict[str, str]] | None = None,
    pool_path: pathlib.Path | None = None,
    top_k: int = EV3_TOP_K_PROPOSE,
    is_synthetic_fixture: bool = False,
    synthetic_rank_fn=None,
) -> tuple:
    """Production checkpoint-backed EV3 premise proposer (`G2-03` & `G2-11` v13):
    REQUIRES a non-None `RoleFileGuard`, authenticates ALL 18 `(arm, seed)` checkpoint weight files
    against `g2_registry_path` AND the blind Mathlib premise pool (`POOL_P`, SHA-256 `EXPECTED_POOL_SHA256`),
    and loads each checkpoint from single-read SHA-verified in-memory bytes (`_load_verified_checkpoint_state_dict`)
    enforcing zero missing trainable tensors and zero unexpected state keys!
    """
    if guard is None:
        raise PermissionError("EV3_PROPOSER_REQUIRES_ROLE_FILE_GUARD")
    specs_map = target_specs if target_specs is not None else PUBLIC_EV3_TARGET_SPECS
    reg_p = resolve_cross_os_path(g2_registry_path)
    reg = guard.read_json(reg_p)
    if is_synthetic_fixture and reg.get("is_synthetic_fixture") is not True:
        raise PermissionError("SYNTHETIC_PROPOSER_REQUIRES_SYNTHETIC_REGISTRY_FLAG")
    pool_p = resolve_cross_os_path(pool_path) if pool_path is not None else POOL_P
    with guard.open_read(pool_p, mode="rb") as pf:
        pool_bytes = pf.read()
    pool_sha = sha256_bytes(pool_bytes)
    if not is_synthetic_fixture and pool_sha != EXPECTED_POOL_SHA256:
        raise ValueError(f"EV3_POOL_SHA256_MISMATCH: {pool_sha} != {EXPECTED_POOL_SHA256}")
    pool_raw = pool_bytes.decode("utf-8")
    pool_rows = [json.loads(ln) for ln in pool_raw.splitlines() if ln.strip()]
    if not pool_rows:
        raise ValueError("EV3_POOL_EMPTY")

    targets = []
    for cid in sorted(panel_targets_by_comp.keys()):
        for tid in sorted(panel_targets_by_comp[cid]):
            sp = specs_map[tid]
            targets.append({
                "component_id": cid,
                "target_id": tid,
                "theorem_name": tid,
                "target_type_str": sp.get("target_type_str", tid),
            })

    ckpt_by_key: dict[tuple[str, int], dict] = {}
    verified_ckpt_shas: dict[str, str] = {}
    for entry in reg["checkpoints"]:
        arm = entry["arm"]
        s = parse_exact_seed(entry["seed"], f"proposer_ckpt:{arm}")
        cdir = resolve_cross_os_path(entry["checkpoint_dir"])
        w_file = resolve_cross_os_path(entry["weights_path"]) if entry.get("weights_path") else (cdir / "trainable_weights.safetensors")
        guard.authorize_read(w_file)
        if not w_file.is_file():
            raise FileNotFoundError(f"EV3_PROPOSER_MISSING_CKPT_WEIGHTS: {w_file}")
        disk_sha = guard.sha256_guarded(w_file)
        if disk_sha != entry["weights_sha256"]:
            raise ValueError(f"EV3_PROPOSER_CKPT_SHA_MISMATCH[{arm}::s{s}]: {disk_sha} != {entry['weights_sha256']}")
        ckpt_by_key[(arm, s)] = {"weights_path": w_file, "weights_sha256": disk_sha}
        verified_ckpt_shas[f"{arm}::s{s}"] = disk_sha

    for arm in ALL_EVAL_ARMS:
        for s in SEEDS:
            if (arm, s) not in ckpt_by_key:
                raise ValueError(f"EV3_PROPOSER_MISSING_ARM_SEED: ({arm}, {s})")

    cached_rankings: dict[tuple[str, int], dict[str, list[str]]] = {}

    def _rank_for_checkpoint(arm: str, s: int) -> dict[str, list[str]]:
        if (arm, s) in cached_rankings:
            return cached_rankings[(arm, s)]
        cinfo = ckpt_by_key[(arm, s)]
        if is_synthetic_fixture:
            if synthetic_rank_fn is None:
                raise ValueError("SYNTHETIC_PROPOSER_REQUIRES_SYNTHETIC_RANK_FN")
            with guard.open_read(cinfo["weights_path"], mode="rb") as f:
                raw_b = f.read()
            if sha256_bytes(raw_b) != cinfo["weights_sha256"]:
                raise ValueError(f"EV3_PROPOSER_CKPT_INMEMORY_SHA_MISMATCH[{arm}::s{s}]")
            ranked = synthetic_rank_fn(arm, s, cinfo["weights_sha256"], pool_rows, targets)
            cached_rankings[(arm, s)] = ranked
            return ranked

        import gc
        import numpy as np
        import torch

        base_man = guard.read_json(G1_BASE_MANIFEST_P)
        tw_p = cinfo["weights_path"]
        dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        tok = load_authenticated_qwen_tokenizer(guard, base_man, include_weights=False)
        model = build_authenticated_qwen15b_biencoder(guard, base_man, precision_mode="bf16", unfreeze_last_n=4).to(dev)
        _load_verified_checkpoint_state_dict(guard, tw_p, cinfo["weights_sha256"], model, label=f"{arm}::s{s}")
        model.eval()

        def enc_texts(texts: list[str], bs: int = 128) -> np.ndarray:
            chunks = []
            with torch.no_grad():
                for i in range(0, len(texts), bs):
                    e = tok(texts[i:i + bs], padding=True, truncation=True, max_length=96, return_tensors="pt")
                    chunks.append(
                        model.encode(e["input_ids"].to(dev), e["attention_mask"].to(dev), force_bf16_eval=True)
                        .cpu().float().numpy()
                    )
            return np.concatenate(chunks, axis=0)

        p_embs = enc_texts([f"{r['name']} : {r.get('type', '')[:220]}" for r in pool_rows])
        q_embs = enc_texts([f"{t['theorem_name']} : {t['target_type_str'][:256]}" for t in targets], bs=32)
        sims = q_embs @ p_embs.T
        names = [r["name"] for r in pool_rows]
        ranked: dict[str, list[str]] = {}
        k = min(top_k, len(names))
        for qi, t in enumerate(targets):
            idxs = np.argpartition(-sims[qi], k - 1)[:k]
            idxs = idxs[np.argsort(-sims[qi][idxs])]
            ranked[t["target_id"]] = [names[int(i)] for i in idxs]
        del model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        cached_rankings[(arm, s)] = ranked
        return ranked

    def propose_premises_fn(arm: str, s: int, cid: str, tid: str) -> list[str]:
        return list(_rank_for_checkpoint(arm, s)[tid])

    provenance = {
        "proposal_mode": "synthetic_checkpoint_backed" if is_synthetic_fixture else "production_checkpoint_backed_biencoder",
        "pool_path": str(pool_p),
        "pool_sha256": pool_sha,
        "pool_size": len(pool_rows),
        "top_k": top_k,
        "checkpoint_count_verified": len(verified_ckpt_shas),
    }
    return propose_premises_fn, provenance


def run_production_ev3_panel_and_write_receipt(
    g2_registry_path: pathlib.Path,
    panel_targets_by_comp: dict[str, list[str]],
    out_panel_dir: pathlib.Path,
    propose_premises_fn,
    admit_fn=admit_proof_bundle_in_lean4341,
    target_specs: dict[str, dict[str, str]] | None = None,
    challenge_scope: str = "evaluator_ev3",
    proposal_provenance: dict | None = None,
    handoff_out_path: pathlib.Path | None = None,
    verifier_script_path: pathlib.Path | None = None,
    guard=None,
) -> tuple[pathlib.Path, pathlib.Path, str]:
    """Authoritative production EV3 runner inside Role 3 (`G2-07` & `G2-11` v12):
    - Refuses to overwrite existing `ev3_runner_manifest.json`, `ev3_attempt_ledger.jsonl`, `ev3_results.json`,
      or `ev3_receipt_handoff.json` (write-once `O_CREAT|O_EXCL` + `chmod 0444`).
    - Strictly fails closed (`RuntimeError`) on ANY verifier outage, non-JSON exit, inconsistent admission,
      or missing proof bundle — NEVER records an outage as `solved = 0`!
    - Records explicit `verifier_status`, `attempt_outcome_kind`, and `proposed_premises_sha256` on EVERY attempt.
    - Emits `ev3_attempt_ledger.jsonl`, `ev3_runner_manifest.json`, `ev3_results.json`, AND independent
      `ev3_receipt_handoff.json`.
    """
    specs_map = target_specs if target_specs is not None else PUBLIC_EV3_TARGET_SPECS
    reg_p = resolve_cross_os_path(g2_registry_path)
    if guard is not None:
        with guard.open_read(reg_p, mode="rb") as rf:
            reg_bytes = rf.read()
    else:
        reg_bytes = reg_p.read_bytes()
    reg_sha = sha256_bytes(reg_bytes)
    reg = json.loads(reg_bytes.decode("utf-8"))
    v_script_p = resolve_cross_os_path(verifier_script_path) if verifier_script_path is not None else VERIFIER_V3_SCRIPT_P
    verifier_sha = sha256_file(v_script_p)
    if verifier_sha != EXPECTED_VERIFIER_V3_SHA256:
        raise ValueError(f"PINNED_VERIFIER_V3_SHA256_MISMATCH: {verifier_sha} != {EXPECTED_VERIFIER_V3_SHA256}")
    runner_sha = sha256_file(pathlib.Path(__file__))
    sha_map = {(c["arm"], parse_exact_seed(c["seed"], f"ckpt:{c['arm']}")): c["weights_sha256"] for c in reg["checkpoints"]}

    ledger_p = out_panel_dir / "ev3_attempt_ledger.jsonl"
    rm_p = out_panel_dir / "ev3_runner_manifest.json"
    results_p = out_panel_dir / "ev3_results.json"
    handoff_p = resolve_cross_os_path(handoff_out_path) if handoff_out_path is not None else (out_panel_dir / "ev3_receipt_handoff.json")
    bundle_dir = out_panel_dir / "bundles"
    spec_dir = out_panel_dir / "_admit_specs"
    if out_panel_dir.is_symlink():
        raise PermissionError(f"EV3_OUTPUT_SYMLINK_FORBIDDEN: {out_panel_dir}")
    out_real = os.path.realpath(str(out_panel_dir))
    for imm_p in (ledger_p, rm_p, results_p, handoff_p):
        if imm_p.exists() or imm_p.is_symlink():
            raise FileExistsError(f"EV3_IMMUTABLE_RECEIPT_EXISTS_REFUSING_OVERWRITE: {imm_p}")
    for d_chk in (bundle_dir, spec_dir):
        if d_chk.is_symlink():
            raise PermissionError(f"EV3_OUTPUT_SUBDIR_SYMLINK_FORBIDDEN: {d_chk}")
        if d_chk.exists():
            if not d_chk.is_dir():
                raise FileExistsError(f"EV3_IMMUTABLE_PANEL_SUBDIR_NONDIR: {d_chk}")
            if os.path.normcase(os.path.realpath(str(d_chk))) != os.path.normcase(os.path.join(out_real, d_chk.name)):
                raise PermissionError(f"EV3_OUTPUT_SUBDIR_ESCAPES_PANEL_DIR: {d_chk}")
            if any(d_chk.iterdir()):
                raise FileExistsError(f"EV3_IMMUTABLE_PANEL_SUBDIR_NONEMPTY_REFUSING_OVERWRITE: {d_chk}")

    out_panel_dir.mkdir(parents=True, exist_ok=True)
    # Two-phase staging: execute ALL attempts in a private temporary staging directory so ANY outage leaves
    # ZERO bundles, ZERO specs, and ZERO receipts in `out_panel_dir` (clean retry without stale partial bundles!).
    staging_dir = pathlib.Path(tempfile.mkdtemp(prefix=".ev3_staging_", dir=str(out_panel_dir)))
    staging_specs_dir = staging_dir / "_admit_specs"
    staging_bundles_dir = staging_dir / "bundles"
    staging_specs_dir.mkdir(parents=True, exist_ok=True)
    staging_bundles_dir.mkdir(parents=True, exist_ok=True)

    cids = sorted(panel_targets_by_comp.keys())
    outcomes: dict = {a: {str(s): {c: {} for c in cids} for s in SEEDS} for a in ALL_EVAL_ARMS}
    proofs: dict = {a: {str(s): {} for s in SEEDS} for a in ALL_EVAL_ARMS}
    staged_attempts: list[dict] = []

    try:
        for arm in ALL_EVAL_ARMS:
            for s in SEEDS:
                ckpt_sha = sha_map[(arm, s)]
                for cid in cids:
                    for tid in sorted(panel_targets_by_comp[cid]):
                        spec = specs_map[tid]
                        t0 = time.perf_counter()
                        proposed = list(propose_premises_fn(arm, s, cid, tid))
                        proposed_sha = sha256_bytes(json.dumps(proposed, separators=(",", ":")).encode("utf-8"))
                        slug = sha256_bytes(f"{arm}:{s}:{tid}".encode("utf-8"))[:16]
                        spec_fname = f"spec_{arm.lower().replace('-', '_')}_s{s}_{slug}.json"
                        sp_stage = staging_specs_dir / spec_fname
                        raw_bp_stage = staging_bundles_dir / f"raw_{arm.lower().replace('-', '_')}_s{s}_{slug}.json"
                        spec_text = json.dumps({
                            "target_id": tid,
                            "stripped_imports": list(spec.get("stripped_imports", ["Mathlib"])),
                            "target_type_str": spec.get("target_type_str", tid),
                            "challenge_lean_relpath": spec["challenge_lean_relpath"],
                            "challenge_lean_sha256": spec["challenge_lean_sha256"],
                            "challenge_scope": challenge_scope,
                            "theorem_name": tid,
                            "proposed_premises": proposed,
                        }, indent=2, sort_keys=True) + "\n"
                        sp_stage.write_text(spec_text, encoding="utf-8")
                        res = admit_fn(sp_stage, raw_bp_stage)
                        elapsed_s = round(max(0.0, time.perf_counter() - t0), 4)
                        if not isinstance(res, dict):
                            raise RuntimeError(f"EV3_VERIFIER_OUTAGE_OR_INVALID_ATTEMPT[{arm}::s{s}::{cid}::{tid}]: non-dict response {res!r}")
                        v_status = str(res.get("status", ""))
                        if res.get("ok") is True:
                            if v_status != ADMIT_VALID_SOLVED_STATUS or not raw_bp_stage.is_file():
                                raise RuntimeError(
                                    f"EV3_VERIFIER_ADMIT_INCONSISTENT_OR_MISSING_BUNDLE[{arm}::s{s}::{cid}::{tid}]: "
                                    f"status={v_status!r} raw_bundle_exists={raw_bp_stage.is_file()}"
                                )
                            solved = 1
                            outcome_kind = "VERIFIED_ADMITTED"
                            admitted = json.loads(raw_bp_stage.read_text(encoding="utf-8"))
                            b_core = {k: v for k, v in admitted.items() if k != "bundle_sha256"}
                            b_core.update({
                                "arm": arm, "seed": s, "component_id": cid, "target_id": tid,
                                "challenge_id": spec["challenge_id"],
                                "challenge_lean_relpath": spec["challenge_lean_relpath"],
                                "challenge_lean_sha256": spec["challenge_lean_sha256"],
                                "challenge_scope": challenge_scope,
                                "theorem_name": tid,
                                "checkpoint_weights_sha256": ckpt_sha,
                                "verifier_script_sha256": verifier_sha,
                                "used_axioms": list(admitted["admit_axioms"]),
                                "verifier_status": ADMIT_VALID_SOLVED_STATUS,
                                "replay_verified": True,
                                "lean_exit_code": 0,
                                "elapsed_s": elapsed_s,
                            })
                            canon_sha = sha256_bytes(json.dumps(b_core, sort_keys=True).encode("utf-8"))
                            final_bundle_text = json.dumps({**b_core, "bundle_sha256": canon_sha}, indent=2, sort_keys=True) + "\n"
                            final_bundle_fname = f"bundle_{arm.lower().replace('-', '_')}_s{s}_{slug}.json"
                        elif res.get("ok") is False:
                            if v_status not in ADMIT_VALID_UNSOLVED_STATUSES:
                                raise RuntimeError(
                                    f"EV3_VERIFIER_OUTAGE_OR_INVALID_ATTEMPT[{arm}::s{s}::{cid}::{tid}]: "
                                    f"status={v_status!r} res={res}"
                                )
                            solved = 0
                            outcome_kind = v_status
                            final_bundle_text = None
                            final_bundle_fname = None
                        else:
                            raise RuntimeError(f"EV3_VERIFIER_OUTAGE_OR_INVALID_ATTEMPT[{arm}::s{s}::{cid}::{tid}]: invalid ok={res.get('ok')!r}")

                        outcomes[arm][str(s)][cid][tid] = solved
                        staged_attempts.append({
                            "arm": arm, "seed": s, "cid": cid, "tid": tid,
                            "ckpt_sha": ckpt_sha, "proposed_sha": proposed_sha,
                            "v_status": v_status, "outcome_kind": outcome_kind,
                            "solved": solved, "elapsed_s": elapsed_s,
                            "spec_fname": spec_fname, "spec_text": spec_text,
                            "bundle_fname": final_bundle_fname, "bundle_text": final_bundle_text,
                        })

        # Phase 2: Transactional write-once publication (`G2-11` v15):
        # If ANY publication step (spec, bundle, ledger, manifest, results, or handoff) fails, roll back ALL
        # files and ALL newly created directories (including nested handoff parent dirs!) so clean retry succeeds!
        created_dirs: list[pathlib.Path] = []
        published_files: list[pathlib.Path] = []
        try:
            created_dirs.extend(_mkdir_tracking(bundle_dir))
            created_dirs.extend(_mkdir_tracking(spec_dir))
            ledger_lines: list[str] = []
            attempt_digests: dict[str, str] = {}
            per_arm_totals: dict[str, float] = {a: 0.0 for a in ALL_EVAL_ARMS}

            for st_a in staged_attempts:
                arm, s, cid, tid = st_a["arm"], st_a["seed"], st_a["cid"], st_a["tid"]
                final_sp = spec_dir / st_a["spec_fname"]
                _write_once_readonly(final_sp, st_a["spec_text"])
                published_files.append(final_sp)
                spec_sha = sha256_file(final_sp)
                rec = {
                    "arm": arm, "seed": s, "component_id": cid, "target_id": tid,
                    "checkpoint_weights_sha256": st_a["ckpt_sha"],
                    "verifier_script_sha256": verifier_sha,
                    "admit_spec_path": str(final_sp),
                    "admit_spec_sha256": spec_sha,
                    "proposed_premises_sha256": st_a["proposed_sha"],
                    "verifier_status": st_a["v_status"],
                    "attempt_outcome_kind": st_a["outcome_kind"],
                    "solved": st_a["solved"],
                    "elapsed_s": st_a["elapsed_s"],
                }
                if st_a["solved"] == 1:
                    final_bp = bundle_dir / st_a["bundle_fname"]
                    _write_once_readonly(final_bp, st_a["bundle_text"])
                    published_files.append(final_bp)
                    file_sha = sha256_file(final_bp)
                    proofs[arm][str(s)][tid] = {"component_id": cid, "target_id": tid, "bundle_path": str(final_bp), "bundle_sha256": file_sha}
                    rec["bundle_path"] = str(final_bp)
                    rec["bundle_sha256"] = file_sha
                rec_json = json.dumps(rec, sort_keys=True)
                ledger_lines.append(rec_json)
                attempt_digests[f"{arm}::s{s}::{cid}::{tid}"] = sha256_bytes(rec_json.encode("utf-8"))
                per_arm_totals[arm] += st_a["elapsed_s"]

            _write_once_readonly(ledger_p, "\n".join(ledger_lines) + "\n")
            published_files.append(ledger_p)
            led_sha = sha256_file(ledger_p)

            prop_prov = proposal_provenance if proposal_provenance is not None else {
                "proposal_mode": "synthetic_callback_bound",
                "pool_sha256": sha256_bytes(b"synthetic_callback"),
                "top_k": EV3_TOP_K_PROPOSE,
            }
            rm_core = {
                "schema_version": "v9.5.2-g2-ev3-runner-manifest-v14",
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "panel_valid": True,
                "verifier_outage_count": 0,
                "proposal_provenance": prop_prov,
                "ev3_runner_script_sha256": runner_sha,
                "g2_registry_sha256": reg_sha,
                "verifier_script_sha256": verifier_sha,
                "ev3_attempt_ledger_path": str(ledger_p),
                "ev3_attempt_ledger_sha256": led_sha,
                "total_attempts": len(ledger_lines),
                "per_arm_total_elapsed_s": {a: round(v, 4) for a, v in per_arm_totals.items()},
                "attempt_record_digests": attempt_digests,
            }
            receipt_sha = sha256_bytes(json.dumps(rm_core, sort_keys=True).encode("utf-8"))
            _write_once_readonly(rm_p, json.dumps({**rm_core, "receipt_sha256": receipt_sha}, indent=2, sort_keys=True) + "\n")
            published_files.append(rm_p)
            rm_file_sha = sha256_file(rm_p)

            _write_once_readonly(results_p, json.dumps({
                "component_ids": cids,
                "target_outcomes_by_arm_seed": outcomes,
                "solve_replay_proofs": proofs,
                "ev3_attempt_ledger_sha256": led_sha,
                "ev3_runner_manifest_sha256": rm_file_sha,
            }, indent=2) + "\n")
            published_files.append(results_p)
            results_file_sha = sha256_file(results_p)

            handoff_core = {
                "schema_version": "v9.5.2-g2-ev3-receipt-handoff-v14",
                "created_utc": rm_core["created_utc"],
                "ev3_runner_script_sha256": runner_sha,
                "g2_registry_sha256": reg_sha,
                "verifier_script_sha256": verifier_sha,
                "ev3_runner_manifest_path": str(rm_p),
                "ev3_runner_manifest_file_sha256": rm_file_sha,
                "receipt_sha256": receipt_sha,
                "ev3_results_path": str(results_p),
                "ev3_results_file_sha256": results_file_sha,
                "ev3_attempt_ledger_path": str(ledger_p),
                "ev3_attempt_ledger_sha256": led_sha,
                "proposal_provenance": prop_prov,
            }
            handoff_sha = sha256_bytes(json.dumps(handoff_core, sort_keys=True).encode("utf-8"))
            created_dirs.extend(_mkdir_tracking(handoff_p.parent))
            _write_once_readonly(handoff_p, json.dumps({**handoff_core, "handoff_sha256": handoff_sha}, indent=2, sort_keys=True) + "\n")
            published_files.append(handoff_p)
        except Exception:
            for pf in reversed(published_files):
                try:
                    os.chmod(pf, 0o600)
                except OSError:
                    pass
                try:
                    os.unlink(pf)
                except OSError:
                    pass
            for d in reversed(created_dirs):
                try:
                    d.rmdir()
                except OSError:
                    pass
            raise
    finally:
        shutil.rmtree(staging_dir, ignore_errors=True)
    return results_p, rm_p, rm_file_sha


def compute_batch10_terminal_flags(
    comp_ok: bool, pc_rc: int, pc_to: bool, exp_ok: bool, det_ok: bool, direct_nanoda_rc: int, pn_to: bool
) -> tuple[bool, bool, str, list[str]]:
    """Exact 1-to-1 mirror of `compute_terminal_flags` in `run_v3_batch10_public_unseen.sh` (`G2-07` v13)."""
    if pc_to != (pc_rc == -124):
        raise ValueError(f"BATCH10_TIMEOUT_SENTINEL_MISMATCH: pc_to={pc_to} pc_rc={pc_rc}")
    if pn_to != (direct_nanoda_rc == -124):
        raise ValueError(f"BATCH10_TIMEOUT_SENTINEL_MISMATCH: pn_to={pn_to} direct_nanoda_rc={direct_nanoda_rc}")
    if pc_rc != 0 or pc_to:
        comp_ok = False
    reasons: list[str] = []
    if pc_to:
        reasons.append("pinned_comparator_timeout")
    elif not comp_ok:
        reasons.append("pinned_comparator_failed")
    if comp_ok and not exp_ok:
        reasons.append("export_failed")
    if comp_ok and exp_ok and not det_ok:
        reasons.append("export_determinism_failed")
    if comp_ok and exp_ok:
        if pn_to:
            reasons.append("direct_nanoda_timeout")
        elif direct_nanoda_rc != 0:
            reasons.append("direct_nanoda_failed")
    is_pass = bool(comp_ok and pc_rc == 0 and not pc_to and exp_ok and det_ok and direct_nanoda_rc == 0 and not pn_to and not reasons)
    term_outcome = "CERTIFIED_PASS" if is_pass else ("TIMEOUT" if (pc_to or pn_to) else "FAILED")
    return comp_ok, is_pass, term_outcome, reasons


def derive_panel_from_terminal_summaries(
    guard,
    batch10_summary_path: pathlib.Path | None = None,
    expected_batch10_summary_sha256: str | None = None,
    is_synthetic_fixture: bool = False,
) -> tuple[dict[str, list[str]], dict]:
    """Authenticate `owner_plan.v6.json` + `v3_batch8_25_summary.json` (and optional terminal Batch 10 summary JSON),
    validating COMPLETE terminal outcomes for ALL 9 planned Batch 10 candidates plus frozen `run_v3_batch10_public_unseen.sh`
    producer/env/tool pins, and excluding `ElementaryPositivity` (`sorryAx` witness def) fail-closed from EV3!
    """
    op = _read_verified_json_single_read(guard, OWNER_PLAN_V6_P, EXPECTED_OWNER_PLAN_V6_SHA256)
    fam_to_comp = {fid: c["component_id"] for c in op["family_components"] for fid in c["families"]}
    ch_to_comp: dict[str, str] = {}
    ch_registered_thms: dict[str, list[str]] = {}
    for ch in op["challenges"]:
        if ch["family_ids"]:
            comps = {fam_to_comp[fid] for fid in ch["family_ids"]}
            if len(comps) == 1:
                ch_to_comp[ch["challenge_id"]] = next(iter(comps))
                ch_registered_thms[ch["challenge_id"]] = list(ch["theorem_names"])

    b8 = _read_verified_json_single_read(guard, BATCH8_SUMMARY_P, EXPECTED_BATCH8_SUMMARY_SHA256)
    derived: dict[str, list[str]] = {}
    verified_runs: dict[str, dict] = {}
    excluded_non_standalone: dict[str, str] = {}

    def ingest_summary(summary_obj: dict, source_tag: str, require_complete_b10: bool = False):
        if require_complete_b10:
            if summary_obj.get("status") != "COMPLETED" or summary_obj.get("completed_all_planned_runs") is not True:
                raise ValueError(
                    f"BATCH10_SUMMARY_NOT_TERMINAL_COMPLETED: status={summary_obj.get('status')!r} "
                    f"completed_all_planned_runs={summary_obj.get('completed_all_planned_runs')!r}"
                )
            prod_sha = summary_obj.get("producer_script_sha256", "")
            # Always enforce the frozen constant SHA-256 of `run_v3_batch10_public_unseen.sh`!
            if prod_sha != EXPECTED_BATCH10_PRODUCER_SHA256 or not _is_nondegenerate_hex64(prod_sha):
                raise ValueError(f"BATCH10_SUMMARY_PRODUCER_SHA_MISMATCH: got {prod_sha!r} != {EXPECTED_BATCH10_PRODUCER_SHA256}")
            if COMPARATOR_RUNNER_P.exists() and sha256_file(COMPARATOR_RUNNER_P) != EXPECTED_BATCH10_PRODUCER_SHA256:
                raise ValueError("BATCH10_RUNNER_ON_DISK_SHA_DRIFT")
            env_pins = summary_obj.get("env_pins")
            if env_pins != EXPECTED_COMPARATOR_ENV_PINS:
                raise ValueError(f"BATCH10_SUMMARY_ENV_PINS_MISMATCH: got {env_pins!r}")
            top_git_commit = summary_obj.get("git_commit")
            if top_git_commit != EXPECTED_BATCH10_GIT_COMMIT:
                raise ValueError(f"BATCH10_SUMMARY_GIT_COMMIT_MISMATCH: {top_git_commit!r} != {EXPECTED_BATCH10_GIT_COMMIT!r}")
            top_raw_manifest_sha = summary_obj.get("raw_manifest_sha256")
            if not _is_nondegenerate_hex64(top_raw_manifest_sha):
                raise ValueError(f"BATCH10_SUMMARY_INVALID_RAW_MANIFEST_SHA256: {top_raw_manifest_sha!r}")
            tools = summary_obj.get("tools")
            if not isinstance(tools, dict):
                raise ValueError("BATCH10_SUMMARY_MISSING_TOOLS_BLOCK")
            for tname, exp_tsha in EXPECTED_COMPARATOR_TOOL_SHA256S.items():
                tmeta = tools.get(tname)
                if not isinstance(tmeta, dict) or tmeta.get("sha256") != exp_tsha:
                    raise ValueError(f"BATCH10_SUMMARY_TOOL_SHA_MISMATCH:{tname}")

            runs = summary_obj.get("runs")
            if not isinstance(runs, list):
                raise ValueError("BATCH10_SUMMARY_MISSING_RUNS_LIST")
            seen_ch: set[str] = set()
            for r in runs:
                if not isinstance(r, dict):
                    raise ValueError("BATCH10_SUMMARY_NON_DICT_RUN")
                ch_name = r.get("challenge")
                if not ch_name or ch_name in seen_ch:
                    raise ValueError(f"BATCH10_SUMMARY_DUPLICATE_OR_MISSING_CHALLENGE:{ch_name!r}")
                if ch_name not in BATCH10_EXPECTED_CANDIDATE_CHALLENGES:
                    raise ValueError(f"BATCH10_SUMMARY_UNPLANNED_CHALLENGE:{ch_name!r}")
                seen_ch.add(ch_name)

                # Per-row provenance MUST match top-level summary pins verbatim (`G2-07` v13)!
                if r.get("producer_script_sha256") != EXPECTED_BATCH10_PRODUCER_SHA256:
                    raise ValueError(f"BATCH10_RUN_PRODUCER_SHA_MISMATCH:{ch_name}")
                if r.get("git_commit") != top_git_commit:
                    raise ValueError(f"BATCH10_RUN_GIT_COMMIT_MISMATCH:{ch_name}")
                if r.get("raw_manifest_sha256") != top_raw_manifest_sha:
                    raise ValueError(f"BATCH10_RUN_RAW_MANIFEST_SHA_MISMATCH:{ch_name}")
                if r.get("env_pins") != EXPECTED_COMPARATOR_ENV_PINS:
                    raise ValueError(f"BATCH10_RUN_ENV_PINS_MISMATCH:{ch_name}")
                if r.get("tool_sha256s") != EXPECTED_COMPARATOR_TOOL_SHA256S:
                    raise ValueError(f"BATCH10_RUN_TOOL_SHAS_MISMATCH:{ch_name}")

                for bf in (
                    "pinned_comparator_ok", "pinned_comparator_timed_out", "export_ok",
                    "export_deterministic_verified", "direct_nanoda_timed_out", "certified_pass",
                ):
                    if not isinstance(r.get(bf), bool):
                        raise ValueError(f"BATCH10_RUN_MISSING_OR_NONBOOL_{bf.upper()}:{ch_name}")
                dn_rc = r.get("direct_nanoda_exit_code")
                pc_rc = r.get("pinned_comparator_exit_code")
                if isinstance(dn_rc, bool) or not isinstance(dn_rc, int) or isinstance(pc_rc, bool) or not isinstance(pc_rc, int):
                    raise ValueError(f"BATCH10_RUN_MISSING_INT_EXIT_CODES:{ch_name}")
                _validate_finite_nonneg(r.get("elapsed_s"), f"batch10_run[{ch_name}].elapsed_s")
                thms_r = r.get("theorem_names")
                if not isinstance(thms_r, list) or set(thms_r) != set(ch_registered_thms.get(ch_name, [])):
                    raise ValueError(f"BATCH10_RUN_THEOREM_NAMES_MISMATCH:{ch_name}:{thms_r!r}")
                npr = r.get("nonpass_reasons")
                if not isinstance(npr, list) or not all(isinstance(x, str) and x for x in npr):
                    raise ValueError(f"BATCH10_RUN_MISSING_OR_INVALID_NONPASS_REASONS:{ch_name}:{npr!r}")

                comp_ok = r["pinned_comparator_ok"]
                pc_to = r["pinned_comparator_timed_out"]
                exp_ok = r["export_ok"]
                det_ok = r["export_deterministic_verified"]
                pn_to = r["direct_nanoda_timed_out"]
                if not (comp_ok and exp_ok):
                    if det_ok is not False or dn_rc != -1 or pn_to is not False:
                        raise ValueError(f"BATCH10_RUN_INCONSISTENT_DOWNSTREAM_FIELDS:{ch_name}")
                else:
                    if not _is_nondegenerate_hex64(r.get("export_sha256")):
                        raise ValueError(f"BATCH10_RUN_INVALID_EXPORT_SHA256:{ch_name}")

                exp_comp_ok, exp_cert, exp_term, exp_reasons = compute_batch10_terminal_flags(
                    comp_ok, pc_rc, pc_to, exp_ok, det_ok, dn_rc, pn_to
                )
                if (
                    comp_ok != exp_comp_ok
                    or r["certified_pass"] != exp_cert
                    or r.get("terminal_outcome") != exp_term
                    or npr != exp_reasons
                ):
                    raise ValueError(
                        f"BATCH10_RUN_TERMINAL_CONTRACT_MISMATCH:{ch_name}: "
                        f"got=({comp_ok},{r['certified_pass']},{r.get('terminal_outcome')},{npr}) "
                        f"expected=({exp_comp_ok},{exp_cert},{exp_term},{exp_reasons})"
                    )

            missing_planned = sorted(BATCH10_EXPECTED_CANDIDATE_CHALLENGES - seen_ch)
            if missing_planned:
                raise ValueError(f"BATCH10_SUMMARY_TRUNCATED_MISSING_PLANNED_CHALLENGES:{missing_planned}")

        for r in summary_obj.get("runs", []):
            ch = r.get("challenge")
            if ch in EXCLUDED_NON_STANDALONE_PUBLIC_CHALLENGES:
                excluded_non_standalone[ch] = EXCLUDED_NON_STANDALONE_PUBLIC_CHALLENGES[ch]
                continue
            cid = ch_to_comp.get(ch)
            if cid not in MODE_A_ELIGIBLE_PUBLIC_TARGETS_10:
                continue
            if not (
                r.get("pinned_comparator_ok") is True
                and r.get("direct_nanoda_exit_code") == 0
                and r.get("export_deterministic_verified") is True
                and (not require_complete_b10 or r.get("pinned_comparator_exit_code") == 0)
            ):
                continue
            exp_sha = r.get("export_sha256", "")
            if not _is_nondegenerate_hex64(exp_sha):
                raise ValueError(f"SUMMARY_PASSING_RUN_MISSING_VALID_EXPORT_SHA256[{source_tag}]: {ch}")
            thms = list(r.get("theorem_names", []))
            if not thms or set(thms) != set(ch_registered_thms.get(ch, [])):
                raise ValueError(f"SUMMARY_THEOREM_MISMATCH[{source_tag}]: {ch} -> {thms}")
            cur = derived.setdefault(cid, [])
            for t in thms:
                if t not in cur:
                    cur.append(t)
            verified_runs[ch] = {"source": source_tag, "component_id": cid, "theorem_names": thms, "export_sha256": exp_sha}

    ingest_summary(b8, "batch8", require_complete_b10=False)
    b8_derived_sorted = {k: sorted(v) for k, v in derived.items()}
    if b8_derived_sorted != {k: sorted(v) for k, v in MODE_B_BATCH8_PUBLIC_TARGETS.items()}:
        raise ValueError(f"BATCH8_DERIVED_PANEL_MISMATCH: {b8_derived_sorted}")

    b10_sha_verified = None
    if batch10_summary_path is not None:
        b10_p = resolve_cross_os_path(batch10_summary_path)
        if not is_synthetic_fixture:
            if os.path.normcase(os.path.realpath(str(b10_p))) != os.path.normcase(os.path.realpath(str(BATCH10_SUMMARY_P))):
                raise ValueError(f"PRODUCTION_MODE_A_MUST_USE_PINNED_BATCH10_SUMMARY_PATH: {b10_p} != {BATCH10_SUMMARY_P}")
        if not _is_nondegenerate_hex64(expected_batch10_summary_sha256):
            raise ValueError("BATCH10_SUMMARY_MISSING_VALID_64HEX_SHA256")
        b10_obj = _read_verified_json_single_read(guard, b10_p, expected_batch10_summary_sha256)
        b10_sha_verified = expected_batch10_summary_sha256
        ingest_summary(b10_obj, "batch10", require_complete_b10=True)

    derived_sorted = {k: sorted(v) for k, v in sorted(derived.items())}
    audit = {
        "owner_plan_v6_sha256": EXPECTED_OWNER_PLAN_V6_SHA256,
        "batch8_summary_sha256": EXPECTED_BATCH8_SUMMARY_SHA256,
        "batch10_summary_sha256": b10_sha_verified,
        "excluded_non_standalone_challenges": excluded_non_standalone,
        "derived_component_count": len(derived_sorted),
        "derived_target_count": sum(len(v) for v in derived_sorted.values()),
        "verified_terminal_challenges": sorted(verified_runs.keys()),
    }
    return derived_sorted, audit


def verify_ev3_solve_replay_evidence(
    guard,
    norm_ev3: dict[str, dict[int, dict[str, dict[str, int]]]],
    solve_replay_proofs: dict,
    ckpt_registry: dict,
    replay_verifier_fn=replay_proof_bundle_in_lean4341,
    target_specs: dict[str, dict[str, str]] | None = None,
    expected_challenge_scope: str = "evaluator_ev3",
) -> tuple[dict, dict[tuple[str, int, str, str], dict]]:
    """Verify every `solve == 1` bundle against its EXACT registered theorem/challenge spec, enforce the SINGLE
    SHARED verifier replay contract (`verifier_proof_tactic`, `retrieved_premises_used_in_proof`, canonical hashes,
    explicit `used_axioms`) on EVERY bundle (including cache hits), and independently replay via `replay_verifier_fn`!
    """
    specs_map = target_specs if target_specs is not None else PUBLIC_EV3_TARGET_SPECS
    if not isinstance(solve_replay_proofs, dict):
        raise ValueError("EV3_SOLVE_REPLAY_EVIDENCE_INVALID: solve_replay_proofs must be a dict")
    v_script_p = VERIFIER_V3_SCRIPT_P if VERIFIER_V3_SCRIPT_P.is_file() else (pathlib.Path(__file__).resolve().parent / "g2_stripped_lean_verifier_v3.py")
    pinned_verifier_sha = sha256_file(v_script_p)
    if pinned_verifier_sha != EXPECTED_VERIFIER_V3_SHA256:
        raise ValueError(f"PINNED_VERIFIER_V3_SHA256_MISMATCH: {pinned_verifier_sha} != {EXPECTED_VERIFIER_V3_SHA256}")
    ckpt_sha_by_arm_seed = {
        (c["arm"], parse_exact_seed(c["seed"], f"ckpt:{c['arm']}")): c["weights_sha256"]
        for c in ckpt_registry["checkpoints"]
    }
    verified_solves = 0
    verified_bundle_digests: list[str] = []
    verified_bundles_by_key: dict[tuple[str, int, str, str], dict] = {}
    replayed_proof_cache: dict[tuple, dict] = {}
    distinct_theorem_proof_sigs: set[tuple] = set()

    for arm in ALL_EVAL_ARMS:
        arm_proofs = solve_replay_proofs.get(arm, {})
        for s in SEEDS:
            seed_proofs = arm_proofs.get(str(s), arm_proofs.get(s, {}))
            expected_ckpt_sha = ckpt_sha_by_arm_seed[(arm, s)]
            for cid, tmap in norm_ev3[arm][s].items():
                for tid, val in tmap.items():
                    if val == 1:
                        if tid not in specs_map or specs_map[tid]["component_id"] != cid:
                            raise ValueError(f"EV3_UNREGISTERED_PUBLIC_TARGET: ({cid}, {tid})")
                        exp_spec = specs_map[tid]
                        if not isinstance(seed_proofs, dict) or tid not in seed_proofs:
                            raise ValueError(f"EV3_SOLVE_REPLAY_EVIDENCE_MISSING: ({arm}, s{s}, {cid}, {tid})")
                        pr = seed_proofs[tid]
                        if not isinstance(pr, dict):
                            raise ValueError(f"EV3_SOLVE_REPLAY_EVIDENCE_INVALID: non-dict proof for {tid}")
                        bsha = pr.get("bundle_sha256", "")
                        if not _is_nondegenerate_hex64(bsha):
                            raise ValueError(f"EV3_SOLVE_REPLAY_BUNDLE_SHA_INVALID: ({arm}, s{s}, {tid})")
                        bpath_raw = pr.get("bundle_path")
                        if not bpath_raw:
                            raise ValueError(f"EV3_SOLVE_REPLAY_MISSING_BUNDLE_PATH: ({arm}, s{s}, {tid})")
                        bundle_p = resolve_cross_os_path(bpath_raw)
                        raw_bundle_bytes = _read_verified_bytes_single_read(guard, bundle_p, bsha)
                        bundle = json.loads(raw_bundle_bytes.decode("utf-8"))

                        # 1. Explicit `used_axioms` list (`<= STD_AXIOMS`, `== admit_axioms`)
                        axioms = bundle.get("used_axioms")
                        if not isinstance(axioms, list) or not all(isinstance(a, str) and a in STD_AXIOMS for a in axioms):
                            raise ValueError(f"EV3_BUNDLE_MISSING_OR_INVALID_USED_AXIOMS: ({arm}, s{s}, {tid}) got {axioms!r}")

                        # 2. Strict binding to the EXACT registered public theorem & challenge .lean SHA-256!
                        if (
                            bundle.get("theorem_name") != tid
                            or bundle.get("challenge_id") != exp_spec["challenge_id"]
                            or bundle.get("challenge_lean_relpath") != exp_spec["challenge_lean_relpath"]
                            or bundle.get("challenge_lean_sha256") != exp_spec["challenge_lean_sha256"]
                            or bundle.get("challenge_scope") != expected_challenge_scope
                        ):
                            raise ValueError(
                                f"EV3_BUNDLE_THEOREM_OR_CHALLENGE_MISMATCH: ({arm}, s{s}, {tid}) "
                                f"got thm={bundle.get('theorem_name')!r} rel={bundle.get('challenge_lean_relpath')!r}"
                            )

                        # 3. Enforce SINGLE SHARED verifier replay contract (`verifier_proof_tactic` & `retrieved_premises_used_in_proof`)!
                        canonical_core_sha = sha256_bytes(
                            json.dumps({k: v for k, v in bundle.items() if k != "bundle_sha256"}, sort_keys=True).encode("utf-8")
                        )
                        proposed = bundle.get("proposed_premises")
                        ret_used = bundle.get("retrieved_premises_used_in_proof")
                        if not isinstance(proposed, list) or not isinstance(ret_used, list):
                            raise ValueError(f"EV3_BUNDLE_MISSING_PREMISES_OR_RETRIEVED_USED: ({arm}, s{s}, {tid})")
                        t_str = bundle.get("target_type_str", "")
                        p_str = bundle.get("proof_tactic_str", "")
                        if (
                            bundle.get("bundle_sha256") != canonical_core_sha
                            or not (isinstance(t_str, str) and t_str.strip())
                            or bundle.get("target_type_sha256") != sha256_bytes(t_str.encode("utf-8"))
                            or not (isinstance(p_str, str) and p_str.strip())
                            or bundle.get("proof_tactic_sha256") != sha256_bytes(p_str.encode("utf-8"))
                            or p_str != verifier_proof_tactic(proposed)
                        ):
                            raise ValueError(f"EV3_BUNDLE_REPLAY_CONTRACT_VIOLATION: ({arm}, s{s}, {tid}) -> {bundle_p}")

                        # 4. Arm / exact seed / checkpoint / verifier pin / status checks
                        if (
                            bundle.get("arm") != arm
                            or parse_exact_seed(bundle.get("seed"), f"bundle:{tid}") != s
                            or bundle.get("component_id") != cid
                            or bundle.get("target_id") != tid
                            or bundle.get("checkpoint_weights_sha256") != expected_ckpt_sha
                            or bundle.get("verifier_script_sha256") != pinned_verifier_sha
                            or bundle.get("pinned_mathlib_olean_sha256") != PINNED_MATHLIB_TUPLE_OLEAN_SHA256
                            or bundle.get("verifier_status") != "ADMITTED_KERNEL_VERIFIED"
                            or bundle.get("replay_verified") is not True
                            or bundle.get("lean_exit_code") != 0
                            or bundle.get("admit_axioms") != axioms
                        ):
                            raise ValueError(f"EV3_ON_DISK_BUNDLE_CONTENT_INVALID: ({arm}, s{s}, {cid}, {tid}) -> {bundle_p}")
                        _validate_finite_nonneg(bundle.get("elapsed_s"), f"bundle[{arm},s{s},{tid}].elapsed_s")

                        # 5. Replay keyed by `(thm_proof_sig, bundle["bundle_sha256"])` so EVERY distinct bundle
                        # (e.g., distinct seeds solving the same theorem) is independently snapshotted & replayed!
                        thm_proof_sig = (
                            tuple(bundle.get("stripped_imports_only", [])),
                            exp_spec["challenge_lean_relpath"],
                            exp_spec["challenge_lean_sha256"],
                            expected_challenge_scope,
                            tid,
                            bundle["target_type_sha256"],
                            bundle["proof_tactic_sha256"],
                            tuple(proposed),
                            tuple(ret_used),
                            tuple(axioms),
                            bundle.get("admit_used_mathlib_theorems_sha256"),
                            bundle.get("admit_used_mathlib_theorems_count"),
                        )
                        replay_sig = (thm_proof_sig, bundle["bundle_sha256"])
                        if replay_sig not in replayed_proof_cache:
                            # Replay ONLY an immutable private snapshot of the exact single-read authenticated bytes
                            # (NEVER let the verifier reopen the mutable original pathname!)
                            snap_dir = pathlib.Path(tempfile.mkdtemp(prefix="ev3_replay_snap_"))
                            try:
                                snap_p = snap_dir / "verified_bundle.json"
                                fd = os.open(str(snap_p), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o400)
                                try:
                                    view = memoryview(raw_bundle_bytes)
                                    w = 0
                                    while w < len(raw_bundle_bytes):
                                        n = os.write(fd, view[w:])
                                        if n <= 0:
                                            raise OSError("SHORT_WRITE_REPLAY_SNAPSHOT")
                                        w += n
                                    os.fsync(fd)
                                finally:
                                    os.close(fd)
                                replayed_proof_cache[replay_sig] = replay_verifier_fn(snap_p)
                            finally:
                                shutil.rmtree(snap_dir, ignore_errors=True)
                        rep = replayed_proof_cache[replay_sig]
                        if (
                            rep.get("ok") is not True
                            or rep.get("status") != "REPLAY_EXACT_MATCH"
                            or rep.get("bundle_sha256") != bundle["bundle_sha256"]
                            or rep.get("axioms") != axioms
                            or rep.get("retrieved_premises_used_in_proof") != ret_used
                        ):
                            raise ValueError(f"EV3_REPLAY_VERIFICATION_FAILED: ({arm}, s{s}, {tid}) rep={rep}")
                        distinct_theorem_proof_sigs.add(thm_proof_sig)
                        verified_solves += 1
                        verified_bundle_digests.append(bsha)
                        verified_bundles_by_key[(arm, s, cid, tid)] = {
                            "bundle_sha256": bsha,
                            "elapsed_s": float(bundle["elapsed_s"]),
                            "proposed_premises_sha256": sha256_bytes(json.dumps(proposed, separators=(",", ":")).encode("utf-8")),
                        }
    audit = {
        "all_solve_indicators_registered_theorem_bound_and_replayed": True,
        "verified_positive_solve_proofs": verified_solves,
        "distinct_theorem_proofs_replayed": len(distinct_theorem_proof_sigs),
        "distinct_bundles_replayed": len(replayed_proof_cache),
        "verified_bundle_digests_sha256": sha256_bytes("\n".join(sorted(verified_bundle_digests)).encode("utf-8")),
    }
    return audit, verified_bundles_by_key


def load_authenticated_harvest_timings(
    guard,
    ckpt_registry: dict,
    is_synthetic_fixture: bool = False,
) -> tuple[dict[str, float], dict[str, float], float]:
    hm_path_raw = ckpt_registry.get("harvest_manifest_path")
    hm_sha = ckpt_registry.get("harvest_manifest_sha256", "")
    if not hm_path_raw or not _is_nondegenerate_hex64(hm_sha):
        raise ValueError("COST_RECONCILIATION_ERROR: registry missing authenticated harvest_manifest_path/sha256")
    hm_p = resolve_cross_os_path(hm_path_raw)
    if not is_synthetic_fixture:
        assert_within_dir(hm_p, HARVEST_OUT_ROOT, label="evaluator_harvest_manifest")
    hman = _read_verified_json_single_read(guard, hm_p, hm_sha)
    if not hman.get("harvest_valid"):
        raise ValueError("COST_RECONCILIATION_ERROR: harvest_manifest is not harvest_valid=True")
    if not is_synthetic_fixture and hman.get("harvester_script_sha256") != sha256_file(ROLE1_SCRIPT_P):
        raise ValueError("COST_RECONCILIATION_ERROR: harvest_manifest harvester_script_sha256 mismatch")

    sh_raw = hman.get("shared_overhead", {})
    if "no_premises_baseline_wall_s" not in sh_raw:
        raise ValueError("COST_RECONCILIATION_ERROR: harvest_manifest missing shared_overhead.no_premises_baseline_wall_s")
    shared_overhead = {
        "no_premises_baseline_wall_s": _validate_finite_nonneg(
            sh_raw["no_premises_baseline_wall_s"], "harvest_manifest.shared_overhead.no_premises_baseline_wall_s"
        )
    }

    harvest_by_arm: dict[str, float] = {a: 0.0 for a in ALL_EVAL_ARMS}
    for arm in ("G2-G1-VER", "G2-SYM-VER", "G2-G0-VER"):
        for s in SEEDS:
            entry = hman["verified_arms"][f"{arm}::s{s}"]
            harvest_by_arm[arm] += _validate_finite_nonneg(entry["arm_harvest_wall_s"], f"harvest[{arm}::s{s}].arm_harvest_wall_s")
    for s in SEEDS:
        u_entry = hman["unver_blind_streams"][str(s)]
        harvest_by_arm["G2-G1-UNVER"] += _validate_finite_nonneg(u_entry["arm_harvest_wall_s"], f"harvest[G2-G1-UNVER::s{s}].arm_harvest_wall_s")
    harvest_by_arm["G1-COMPUTE-MATCHED"] = 0.0
    harvest_by_arm["G1-FROZEN"] = 0.0

    if "shared_g1_rank_reused_by_unver_wall_s" not in sh_raw:
        raise ValueError("COST_RECONCILIATION_ERROR: harvest_manifest missing shared_g1_rank_reused_by_unver_wall_s")
    reused_g1_rank_s = _validate_finite_nonneg(
        sh_raw["shared_g1_rank_reused_by_unver_wall_s"], "harvest_manifest.shared_g1_rank_reused_by_unver_wall_s"
    )
    if reused_g1_rank_s > min(harvest_by_arm["G2-G1-VER"], harvest_by_arm["G2-G1-UNVER"]) + 1e-6:
        raise ValueError("COST_RECONCILIATION_ERROR: reused_g1_rank_wall_s exceeds G2-G1-VER or G2-G1-UNVER harvest wall time")
    return {a: round(v, 4) for a, v in harvest_by_arm.items()}, shared_overhead, round(reused_g1_rank_s, 4)


def load_authenticated_ev3_attempt_ledger(
    guard,
    ev3_runner_manifest_path: pathlib.Path,
    expected_runner_manifest_sha256: str,
    g2_registry_path: pathlib.Path,
    ckpt_registry: dict,
    norm_ev3_outcomes: dict[str, dict[int, dict[str, dict[str, int]]]],
    verified_bundles_by_key: dict[tuple[str, int, str, str], dict],
    results_claimed_ledger_sha256: str | None = None,
    is_synthetic_fixture: bool = False,
    ev3_receipt_handoff_path: pathlib.Path | None = None,
    verifier_script_path: pathlib.Path | None = None,
    results_file_sha256: str | None = None,
) -> dict[str, float]:
    """Authenticate the COMPLETE EV3 attempt ledger (BOTH positive AND failed attempts!) against the independently
    pinned `expected_runner_manifest_sha256`, optional independent `ev3_receipt_handoff.json`, AND Role 3's
    producer-stamped `ev3_runner_manifest.json` (`G2-07` & `G2-11` v12)!
    """
    if not _is_nondegenerate_hex64(expected_runner_manifest_sha256):
        raise ValueError("EV3_RUNNER_MANIFEST_MISSING_EXPECTED_SHA256")
    rm_p = resolve_cross_os_path(ev3_runner_manifest_path)
    if not is_synthetic_fixture:
        if os.path.normcase(os.path.realpath(str(rm_p))) != os.path.normcase(os.path.realpath(str(EV3_RUNNER_MANIFEST_P))):
            raise ValueError(f"PRODUCTION_EV3_RECEIPT_MUST_BE_PINNED_PATH: {rm_p} != {EV3_RUNNER_MANIFEST_P}")
    rm = _read_verified_json_single_read(guard, rm_p, expected_runner_manifest_sha256)

    pinned_runner_sha = sha256_file(pathlib.Path(__file__))
    v_script_p = resolve_cross_os_path(verifier_script_path) if verifier_script_path is not None else VERIFIER_V3_SCRIPT_P
    pinned_verifier_sha = sha256_file(v_script_p)
    if pinned_verifier_sha != EXPECTED_VERIFIER_V3_SHA256:
        raise ValueError(f"PINNED_VERIFIER_V3_SHA256_MISMATCH: {pinned_verifier_sha} != {EXPECTED_VERIFIER_V3_SHA256}")
    reg_disk_sha = guard.sha256_guarded(g2_registry_path)

    if rm.get("panel_valid") is not True or rm.get("verifier_outage_count") != 0:
        raise ValueError(f"EV3_RUNNER_MANIFEST_PANEL_INVALID_OR_OUTAGES: panel_valid={rm.get('panel_valid')!r} outages={rm.get('verifier_outage_count')!r}")
    pprov = rm.get("proposal_provenance")
    if not isinstance(pprov, dict) or not _is_nondegenerate_hex64(pprov.get("pool_sha256", "")):
        raise ValueError("EV3_RUNNER_MANIFEST_MISSING_PROPOSAL_PROVENANCE")
    if not is_synthetic_fixture and pprov.get("proposal_mode") != "production_checkpoint_backed_biencoder":
        raise ValueError(f"EV3_RUNNER_MANIFEST_NON_PRODUCTION_PROPOSER: {pprov.get('proposal_mode')!r}")

    if rm.get("ev3_runner_script_sha256") != pinned_runner_sha:
        raise ValueError(f"EV3_RUNNER_MANIFEST_ISSUER_SHA_MISMATCH: {rm.get('ev3_runner_script_sha256')} != {pinned_runner_sha}")
    recomp_receipt = sha256_bytes(json.dumps({k: v for k, v in rm.items() if k != "receipt_sha256"}, sort_keys=True).encode("utf-8"))
    if rm.get("receipt_sha256") != recomp_receipt:
        raise ValueError("EV3_RUNNER_MANIFEST_SELF_RECEIPT_SHA_MISMATCH")
    if rm.get("g2_registry_sha256") != reg_disk_sha:
        raise ValueError(f"EV3_RUNNER_MANIFEST_REGISTRY_SHA_MISMATCH: {rm.get('g2_registry_sha256')} != {reg_disk_sha}")
    if rm.get("verifier_script_sha256") != pinned_verifier_sha:
        raise ValueError("EV3_RUNNER_MANIFEST_VERIFIER_SHA_MISMATCH")

    effective_handoff_p = ev3_receipt_handoff_path
    if effective_handoff_p is None and not is_synthetic_fixture:
        effective_handoff_p = EVAL_PANELS_ROOT / "ev3_receipt_handoff.json"
    if effective_handoff_p is not None:
        hp = resolve_cross_os_path(effective_handoff_p)
        if not is_synthetic_fixture:
            assert_within_dir(hp, EVAL_PANELS_ROOT, label="production_ev3_receipt_handoff")
        h_obj = guard.read_json(hp)
        recomp_h = sha256_bytes(json.dumps({k: v for k, v in h_obj.items() if k != "handoff_sha256"}, sort_keys=True).encode("utf-8"))
        if h_obj.get("handoff_sha256") != recomp_h:
            raise ValueError("EV3_RECEIPT_HANDOFF_SELF_SHA_MISMATCH")
        if (
            h_obj.get("ev3_runner_manifest_file_sha256") != expected_runner_manifest_sha256
            or h_obj.get("receipt_sha256") != rm["receipt_sha256"]
            or h_obj.get("ev3_runner_script_sha256") != pinned_runner_sha
            or h_obj.get("g2_registry_sha256") != reg_disk_sha
            or h_obj.get("verifier_script_sha256") != pinned_verifier_sha
            or h_obj.get("ev3_attempt_ledger_sha256") != rm.get("ev3_attempt_ledger_sha256")
            or (results_file_sha256 is not None and h_obj.get("ev3_results_file_sha256") != results_file_sha256)
        ):
            raise ValueError("EV3_RECEIPT_HANDOFF_BINDING_MISMATCH")

    authoritative_ledger_sha = rm.get("ev3_attempt_ledger_sha256", "")
    if not _is_nondegenerate_hex64(authoritative_ledger_sha):
        raise ValueError("EV3_RUNNER_MANIFEST_INVALID_LEDGER_SHA256")
    if results_claimed_ledger_sha256 is not None and results_claimed_ledger_sha256 != authoritative_ledger_sha:
        raise ValueError(
            f"EV3_ATTEMPT_LEDGER_SHA_DISAGREES_WITH_RUNNER_MANIFEST: results={results_claimed_ledger_sha256} "
            f"!= runner_manifest={authoritative_ledger_sha}"
        )

    lp = resolve_cross_os_path(rm["ev3_attempt_ledger_path"])
    if not is_synthetic_fixture:
        assert_within_dir(lp, EVAL_PANELS_ROOT, label="production_ev3_attempt_ledger")
    raw = _read_verified_bytes_single_read(guard, lp, authoritative_ledger_sha).decode("utf-8")

    per_attempt_digests = rm.get("attempt_record_digests")
    per_arm_expected_s = rm.get("per_arm_total_elapsed_s")
    if not isinstance(per_attempt_digests, dict) or not isinstance(per_arm_expected_s, dict):
        raise ValueError("EV3_RUNNER_MANIFEST_MISSING_DIGESTS_OR_TOTALS")

    ckpt_sha_by_arm_seed = {
        (c["arm"], parse_exact_seed(c["seed"], f"ckpt:{c['arm']}")): c["weights_sha256"]
        for c in ckpt_registry["checkpoints"]
    }
    expected_keys = {
        (arm, s, cid, tid)
        for arm in ALL_EVAL_ARMS
        for s in SEEDS
        for cid, tmap in norm_ev3_outcomes[arm][s].items()
        for tid in tmap
    }
    seen_keys: set[tuple[str, int, str, str]] = set()
    totals: dict[str, float] = {a: 0.0 for a in ALL_EVAL_ARMS}

    for ln in raw.splitlines():
        if not ln.strip():
            continue
        rec = json.loads(ln)
        arm = rec.get("arm")
        s = parse_exact_seed(rec.get("seed"), f"attempt:{arm}")
        cid = rec.get("component_id")
        tid = rec.get("target_id")
        key = (arm, s, cid, tid)
        dkey = f"{arm}::s{s}::{cid}::{tid}"
        if key not in expected_keys or key in seen_keys:
            raise ValueError(f"EV3_ATTEMPT_LEDGER_UNEXPECTED_OR_DUPLICATE_KEY: {key}")
        seen_keys.add(key)

        rec_sha = sha256_bytes(json.dumps(rec, sort_keys=True).encode("utf-8"))
        if per_attempt_digests.get(dkey) != rec_sha:
            raise ValueError(f"EV3_ATTEMPT_RECORD_DIGEST_MISMATCH_VS_RUNNER_MANIFEST: {dkey}")

        if rec.get("checkpoint_weights_sha256") != ckpt_sha_by_arm_seed[(arm, s)]:
            raise ValueError(f"EV3_ATTEMPT_LEDGER_CKPT_SHA_MISMATCH: {key}")
        if rec.get("verifier_script_sha256") != pinned_verifier_sha:
            raise ValueError(f"EV3_ATTEMPT_LEDGER_VERIFIER_SHA_MISMATCH: {key}")
        if not _is_nondegenerate_hex64(rec.get("proposed_premises_sha256", "")):
            raise ValueError(f"EV3_ATTEMPT_LEDGER_MISSING_PROPOSED_PREMISES_SHA: {key}")
        # Cross-check EVERY attempt (pass AND fail!) against its immutable on-disk admit spec!
        admit_sp_raw = rec.get("admit_spec_path")
        admit_sp_sha = rec.get("admit_spec_sha256", "")
        if not admit_sp_raw or not _is_nondegenerate_hex64(admit_sp_sha):
            raise ValueError(f"EV3_ATTEMPT_LEDGER_MISSING_ADMIT_SPEC_BINDING: {key}")
        admit_sp = resolve_cross_os_path(admit_sp_raw)
        if not is_synthetic_fixture:
            assert_within_dir(admit_sp, EVAL_PANELS_ROOT, label="production_ev3_admit_spec")
        sp_obj = _read_verified_json_single_read(guard, admit_sp, admit_sp_sha)
        if (
            sp_obj.get("target_id") != tid
            or sp_obj.get("theorem_name") != tid
            or not isinstance(sp_obj.get("proposed_premises"), list)
        ):
            raise ValueError(f"EV3_ATTEMPT_SPEC_SCHEMA_MISMATCH: {key}")
        spec_prop_sha = sha256_bytes(json.dumps(sp_obj["proposed_premises"], separators=(",", ":")).encode("utf-8"))
        if spec_prop_sha != rec["proposed_premises_sha256"]:
            raise ValueError(f"EV3_ATTEMPT_SPEC_PREMISES_MISMATCH: {key}")
        solved = rec.get("solved")
        if isinstance(solved, bool) or solved not in (0, 1) or solved != norm_ev3_outcomes[arm][s][cid][tid]:
            raise ValueError(f"EV3_ATTEMPT_LEDGER_SOLVED_MISMATCH: {key}")
        v_st = rec.get("verifier_status")
        o_kind = rec.get("attempt_outcome_kind")
        if solved == 1:
            if v_st != ADMIT_VALID_SOLVED_STATUS or o_kind != "VERIFIED_ADMITTED":
                raise ValueError(f"EV3_ATTEMPT_LEDGER_INVALID_OR_OUTAGE_VERIFIER_STATUS: {key} status={v_st!r} kind={o_kind!r}")
        else:
            if v_st not in ADMIT_VALID_UNSOLVED_STATUSES or o_kind != v_st:
                raise ValueError(f"EV3_ATTEMPT_LEDGER_INVALID_OR_OUTAGE_VERIFIER_STATUS: {key} status={v_st!r} kind={o_kind!r}")
        elapsed_s = _validate_finite_nonneg(rec.get("elapsed_s"), f"attempt_ledger[{key}].elapsed_s")
        if solved == 1:
            binfo = verified_bundles_by_key.get(key)
            if (
                binfo is None
                or rec.get("bundle_sha256") != binfo["bundle_sha256"]
                or abs(elapsed_s - binfo["elapsed_s"]) > 1e-6
                or rec.get("proposed_premises_sha256") != binfo["proposed_premises_sha256"]
            ):
                raise ValueError(f"EV3_ATTEMPT_LEDGER_BUNDLE_TIMING_MISMATCH: {key}")
        totals[arm] += elapsed_s

    if seen_keys != expected_keys or len(per_attempt_digests) != len(expected_keys):
        raise ValueError(f"EV3_ATTEMPT_LEDGER_INCOMPLETE: got {len(seen_keys)} != expected {len(expected_keys)}")
    for arm in ALL_EVAL_ARMS:
        exp_arm_s = _validate_finite_nonneg(per_arm_expected_s.get(arm), f"runner_manifest.per_arm_total_elapsed_s[{arm}]")
        if abs(round(totals[arm], 4) - round(exp_arm_s, 4)) > 1e-4:
            raise ValueError(f"EV3_RUNNER_MANIFEST_ARM_TOTAL_MISMATCH[{arm}]: ledger={totals[arm]} != manifest={exp_arm_s}")
    return {a: round(v, 4) for a, v in totals.items()}


def reconcile_pipeline_costs(
    shared_overhead: dict,
    harvest_arm_wall_s: dict[str, float],
    reused_g1_rank_wall_s: float,
    ckpt_registry: dict,
    dm_eval_arm_wall_s: dict[str, float],
    ev3_eval_arm_wall_s: dict[str, float],
    norm_ev3_outcomes: dict[str, dict[int, dict[str, dict[str, int]]]],
) -> dict:
    if not isinstance(shared_overhead, dict) or not shared_overhead:
        raise ValueError("COST_RECONCILIATION_ERROR: shared_overhead must be a non-empty dict")
    shared_timing_keys = [k for k in shared_overhead.keys() if isinstance(k, str) and k.endswith("_wall_s")]
    if not shared_timing_keys:
        raise ValueError("COST_RECONCILIATION_ERROR: shared_overhead must contain at least one '*_wall_s' timing key")
    shared_clean = {k: round(_validate_finite_nonneg(shared_overhead[k], f"shared_overhead[{k}]"), 4) for k in shared_timing_keys}
    shared_total_s = round(sum(shared_clean.values()), 4)
    reused_s = _validate_finite_nonneg(reused_g1_rank_wall_s, "reused_g1_rank_wall_s")

    train_wall_by_arm: dict[str, float] = {arm: 0.0 for arm in ALL_EVAL_ARMS}
    for entry in ckpt_registry["checkpoints"]:
        arm = entry["arm"]
        if "arm_train_wall_s" not in entry:
            raise ValueError(f"COST_RECONCILIATION_ERROR: registry missing arm_train_wall_s for {arm} s{entry.get('seed')}")
        train_wall_by_arm[arm] += _validate_finite_nonneg(entry["arm_train_wall_s"], f"registry[{arm},s{entry['seed']}].arm_train_wall_s")

    arm_table = {}
    sum_arm_standalone = 0.0
    sum_harvest_standalone = 0.0
    for arm in ALL_EVAL_ARMS:
        if arm not in harvest_arm_wall_s or arm not in dm_eval_arm_wall_s or arm not in ev3_eval_arm_wall_s:
            raise ValueError(f"COST_RECONCILIATION_ERROR: missing timing stage for {arm}")
        h_s = _validate_finite_nonneg(harvest_arm_wall_s[arm], f"harvest_arm_wall_s[{arm}]")
        t_s = _validate_finite_nonneg(train_wall_by_arm[arm], f"train_wall_by_arm[{arm}]")
        d_s = _validate_finite_nonneg(dm_eval_arm_wall_s[arm], f"dm_eval_arm_wall_s[{arm}]")
        e_s = _validate_finite_nonneg(ev3_eval_arm_wall_s[arm], f"ev3_eval_arm_wall_s[{arm}]")
        excl_s = round(h_s + t_s + d_s + e_s, 4)
        incl_shared_once_s = round(excl_s + shared_total_s, 4)
        sum_arm_standalone += excl_s
        sum_harvest_standalone += h_s
        solves = sum(
            val
            for s in SEEDS
            for t_map in norm_ev3_outcomes[arm][s].values()
            for val in t_map.values()
        )
        arm_table[arm] = {
            "harvest_wall_s_from_role1_manifest": round(h_s, 4),
            "train_wall_s_from_registry": round(t_s, 4),
            "dm_eval_wall_s_measured": round(d_s, 4),
            "ev3_eval_wall_s_from_authenticated_runner_manifest": round(e_s, 4),
            "arm_exclusive_total_wall_s": excl_s,
            "arm_total_including_shared_once_wall_s": incl_shared_once_s,
            "hard_solves_derived_from_binary_ev3": solves,
            "exclusive_cost_per_hard_solve_s": format_cost_per_hard_solve(excl_s, solves),
            "total_cost_per_hard_solve_incl_shared_once_s": format_cost_per_hard_solve(incl_shared_once_s, solves),
        }
    return {
        "shared_overhead_once_wall_s": shared_total_s,
        "shared_overhead_breakdown": shared_clean,
        "shared_g1_ranking_reused_across_ver_and_unver_wall_s": round(reused_s, 4),
        "pipeline_harvest_subtotal_physical_wall_s": round(sum_harvest_standalone - reused_s, 4),
        "pipeline_total_wall_s_shared_counted_once": round(shared_total_s + sum_arm_standalone - reused_s, 4),
        "per_arm_costs": arm_table,
    }


def resolve_ev3_confirmatory_eligibility(
    requested_mode: str,
    component_ids: list[str],
    guard,
    batch10_cert_obj: dict | None = None,
    is_synthetic_fixture: bool = False,
) -> tuple[bool, str, dict[str, list[str]], dict]:
    uniq = sorted(set(component_ids))
    n = len(uniq)
    if n > MAX_UNSEEN_PUBLIC_COMPS:
        raise ValueError(f"IMPOSSIBLE_ELIGIBLE_PUBLIC_COMPONENT_COUNT: {n} > {MAX_UNSEEN_PUBLIC_COMPS}")

    if requested_mode == "exploratory":
        derived_b8, panel_audit = derive_panel_from_terminal_summaries(guard, is_synthetic_fixture=is_synthetic_fixture)
        if uniq != sorted(derived_b8.keys()):
            raise ValueError(f"MODE_B_PANEL_MISMATCH: expected derived Batch 8 5 comps {sorted(derived_b8.keys())}, got {uniq}")
        return False, f"MODE_B_EXPLORATORY_EV3_DERIVED_{n}_BATCH8_COMPS", derived_b8, panel_audit

    if requested_mode == "confirmatory":
        if batch10_cert_obj is None or not batch10_cert_obj.get("batch10_terminal_verified"):
            derived_b8, panel_audit = derive_panel_from_terminal_summaries(guard, is_synthetic_fixture=is_synthetic_fixture)
            if uniq != sorted(derived_b8.keys()):
                raise ValueError("DOWNGRADED_MODE_B_REQUIRES_DERIVED_5_BATCH8_COMPS")
            reason = "DOWNGRADED_TO_EXPLORATORY_MISSING_BATCH10_CERTIFICATE" if batch10_cert_obj is None else "DOWNGRADED_TO_EXPLORATORY_BATCH10_NOT_TERMINAL"
            return False, reason, derived_b8, panel_audit

        if batch10_cert_obj.get("batch8_summary_sha256") != EXPECTED_BATCH8_SUMMARY_SHA256:
            raise ValueError("BATCH10_CERT_INVALID_BATCH8_SUMMARY_SHA256")
        b10_sum_raw = batch10_cert_obj.get("batch10_summary_path")
        b10_sha = batch10_cert_obj.get("batch10_summary_sha256", "")
        if not b10_sum_raw:
            raise ValueError("MODE_A_REQUIRES_GUARDED_ON_DISK_BATCH10_SUMMARY_PATH")
        derived_union, panel_audit = derive_panel_from_terminal_summaries(
            guard,
            batch10_summary_path=pathlib.Path(b10_sum_raw),
            expected_batch10_summary_sha256=b10_sha,
            is_synthetic_fixture=is_synthetic_fixture,
        )
        derived_comps = sorted(derived_union.keys())
        if derived_comps != uniq:
            raise ValueError(f"MODE_A_DERIVED_COMPONENT_MISMATCH: supplied {uniq} != derived_from_batch8_u_batch10 {derived_comps}")
        if len(derived_comps) < MIN_CONFIRMATORY_EV3_COMPS:
            raise ValueError(f"MODE_A_UNDERPOWERED_LT_{MIN_CONFIRMATORY_EV3_COMPS}_COMPS: derived {len(derived_comps)}")
        if "surviving_component_ids" in batch10_cert_obj and sorted(set(batch10_cert_obj["surviving_component_ids"])) != derived_comps:
            raise ValueError("BATCH10_CERT_COMPONENTS_DISAGREE_WITH_PARSED_SUMMARY")
        if "certified_target_ids_by_component" in batch10_cert_obj:
            ct = {k: sorted(v) for k, v in batch10_cert_obj["certified_target_ids_by_component"].items()}
            if ct != derived_union:
                raise ValueError("BATCH10_CERT_TARGETS_DISAGREE_WITH_PARSED_SUMMARY")
        return True, f"MODE_A_CONFIRMATORY_EV3_DERIVED_{len(derived_comps)}_COMPS", derived_union, panel_audit

    raise ValueError(f"Unknown ev3 mode: {requested_mode}")


def run_post_freeze_dual_evaluation(
    g2_registry_path: pathlib.Path,
    ev3_results_json_path: pathlib.Path,
    ev3_runner_manifest_sha256: str,
    out_dir: pathlib.Path,
    ev3_mode: str,
    ev3_runner_manifest_path: pathlib.Path | None = None,
    ev3_receipt_handoff_path: pathlib.Path | None = None,
    batch10_cert_path: pathlib.Path | None = None,
    dm_score_provider=None,
    replay_verifier_fn=replay_proof_bundle_in_lean4341,
    synthetic_benchmark_path: pathlib.Path | None = None,
    extra_allowed_readonly_dirs: list[pathlib.Path] | None = None,
    is_synthetic_fixture: bool = False,
) -> dict:
    """Complete post-freeze Role 3 dual-endpoint evaluation (v12)."""
    rm_path = EV3_RUNNER_MANIFEST_P if (not is_synthetic_fixture) else (ev3_runner_manifest_path or EV3_RUNNER_MANIFEST_P)
    extra_files = []
    extra_dirs = list(extra_allowed_readonly_dirs or [])
    if is_synthetic_fixture:
        extra_files.extend([ev3_results_json_path, rm_path])
        if ev3_receipt_handoff_path is not None:
            extra_files.append(ev3_receipt_handoff_path)
        if batch10_cert_path is not None:
            extra_files.append(batch10_cert_path)
        if synthetic_benchmark_path is not None:
            extra_files.append(synthetic_benchmark_path)
    guard, reg = verify_and_release_evaluator_guard(
        g2_registry_path,
        extra_allowed_exact_files=extra_files,
        extra_allowed_readonly_dirs=extra_dirs,
        allow_synthetic_benchmark_only=is_synthetic_fixture,
    )
    selftest = run_startup_guard_selftest(guard)

    with guard.open_read(ev3_results_json_path, mode="rb") as rf:
        ev3_res_bytes = rf.read()
    ev3_results_file_sha = sha256_bytes(ev3_res_bytes)
    ev3_data = json.loads(ev3_res_bytes.decode("utf-8"))
    b10_obj = guard.read_json(batch10_cert_path) if (batch10_cert_path is not None) else None
    ev3_comp_ids = ev3_data["component_ids"]
    is_conf_ev3, elig_reason, derived_targets, panel_audit = resolve_ev3_confirmatory_eligibility(
        ev3_mode, ev3_comp_ids, guard=guard, batch10_cert_obj=b10_obj, is_synthetic_fixture=is_synthetic_fixture
    )
    norm_ev3 = normalize_and_validate_ev3_outcomes(
        ev3_data["target_outcomes_by_arm_seed"],
        ev3_comp_ids,
        expected_target_ids_by_comp=derived_targets,
    )
    replay_audit, verified_bundles = verify_ev3_solve_replay_evidence(
        guard, norm_ev3, ev3_data.get("solve_replay_proofs"), reg, replay_verifier_fn=replay_verifier_fn
    )
    harvest_arm_wall_s, shared_overhead, reused_g1_rank_s = load_authenticated_harvest_timings(
        guard, reg, is_synthetic_fixture=is_synthetic_fixture
    )
    ev3_eval_arm_wall_s = load_authenticated_ev3_attempt_ledger(
        guard=guard,
        ev3_runner_manifest_path=rm_path,
        expected_runner_manifest_sha256=ev3_runner_manifest_sha256,
        g2_registry_path=g2_registry_path,
        ckpt_registry=reg,
        norm_ev3_outcomes=norm_ev3,
        verified_bundles_by_key=verified_bundles,
        results_claimed_ledger_sha256=ev3_data.get("ev3_attempt_ledger_sha256"),
        is_synthetic_fixture=is_synthetic_fixture,
        ev3_receipt_handoff_path=ev3_receipt_handoff_path,
        results_file_sha256=ev3_results_file_sha,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    dm_res = run_post_freeze_dm_evaluation(
        g2_registry_path=g2_registry_path,
        out_path=out_dir / "g2_dm_c04_v2_results.json",
        score_provider=dm_score_provider,
        synthetic_benchmark_path=synthetic_benchmark_path,
        is_synthetic_fixture=is_synthetic_fixture,
    )

    costs = reconcile_pipeline_costs(
        shared_overhead=shared_overhead,
        harvest_arm_wall_s=harvest_arm_wall_s,
        reused_g1_rank_wall_s=reused_g1_rank_s,
        ckpt_registry=reg,
        dm_eval_arm_wall_s=dm_res["per_arm_dm_eval_wall_s"],
        ev3_eval_arm_wall_s=ev3_eval_arm_wall_s,
        norm_ev3_outcomes=norm_ev3,
    )

    ev3_contrasts = {}
    for c in COMPARATORS:
        comp_diffs, seeds_pos = aggregate_targets_to_components(norm_ev3[PRIMARY_ARM], norm_ev3[c], ev3_comp_ids)
        ev3_contrasts[c] = classify_ev3_component_contrast_mece(
            comp_diffs, seeds_pos, n_total_comps=len(set(ev3_comp_ids)), is_confirmatory_mode=is_conf_ev3
        )

    effective_mode = "confirmatory" if is_conf_ev3 else "exploratory"
    joint = evaluate_joint_g2_decision(dm_res["dm_outcomes"], ev3_contrasts, effective_mode)

    summary = {
        "schema_version": "v9.5.2-g2-role3-dual-eval-summary-v13",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "is_synthetic_fixture": is_synthetic_fixture,
        "evaluator_script_sha256": sha256_file(pathlib.Path(__file__)),
        "guard_selftest": selftest,
        "terminal_panel_derivation_audit": panel_audit,
        "ev3_solve_replay_audit": replay_audit,
        "requested_ev3_mode": ev3_mode,
        "effective_ev3_mode": effective_mode,
        "ev3_eligibility_reason": elig_reason,
        "dm_graph_max_dest_deg": dm_res["graph_max_dest_deg"],
        "dm_ev2_outcomes": dm_res["dm_outcomes"],
        "ev3_component_contrasts": ev3_contrasts,
        "joint_iut_decision": joint,
        "cost_reconciliation": costs,
    }
    (out_dir / "g2_dual_eval_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def _write_registered_fixture_bundles_and_runner_manifest(
    outcomes: dict,
    ckpt_reg: dict,
    g2_registry_path: pathlib.Path,
    bundle_dir: pathlib.Path,
    ledger_path: pathlib.Path,
    runner_manifest_path: pathlib.Path,
    per_target_s: float,
) -> tuple[dict, str, str]:
    bundle_dir.mkdir(parents=True, exist_ok=True)
    verifier_sha = sha256_file(VERIFIER_V3_SCRIPT_P)
    runner_sha = sha256_file(pathlib.Path(__file__))
    sha_map = {(c["arm"], int(c["seed"])): c["weights_sha256"] for c in ckpt_reg["checkpoints"]}
    proofs: dict = {}
    ledger_lines: list[str] = []
    attempt_digests: dict[str, str] = {}
    per_arm_totals: dict[str, float] = {a: 0.0 for a in ALL_EVAL_ARMS}

    for arm, smap in outcomes.items():
        proofs[arm] = {}
        for sk, cmap in smap.items():
            s = int(sk)
            proofs[arm][str(s)] = {}
            for cid, tmap in cmap.items():
                for tid, val in tmap.items():
                    spec = PUBLIC_EV3_TARGET_SPECS[tid]
                    proposed = ["Nat.add_comm"]
                    slug = sha256_bytes(f"{arm}:{s}:{tid}".encode("utf-8"))[:16]
                    sp_dir = bundle_dir.parent / f"_admit_specs_{bundle_dir.name}"
                    sp_dir.mkdir(parents=True, exist_ok=True)
                    sp = sp_dir / f"spec_{arm.lower().replace('-', '_')}_s{s}_{slug}.json"
                    sp.write_text(json.dumps({
                        "target_id": tid,
                        "theorem_name": tid,
                        "proposed_premises": proposed,
                    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                    rec = {
                        "arm": arm, "seed": s, "component_id": cid, "target_id": tid,
                        "checkpoint_weights_sha256": sha_map[(arm, s)],
                        "verifier_script_sha256": verifier_sha,
                        "admit_spec_path": str(sp),
                        "admit_spec_sha256": sha256_file(sp),
                        "proposed_premises_sha256": sha256_bytes(json.dumps(proposed, separators=(",", ":")).encode("utf-8")),
                        "verifier_status": ADMIT_VALID_SOLVED_STATUS if val == 1 else "PROOF_SEARCH_FAILED",
                        "attempt_outcome_kind": "VERIFIED_ADMITTED" if val == 1 else "PROOF_SEARCH_FAILED",
                        "solved": val, "elapsed_s": per_target_s,
                    }
                    if val == 1:
                        p_tac = verifier_proof_tactic(proposed)  # SINGLE SHARED VERIFIER TACTIC FUNCTION!
                        t_str = f"registered_statement::{tid}"
                        bundle_core = {
                            "schema_version": "v9.5.2-g2-ev3-replay-bundle-v11",
                            "arm": arm, "seed": s, "component_id": cid, "target_id": tid,
                            "challenge_id": spec["challenge_id"],
                            "challenge_lean_relpath": spec["challenge_lean_relpath"],
                            "challenge_lean_sha256": spec["challenge_lean_sha256"],
                            "challenge_scope": "evaluator_ev3",
                            "theorem_name": tid,
                            "stripped_imports_only": ["Mathlib"],
                            "target_type_str": t_str,
                            "target_type_sha256": sha256_bytes(t_str.encode("utf-8")),
                            "proposed_premises": proposed,
                            "retrieved_premises_used_in_proof": ["Nat.add_comm"],
                            "proof_tactic_str": p_tac,
                            "proof_tactic_sha256": sha256_bytes(p_tac.encode("utf-8")),
                            "checkpoint_weights_sha256": sha_map[(arm, s)],
                            "verifier_script_sha256": verifier_sha,
                            "pinned_mathlib_olean_sha256": PINNED_MATHLIB_TUPLE_OLEAN_SHA256,
                            "admit_axioms": ["propext", "Classical.choice", "Quot.sound"],
                            "used_axioms": ["propext", "Classical.choice", "Quot.sound"],
                            "admit_used_mathlib_theorems_count": 1,
                            "admit_used_mathlib_theorems_sha256": sha256_bytes(b"Nat.add_comm"),
                            "verifier_status": "ADMITTED_KERNEL_VERIFIED",
                            "replay_verified": True,
                            "lean_exit_code": 0,
                            "elapsed_s": per_target_s,
                        }
                        canonical_bsha = sha256_bytes(json.dumps(bundle_core, sort_keys=True).encode("utf-8"))
                        bundle_obj = {**bundle_core, "bundle_sha256": canonical_bsha}
                        slug = sha256_bytes(f"{arm}:{s}:{tid}".encode("utf-8"))[:16]
                        bp = bundle_dir / f"bundle_{arm.lower().replace('-', '_')}_s{s}_{slug}.json"
                        bp.write_text(json.dumps(bundle_obj, indent=2, sort_keys=True), encoding="utf-8")
                        file_bsha = sha256_file(bp)
                        proofs[arm][str(s)][tid] = {"component_id": cid, "target_id": tid, "bundle_path": str(bp), "bundle_sha256": file_bsha}
                        rec["bundle_path"] = str(bp)
                        rec["bundle_sha256"] = file_bsha
                    rec_json = json.dumps(rec, sort_keys=True)
                    ledger_lines.append(rec_json)
                    attempt_digests[f"{arm}::s{s}::{cid}::{tid}"] = sha256_bytes(rec_json.encode("utf-8"))
                    per_arm_totals[arm] += per_target_s

    ledger_path.write_text("\n".join(ledger_lines) + "\n", encoding="utf-8")
    led_sha = sha256_file(ledger_path)
    rm_core = {
        "schema_version": "v9.5.2-g2-ev3-runner-manifest-v12",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "panel_valid": True,
        "verifier_outage_count": 0,
        "proposal_provenance": {
            "proposal_mode": "synthetic_checkpoint_backed",
            "pool_sha256": sha256_bytes(b"synthetic_fixture_pool"),
            "top_k": EV3_TOP_K_PROPOSE,
        },
        "ev3_runner_script_sha256": runner_sha,
        "g2_registry_sha256": sha256_file(g2_registry_path),
        "verifier_script_sha256": verifier_sha,
        "ev3_attempt_ledger_path": str(ledger_path),
        "ev3_attempt_ledger_sha256": led_sha,
        "total_attempts": len(ledger_lines),
        "per_arm_total_elapsed_s": {a: round(v, 4) for a, v in per_arm_totals.items()},
        "attempt_record_digests": attempt_digests,
    }
    receipt_sha = sha256_bytes(json.dumps(rm_core, sort_keys=True).encode("utf-8"))
    runner_manifest_path.write_text(json.dumps({**rm_core, "receipt_sha256": receipt_sha}, indent=2, sort_keys=True), encoding="utf-8")
    return proofs, led_sha, sha256_file(runner_manifest_path)


def run_e2e_synthetic_fixture() -> dict:
    """Exercises:
      1. REAL known-positive theorem-bound `#g2_verify_challenge` proof through `run_production_ev3_panel_and_write_receipt`
         -> `g2_stripped_lean_verifier_v3.py --mode admit` -> `verify_ev3_solve_replay_evidence` using REAL LIVE Lean 4.34.1
         `replay_proof_bundle_in_lean4341` (NO STUB!) -> `REPLAY_EXACT_MATCH`!
      2. Mode B (5 comps / 5 targets) + Mode A (10 eligible comps / 15 targets; ElementaryPositivity cleanly excluded!)
      3. ALL 13 strict negative controls (including wrong receipt SHA, wrong issuer SHA, mutated failed attempt, bare B10 row,
         all-zero producer SHA, bad env_pins, unknown Lean tactic, unrelated Nat proof credited to Coulomb, omitted axioms)!
    """
    syn_reg_p = _p("F", "AI_RESEARCH_WORKSPACE/state/g1_v952/_tmp_role2_e2e_synthetic/ckpts/G2_PERSISTENT_CHECKPOINT_REGISTRY.json")
    assert syn_reg_p.exists()
    syn_reg = json.loads(syn_reg_p.read_text(encoding="utf-8"))
    syn_h_dir = resolve_cross_os_path(syn_reg["harvest_manifest_path"]).parent

    syn_real_denied = False
    try:
        verify_and_release_evaluator_guard(syn_reg_p, allow_synthetic_benchmark_only=False)
    except PermissionError:
        syn_real_denied = True
    assert syn_real_denied

    ev3_ch_guard = build_verifier_challenge_guard("evaluator_ev3")
    oai_root = _p("E", "AI_RESEARCH_DATA/datasets/openai-math/lean")
    for rel in PUBLIC_EV3_CHALLENGE_RELPATHS:
        ev3_ch_guard.authorize_read(oai_root / rel)
    for bad_p in (
        oai_root / "ComparatorChallenges/BoundedTreewidthL1.lean",
        oai_root / "ComparatorChallenges/ParityLifts.json",
        oai_root / "OAI/Computability/ParityLifts/Main.lean",
    ):
        denied = False
        try:
            ev3_ch_guard.authorize_read(bad_p)
        except PermissionError:
            denied = True
        assert denied

    syn_out = _p("F", "AI_RESEARCH_WORKSPACE/state/g1_v952/_tmp_role3_e2e_synthetic")
    syn_out.mkdir(parents=True, exist_ok=True)

    # 1. REAL KNOWN-POSITIVE THEOREM-BOUND `#g2_verify_challenge` PROOF THROUGH PRODUCTION EV3 RUNNER + REAL LEAN 4.34.1 REPLAY!
    SYN_THEOREM_BOUND_LEAN_P.parent.mkdir(parents=True, exist_ok=True)
    SYN_THEOREM_BOUND_LEAN_P.write_text(
        "import Mathlib.Data.Fin.Tuple.Basic\n"
        "import Mathlib.Logic.Function.Basic\n\n"
        "namespace OAI\nnamespace SynEv3Control\n"
        "abbrev MainStatement : Prop := ∀ {k : Nat} {A : Type} (i : Fin (k + 1)) (y : A) (x : Fin (k + 1) → A), "
        "i.insertNth y (x ∘ i.succAbove) = Function.update x i y\n"
        "theorem main : MainStatement := by\n  sorry\n"
        "end SynEv3Control\nend OAI\n",
        encoding="utf-8",
    )
    syn_lean_sha = sha256_file(SYN_THEOREM_BOUND_LEAN_P)
    syn_cid = "syn_theorem_bound_comp"
    syn_tid = "OAI.SynEv3Control.main"
    syn_specs = {
        syn_tid: {
            "component_id": syn_cid,
            "challenge_id": "SynEv3Control",
            "challenge_lean_relpath": _to_linux_path(SYN_THEOREM_BOUND_LEAN_P),
            "challenge_lean_sha256": syn_lean_sha,
            "stripped_imports": ["Mathlib.Data.Fin.Tuple.Basic", "Mathlib.Logic.Function.Basic"],
            "target_type_str": "OAI.SynEv3Control.MainStatement",
        }
    }
    tb_panel_dir = syn_out / f"real_theorem_bound_panel_{int(time.time())}"
    # Run the REAL production EV3 runner (admitting 1 real Lean proof for PRIMARY_ARM s42, failing others fast via empty tactic!)
    def _tb_propose(arm: str, s: int, cid: str, tid: str) -> list[str]:
        return (
            ["Fin.insertNth_apply_same", "Fin.insertNth_apply_above", "Fin.insertNth_apply_below", "Function.update_of_ne"]
            if (arm == PRIMARY_ARM and s == 42)
            else []
        )
    def _tb_admit_fast(sp: pathlib.Path, bo: pathlib.Path) -> dict:
        sp_obj = json.loads(sp.read_text(encoding="utf-8"))
        if sp_obj["proposed_premises"]:
            return admit_proof_bundle_in_lean4341(sp, bo)
        return {"ok": False, "status": "PROOF_SEARCH_FAILED"}

    tb_res_p, tb_rm_p, tb_rm_sha = run_production_ev3_panel_and_write_receipt(
        g2_registry_path=syn_reg_p,
        panel_targets_by_comp={syn_cid: [syn_tid]},
        out_panel_dir=tb_panel_dir,
        propose_premises_fn=_tb_propose,
        admit_fn=_tb_admit_fast,
        target_specs=syn_specs,
        challenge_scope="selftest_theorem_bound",
    )
    tb_guard, _ = verify_and_release_evaluator_guard(
        syn_reg_p, extra_allowed_readonly_dirs=[tb_panel_dir], allow_synthetic_benchmark_only=True
    )
    tb_data = tb_guard.read_json(tb_res_p)
    tb_norm = normalize_and_validate_ev3_outcomes(tb_data["target_outcomes_by_arm_seed"], [syn_cid], {syn_cid: [syn_tid]})
    # REAL LIVE Lean 4.34.1 `replay_proof_bundle_in_lean4341` (NO STUB!)
    tb_replay_audit, tb_vb = verify_ev3_solve_replay_evidence(
        tb_guard, tb_norm, tb_data["solve_replay_proofs"], syn_reg,
        replay_verifier_fn=replay_proof_bundle_in_lean4341,
        target_specs=syn_specs,
        expected_challenge_scope="selftest_theorem_bound",
    )
    assert tb_replay_audit["verified_positive_solve_proofs"] == 1 and tb_replay_audit["distinct_theorem_proofs_replayed"] == 1
    tb_attempt_wall = load_authenticated_ev3_attempt_ledger(
        tb_guard, tb_rm_p, tb_rm_sha, syn_reg_p, syn_reg, tb_norm, tb_vb,
        results_claimed_ledger_sha256=tb_data["ev3_attempt_ledger_sha256"], is_synthetic_fixture=True,
    )
    assert tb_attempt_wall[PRIMARY_ARM] > 0.0

    # Also verify real ParityLifts frozen bundle replay
    live_parity_rep = replay_proof_bundle_in_lean4341(REAL_PARITY_BUNDLE_P)
    assert live_parity_rep["ok"] is True and live_parity_rep["status"] == "REPLAY_EXACT_MATCH"

    syn_bench_p = syn_out / "syn_dm_120p_1200q.jsonl"
    syn_bench_lines = [
        json.dumps({"paper_dir": f"syn_paper_{i:03d}", "theorem_name": f"Syn.thm_{i}_{j}", "statement": f"∀ x : Nat, x + {j} = {j} + x", "gold_premises": ["Nat.add_comm"]})
        for i in range(120) for j in range(10)
    ]
    syn_bench_p.write_text("\n".join(syn_bench_lines) + "\n", encoding="utf-8")

    rng_base = random.Random(202655)
    base_1200 = {s: [0.025 + rng_base.uniform(-0.004, 0.004) for _ in range(1200)] for s in SEEDS}
    def syn_dm_scorer(arm: str, seed: int, queries: list[dict], ckpt_entry: dict, graph: dict) -> list[float]:
        assert graph["max_dest_deg"] == 613 and graph["n_bridges"] == 8000
        return base_1200[seed] if arm == PRIMARY_ARM else [v - 0.005 for v in base_1200[seed]]

    def syn_registered_replay_stub(bp: pathlib.Path) -> dict:
        b = json.loads(bp.read_text(encoding="utf-8"))
        return {
            "ok": True,
            "status": "REPLAY_EXACT_MATCH",
            "bundle_sha256": b["bundle_sha256"],
            "axioms": list(b["admit_axioms"]),
            "retrieved_premises_used_in_proof": list(b["retrieved_premises_used_in_proof"]),
        }

    # 2. Mode B (5 comps / 5 targets)
    cids_5 = sorted(MODE_B_BATCH8_PUBLIC_TARGETS.keys())
    out_b = {
        PRIMARY_ARM: {str(s): {c: {tid: 1 for tid in MODE_B_BATCH8_PUBLIC_TARGETS[c]} for c in cids_5} for s in SEEDS},
        **{arm: {str(s): {c: {tid: 0 for tid in MODE_B_BATCH8_PUBLIC_TARGETS[c]} for c in cids_5} for s in SEEDS} for arm in COMPARATORS},
    }
    bundles_b_dir = syn_out / "bundles_mode_b"
    ledger_b_p = syn_out / "ev3_attempt_ledger_mode_b.jsonl"
    rm_b_p = syn_out / "ev3_runner_manifest_mode_b.json"
    proofs_b, ledger_b_sha, rm_b_sha = _write_registered_fixture_bundles_and_runner_manifest(out_b, syn_reg, syn_reg_p, bundles_b_dir, ledger_b_p, rm_b_p, 2.0)
    ev3_b_p = syn_out / "syn_ev3_mode_b.json"
    ev3_b_p.write_text(json.dumps({
        "component_ids": cids_5,
        "target_outcomes_by_arm_seed": out_b,
        "solve_replay_proofs": proofs_b,
        "ev3_attempt_ledger_sha256": ledger_b_sha,
    }, indent=2), encoding="utf-8")
    res_b = run_post_freeze_dual_evaluation(
        g2_registry_path=syn_reg_p, ev3_results_json_path=ev3_b_p, ev3_runner_manifest_sha256=rm_b_sha,
        out_dir=syn_out / "mode_b", ev3_mode="exploratory", ev3_runner_manifest_path=rm_b_p,
        dm_score_provider=syn_dm_scorer, replay_verifier_fn=syn_registered_replay_stub,
        synthetic_benchmark_path=syn_bench_p, extra_allowed_readonly_dirs=[syn_h_dir, bundles_b_dir, syn_out],
        is_synthetic_fixture=True,
    )
    assert res_b["joint_iut_decision"]["joint_verdict"] == "CONFIRMATORY_EV2_BENEFIT_ONLY_EV3_EXPLORATORY"
    assert res_b["ev3_solve_replay_audit"]["distinct_theorem_proofs_replayed"] == 5

    # 3. Mode A (10 eligible comps / 15 clean targets; ElementaryPositivity validated in Batch 10 & cleanly excluded from EV3!)
    syn_b10_raw_m = sha256_bytes(b"syn_b10_raw_manifest")
    def _syn_b10_row(ch, thms, el, tag):
        return {
            "challenge": ch, "terminal_outcome": "CERTIFIED_PASS", "certified_pass": True, "nonpass_reasons": [],
            "theorem_names": thms, "pinned_comparator_ok": True, "pinned_comparator_exit_code": 0,
            "pinned_comparator_timed_out": False, "export_ok": True, "export_deterministic_verified": True,
            "direct_nanoda_exit_code": 0, "direct_nanoda_timed_out": False, "elapsed_s": el,
            "export_sha256": sha256_bytes(tag.encode("utf-8")),
            "producer_script_sha256": EXPECTED_BATCH10_PRODUCER_SHA256,
            "git_commit": EXPECTED_BATCH10_GIT_COMMIT,
            "raw_manifest_sha256": syn_b10_raw_m,
            "env_pins": dict(EXPECTED_COMPARATOR_ENV_PINS),
            "tool_sha256s": dict(EXPECTED_COMPARATOR_TOOL_SHA256S),
        }
    b10_syn_runs = [
        _syn_b10_row("PartitionPrinciple", ["OAI.PartitionPilot.Forcing.TransitiveGround.exists_model_partitionPrinciple_without_choice"], 12.4, "syn_pp"),
        _syn_b10_row("FinitisticAsymmetry", ["OAI.LittleFinitistic.extreme_left_right_asymmetry"], 15.1, "syn_fa"),
        _syn_b10_row("LittleFinitistic", ["OAI.LittleFinitistic.Main.exists_counterexample"], 18.2, "syn_lf"),
        _syn_b10_row("SimpleAmenable", ["OAI.SimpleAmenable.main"], 9.8, "syn_sa"),
        _syn_b10_row("MatroidSecretary", ["OAI.MatroidProphet.Assigned.one_sample", "OAI.MatroidProphet.Assigned.hidden_vector", "OAI.MatroidProphet.Assigned.secretary"], 22.0, "syn_ms"),
        _syn_b10_row("LogConcaveQuery", ["OAI.LogConcaveSampling.exact_source_main"], 11.3, "syn_lc"),
        _syn_b10_row("ElementaryPositivity", ["OAI.elementaryPositivityExpansion"], 10.5, "syn_ep"),
        _syn_b10_row("HardSphere", ["OAI.HardSphere.condensation_with_mixed"], 14.0, "syn_hs"),
        _syn_b10_row("VlasovMaxwell", ["OAI.RVM.global_classical_solution"], 16.7, "syn_vm"),
    ]
    b10_summary_obj = {
        "status": "COMPLETED",
        "completed_all_planned_runs": True,
        "git_commit": EXPECTED_BATCH10_GIT_COMMIT,
        "raw_manifest_sha256": syn_b10_raw_m,
        "producer_script_sha256": EXPECTED_BATCH10_PRODUCER_SHA256,
        "env_pins": dict(EXPECTED_COMPARATOR_ENV_PINS),
        "tools": {k: {"sha256": v} for k, v in EXPECTED_COMPARATOR_TOOL_SHA256S.items()},
        "runs": b10_syn_runs,
    }
    b10_summary_p = syn_out / "syn_batch10_summary.json"
    b10_summary_p.write_text(json.dumps(b10_summary_obj, indent=2), encoding="utf-8")
    b10_summary_sha = sha256_file(b10_summary_p)

    cids_10 = sorted(MODE_A_ELIGIBLE_PUBLIC_TARGETS_10.keys())
    b10_cert_p = syn_out / "syn_batch10_cert.json"
    b10_cert_p.write_text(json.dumps({
        "batch10_terminal_verified": True,
        "batch8_summary_sha256": EXPECTED_BATCH8_SUMMARY_SHA256,
        "batch10_summary_path": str(b10_summary_p),
        "batch10_summary_sha256": b10_summary_sha,
    }, indent=2), encoding="utf-8")

    out_a = {
        PRIMARY_ARM: {str(s): {c: {tid: 1 for tid in MODE_A_ELIGIBLE_PUBLIC_TARGETS_10[c]} for c in cids_10} for s in SEEDS},
        **{
            arm: {
                str(s): {c: {tid: (0 if i < 9 else 1) for tid in MODE_A_ELIGIBLE_PUBLIC_TARGETS_10[c]} for i, c in enumerate(cids_10)}
                for s in SEEDS
            }
            for arm in COMPARATORS
        },
    }
    bundles_a_dir = syn_out / "bundles_mode_a"
    ledger_a_p = syn_out / "ev3_attempt_ledger_mode_a.jsonl"
    rm_a_p = syn_out / "ev3_runner_manifest_mode_a.json"
    proofs_a, ledger_a_sha, rm_a_sha = _write_registered_fixture_bundles_and_runner_manifest(out_a, syn_reg, syn_reg_p, bundles_a_dir, ledger_a_p, rm_a_p, 2.5)
    ev3_a_p = syn_out / "syn_ev3_mode_a.json"
    ev3_a_p.write_text(json.dumps({
        "component_ids": cids_10,
        "target_outcomes_by_arm_seed": out_a,
        "solve_replay_proofs": proofs_a,
        "ev3_attempt_ledger_sha256": ledger_a_sha,
    }, indent=2), encoding="utf-8")
    res_a = run_post_freeze_dual_evaluation(
        g2_registry_path=syn_reg_p, ev3_results_json_path=ev3_a_p, ev3_runner_manifest_sha256=rm_a_sha,
        out_dir=syn_out / "mode_a", ev3_mode="confirmatory", ev3_runner_manifest_path=rm_a_p,
        batch10_cert_path=b10_cert_p, dm_score_provider=syn_dm_scorer,
        replay_verifier_fn=syn_registered_replay_stub, synthetic_benchmark_path=syn_bench_p,
        extra_allowed_readonly_dirs=[syn_h_dir, bundles_a_dir, syn_out], is_synthetic_fixture=True,
    )
    assert res_a["joint_iut_decision"]["joint_verdict"] == "GLOBAL_CONFIRMATORY_JOINT_EV2_AND_EV3_BENEFIT"
    assert res_a["ev3_solve_replay_audit"]["distinct_theorem_proofs_replayed"] == 15

    # 4. 7s single physical G1 ranking + 10x shared overhead sensitivity
    norm_b = normalize_and_validate_ev3_outcomes(out_b, cids_5, MODE_B_BATCH8_PUBLIC_TARGETS)
    norm_a = normalize_and_validate_ev3_outcomes(out_a, cids_10, MODE_A_ELIGIBLE_PUBLIC_TARGETS_10)
    c_1x = reconcile_pipeline_costs({"no_premises_baseline_wall_s": 45.0}, {a: (7.0 if a in (PRIMARY_ARM, "G2-G1-UNVER") else 0.0) for a in ALL_EVAL_ARMS}, 7.0, syn_reg, {a: 1.0 for a in ALL_EVAL_ARMS}, {a: 30.0 for a in ALL_EVAL_ARMS}, norm_b)
    c_10x = reconcile_pipeline_costs({"no_premises_baseline_wall_s": 450.0}, {a: (7.0 if a in (PRIMARY_ARM, "G2-G1-UNVER") else 0.0) for a in ALL_EVAL_ARMS}, 7.0, syn_reg, {a: 1.0 for a in ALL_EVAL_ARMS}, {a: 30.0 for a in ALL_EVAL_ARMS}, norm_b)
    assert abs(c_1x["pipeline_harvest_subtotal_physical_wall_s"] - 7.0) < 1e-6
    shared_10x_shifts_total_cost = (
        c_10x["per_arm_costs"][PRIMARY_ARM]["total_cost_per_hard_solve_incl_shared_once_s"]
        > c_1x["per_arm_costs"][PRIMARY_ARM]["total_cost_per_hard_solve_incl_shared_once_s"] + 25.0
    )
    assert shared_10x_shifts_total_cost

    # 5. ALL 13 strict negative controls
    syn_guard, _ = verify_and_release_evaluator_guard(
        syn_reg_p, extra_allowed_readonly_dirs=[syn_h_dir, bundles_b_dir, bundles_a_dir, syn_out], allow_synthetic_benchmark_only=True
    )
    first_tid = MODE_B_BATCH8_PUBLIC_TARGETS[cids_5[0]][0]
    orig_bp = pathlib.Path(proofs_b[PRIMARY_ARM]["42"][first_tid]["bundle_path"])
    orig_bundle = json.loads(orig_bp.read_text(encoding="utf-8"))

    unrel_core = {k: v for k, v in orig_bundle.items() if k != "bundle_sha256"}
    unrel_core.update({"theorem_name": None, "challenge_lean_relpath": None, "target_type_str": "∀ n m : Nat, n + m = m + n"})
    unrel_core["target_type_sha256"] = sha256_bytes(unrel_core["target_type_str"].encode("utf-8"))
    unrel_core["bundle_sha256"] = sha256_bytes(json.dumps(unrel_core, sort_keys=True).encode("utf-8"))
    unrel_bp = syn_out / "neg_unrelated_nat_bundle.json"
    unrel_bp.write_text(json.dumps(unrel_core, indent=2, sort_keys=True), encoding="utf-8")
    unrel_proofs = json.loads(json.dumps(proofs_b))
    unrel_proofs[PRIMARY_ARM]["42"][first_tid] = {"component_id": cids_5[0], "target_id": first_tid, "bundle_path": str(unrel_bp), "bundle_sha256": sha256_file(unrel_bp)}

    bad_parity = json.loads(REAL_PARITY_BUNDLE_P.read_text(encoding="utf-8"))
    bad_parity_core = {k: v for k, v in bad_parity.items() if k != "bundle_sha256"}
    bad_parity_core["proof_tactic_str"] = "unknown_bogus_tactic_xyz"
    bad_parity_core["proof_tactic_sha256"] = sha256_bytes(b"unknown_bogus_tactic_xyz")
    bad_parity_core["bundle_sha256"] = sha256_bytes(json.dumps(bad_parity_core, sort_keys=True).encode("utf-8"))
    bad_tac_bp = syn_out / "neg_unknown_tactic_parity.json"
    bad_tac_bp.write_text(json.dumps(bad_parity_core, indent=2, sort_keys=True), encoding="utf-8")

    no_ax_bp = syn_out / "neg_no_axioms_bundle.json"
    no_ax_bp.write_text(json.dumps({k: v for k, v in orig_bundle.items() if k != "used_axioms"}, indent=2), encoding="utf-8")
    no_ax_proofs = json.loads(json.dumps(proofs_b))
    no_ax_proofs[PRIMARY_ARM]["42"][first_tid] = {"component_id": cids_5[0], "target_id": first_tid, "bundle_path": str(no_ax_bp), "bundle_sha256": sha256_file(no_ax_bp)}

    b10_run_p = syn_out / "neg_b10_running.json"; b10_run_p.write_text(json.dumps({**b10_summary_obj, "status": "RUNNING"}, indent=2), encoding="utf-8")
    b10_trunc_p = syn_out / "neg_b10_trunc.json"; b10_trunc_p.write_text(json.dumps({**b10_summary_obj, "runs": b10_syn_runs[:-1]}, indent=2), encoding="utf-8")
    b10_noexp_p = syn_out / "neg_b10_noexp.json"; b10_noexp_p.write_text(json.dumps({**b10_summary_obj, "runs": [{k: v for k, v in r.items() if k != "export_sha256"} if i == 0 else r for i, r in enumerate(b10_syn_runs)]}, indent=2), encoding="utf-8")
    b10_bare_p = syn_out / "neg_b10_bare_row.json"; b10_bare_p.write_text(json.dumps({**b10_summary_obj, "runs": [{"challenge": "FinitisticAsymmetry"} if r["challenge"] == "FinitisticAsymmetry" else r for r in b10_syn_runs]}, indent=2), encoding="utf-8")
    b10_zero_prod_p = syn_out / "neg_b10_zero_prod.json"; b10_zero_prod_p.write_text(json.dumps({**b10_summary_obj, "producer_script_sha256": "0" * 64}, indent=2), encoding="utf-8")
    b10_bad_env_p = syn_out / "neg_b10_bad_env.json"; b10_bad_env_p.write_text(json.dumps({**b10_summary_obj, "env_pins": {k: "/tmp/fake" for k in EXPECTED_COMPARATOR_ENV_PINS}}, indent=2), encoding="utf-8")

    mut_led_a_p = syn_out / "neg_mutated_failed_attempt_ledger.jsonl"
    led_a_rows = [json.loads(ln) for ln in ledger_a_p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    for r in led_a_rows:
        if r["solved"] == 0:
            r["elapsed_s"] = 600.0
            break
    mut_led_a_p.write_text("\n".join(json.dumps(r, sort_keys=True) for r in led_a_rows) + "\n", encoding="utf-8")
    refreshed_mut_sha = sha256_file(mut_led_a_p)
    rm_a_obj = json.loads(rm_a_p.read_text(encoding="utf-8"))
    rm_a_bad_issuer_p = syn_out / "neg_rm_bad_issuer.json"
    bad_iss_core = {k: v for k, v in rm_a_obj.items() if k != "receipt_sha256"}
    bad_iss_core["ev3_runner_script_sha256"] = sha256_bytes(b"rogue_issuer")
    bad_iss_core["receipt_sha256"] = sha256_bytes(json.dumps(bad_iss_core, sort_keys=True).encode("utf-8"))
    rm_a_bad_issuer_p.write_text(json.dumps(bad_iss_core, indent=2, sort_keys=True), encoding="utf-8")
    _, vb_a_map = verify_ev3_solve_replay_evidence(syn_guard, norm_a, proofs_a, syn_reg, replay_verifier_fn=syn_registered_replay_stub)

    neg_checks = {}
    for label, fn in [
        ("unrelated_nat_proof_credited_to_coulomb_rejected", lambda: verify_ev3_solve_replay_evidence(syn_guard, norm_b, unrel_proofs, syn_reg, replay_verifier_fn=syn_registered_replay_stub)),
        ("unknown_lean_tactic_rejected_by_live_lean4341", lambda: replay_proof_bundle_in_lean4341(bad_tac_bp)),
        ("omitted_used_axioms_rejected", lambda: verify_ev3_solve_replay_evidence(syn_guard, norm_b, no_ax_proofs, syn_reg, replay_verifier_fn=syn_registered_replay_stub)),
        ("batch10_running_status_rejected", lambda: derive_panel_from_terminal_summaries(syn_guard, b10_run_p, sha256_file(b10_run_p), is_synthetic_fixture=True)),
        ("batch10_truncated_runs_rejected", lambda: derive_panel_from_terminal_summaries(syn_guard, b10_trunc_p, sha256_file(b10_trunc_p), is_synthetic_fixture=True)),
        ("batch10_missing_export_sha_rejected", lambda: derive_panel_from_terminal_summaries(syn_guard, b10_noexp_p, sha256_file(b10_noexp_p), is_synthetic_fixture=True)),
        ("batch10_bare_planned_row_rejected", lambda: derive_panel_from_terminal_summaries(syn_guard, b10_bare_p, sha256_file(b10_bare_p), is_synthetic_fixture=True)),
        ("batch10_zero_producer_sha_rejected", lambda: derive_panel_from_terminal_summaries(syn_guard, b10_zero_prod_p, sha256_file(b10_zero_prod_p), is_synthetic_fixture=True)),
        ("batch10_unrecognized_env_pins_rejected", lambda: derive_panel_from_terminal_summaries(syn_guard, b10_bad_env_p, sha256_file(b10_bad_env_p), is_synthetic_fixture=True)),
        ("mutated_failed_attempt_with_refreshed_results_hash_rejected", lambda: load_authenticated_ev3_attempt_ledger(syn_guard, rm_a_p, rm_a_sha, syn_reg_p, syn_reg, norm_a, vb_a_map, results_claimed_ledger_sha256=refreshed_mut_sha, is_synthetic_fixture=True)),
        ("rogue_receipt_issuer_sha_rejected", lambda: load_authenticated_ev3_attempt_ledger(syn_guard, rm_a_bad_issuer_p, sha256_file(rm_a_bad_issuer_p), syn_reg_p, syn_reg, norm_a, vb_a_map, results_claimed_ledger_sha256=ledger_a_sha, is_synthetic_fixture=True)),
        ("negative_wall_time_rejected", lambda: reconcile_pipeline_costs({"no_premises_baseline_wall_s": 10.0}, {a: (-15.0 if a == PRIMARY_ARM else 1.0) for a in ALL_EVAL_ARMS}, 0.0, syn_reg, {a: 1.0 for a in ALL_EVAL_ARMS}, {a: 1.0 for a in ALL_EVAL_ARMS}, norm_b)),
        ("nonempty_shared_without_wall_s_key_rejected", lambda: reconcile_pipeline_costs({"note": "no_timing"}, {a: 1.0 for a in ALL_EVAL_ARMS}, 0.0, syn_reg, {a: 1.0 for a in ALL_EVAL_ARMS}, {a: 1.0 for a in ALL_EVAL_ARMS}, norm_b)),
    ]:
        rejected = False
        try:
            fn()
        except ValueError:
            rejected = True
        assert rejected, f"Expected ValueError for {label}"
        neg_checks[label] = rejected

    cert = {
        "schema_version": "v9.5.2-g2-role3-e2e-synthetic-certificate-v12",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "evaluator_script_sha256": sha256_file(pathlib.Path(__file__)),
        "zero_real_g2_evaluation_confirmed": True,
        "synthetic_registry_blocked_from_real_dm_benchmark": syn_real_denied,
        "evaluator_ev3_14_public_specs_authorized_trainb_and_json_denied": True,
        "live_lean4341_theorem_bound_admit_and_replay_exact_match": tb_replay_audit,
        "live_lean4341_real_paritylifts_replay_exact_match": live_parity_rep,
        "pinned_batch8_summary_sha256_verified": EXPECTED_BATCH8_SUMMARY_SHA256,
        "pinned_batch10_producer_sha256": EXPECTED_BATCH10_PRODUCER_SHA256,
        "dm_graph_max_dest_deg_live_verified": 613,
        "physical_g1_ranking_7s_counted_once_verified": True,
        "shared_overhead_10x_shifts_solve_normalized_total_cost": shared_10x_shifts_total_cost,
        "negative_controls": neg_checks,
        "mode_b_serialized_json_summary": res_b,
        "mode_a_serialized_json_summary": res_a,
        "all_role3_e2e_synthetic_checks_pass": True,
    }
    E2E_CERT_P.write_text(json.dumps(cert, indent=2), encoding="utf-8")
    print(f"G2_ROLE3_EVALUATOR_V11_E2E_SYNTHETIC_PASS=True deg=613 mode_b={res_b['joint_iut_decision']['joint_verdict']} mode_a={res_a['joint_iut_decision']['joint_verdict']} -> {E2E_CERT_P}")
    return cert


def check_wiring() -> dict:
    pre_guard = build_role_guard("evaluator", evaluator_released=False)
    selftest = run_startup_guard_selftest(pre_guard)
    b10_auth_path = pre_guard.authorize_read(BATCH10_SUMMARY_P)
    rm_auth_path = pre_guard.authorize_read(EV3_RUNNER_MANIFEST_P)
    ev3_ch_guard = build_verifier_challenge_guard("evaluator_ev3")
    cotype_ok = bool(ev3_ch_guard.authorize_read(_p("E", "AI_RESEARCH_DATA/datasets/openai-math/lean/ComparatorChallenges/Cotype.lean")))
    derived_b8, b8_audit = derive_panel_from_terminal_summaries(pre_guard, is_synthetic_fixture=False)
    assert len(derived_b8) == 5
    assert COMPARATOR_RUNNER_P.exists() and sha256_file(COMPARATOR_RUNNER_P) == EXPECTED_BATCH10_PRODUCER_SHA256
    pre_dm_denied = False
    try:
        pre_guard.open_read(DM_BENCH_P)
    except PermissionError:
        pre_dm_denied = True
    assert pre_dm_denied
    assert format_cost_per_hard_solve(1200.0, 0) == "INF_ZERO_SOLVES"
    gt10_rejected = False
    try:
        resolve_ev3_confirmatory_eligibility("confirmatory", [f"c{i}" for i in range(11)], guard=pre_guard)
    except ValueError:
        gt10_rejected = True
    assert gt10_rejected
    return {
        "role": "evaluator", "os_name": os.name, "script_sha256": sha256_file(pathlib.Path(__file__)),
        "guard_selftest": selftest, "batch10_summary_authorized_by_cli_guard": bool(b10_auth_path),
        "batch10_producer_script_sha256_verified": EXPECTED_BATCH10_PRODUCER_SHA256,
        "ev3_runner_manifest_authorized_by_cli_guard": bool(rm_auth_path),
        "evaluator_ev3_public_challenge_guard_ok": cotype_ok,
        "batch8_panel_derivation": b8_audit, "pre_freeze_dm_denied": pre_dm_denied,
        "impossible_gt10_eligible_comps_rejected": gt10_rejected, "director_authorization_enforced": True, "wiring_ok": True,
    }


def main():
    ap = argparse.ArgumentParser(description="G2 Role 3: Isolated Post-Freeze Dual-Endpoint Evaluator & EV3 Runner (v12)")
    ap.add_argument("--check-wiring", action="store_true")
    ap.add_argument("--e2e-synthetic-fixture", action="store_true")
    ap.add_argument("--run-ev3-panel", action="store_true", help="Production EV3 checkpoint-backed runner & immutable receipt producer (G2-11)")
    ap.add_argument("--director-authorized", action="store_true")
    ap.add_argument("--g2-registry", type=pathlib.Path)
    ap.add_argument("--ev3-results-json", type=pathlib.Path)
    ap.add_argument("--ev3-runner-manifest-sha256", type=str)
    ap.add_argument("--ev3-receipt-handoff", type=pathlib.Path, help="Optional independent ev3_receipt_handoff.json to cross-verify")
    ap.add_argument("--batch10-cert", type=pathlib.Path)
    ap.add_argument("--out-panel-dir", type=pathlib.Path, default=EVAL_PANELS_ROOT)
    ap.add_argument("--handoff-out", type=pathlib.Path)
    ap.add_argument("--out-dir", type=pathlib.Path, default=_p("E", "AI_RESEARCH_DATA/runs/v952_wave24_g2_eval_outputs"))
    ap.add_argument("--ev3-mode", choices=["exploratory", "confirmatory"], default="exploratory")
    ap.add_argument("--synthetic-pool", type=pathlib.Path)
    ap.add_argument("--synthetic-run-panel", action="store_true")
    args = ap.parse_args()

    if args.check_wiring:
        print(json.dumps(check_wiring(), indent=2))
        return
    if args.e2e_synthetic_fixture:
        run_e2e_synthetic_fixture()
        return

    if args.run_ev3_panel:
        if args.synthetic_run_panel:
            # Guarded synthetic E2E execution through the REAL `--run-ev3-panel` CLI entry point (`G2-03` & `G2-11` v13)!
            if not args.g2_registry or not args.synthetic_pool or not args.out_panel_dir:
                raise SystemExit("EXECUTION BLOCKED: --synthetic-run-panel requires --g2-registry, --synthetic-pool, and --out-panel-dir.")
            try:
                safe_out_dir = _assert_safe_synthetic_fixture_path(args.out_panel_dir, "synthetic_out_panel_dir")
                safe_reg = _assert_safe_synthetic_fixture_path(args.g2_registry, "synthetic_g2_registry")
                safe_pool = _assert_safe_synthetic_fixture_path(args.synthetic_pool, "synthetic_pool")
                if args.handoff_out is not None:
                    _assert_safe_synthetic_fixture_path(args.handoff_out, "synthetic_handoff_out")
                syn_guard = _build_synthetic_panel_guard(
                    allowed_exact_files=[safe_reg, safe_pool],
                    allowed_readonly_dirs=[safe_reg.parent],
                )
            except (PermissionError, ValueError) as exc:
                raise SystemExit(f"EXECUTION BLOCKED: {exc}") from exc
            v_local = pathlib.Path(__file__).resolve().parent / "g2_stripped_lean_verifier_v3.py"
            panel = {k: list(v) for k, v in MODE_B_BATCH8_PUBLIC_TARGETS.items()}
            def _syn_rank(arm, s, ckpt_sha, pool_rows, targets):
                return {t["target_id"]: [pool_rows[0]["name"]] for t in targets}
            propose_fn, prop_prov = build_checkpoint_backed_ev3_proposer(
                guard=syn_guard, g2_registry_path=safe_reg, panel_targets_by_comp=panel,
                pool_path=safe_pool, is_synthetic_fixture=True, synthetic_rank_fn=_syn_rank,
            )
            def _syn_admit(sp: pathlib.Path, bo: pathlib.Path) -> dict:
                return {"ok": False, "status": "PROOF_SEARCH_FAILED"}
            res_p, rm_p, rm_sha = run_production_ev3_panel_and_write_receipt(
                g2_registry_path=safe_reg,
                panel_targets_by_comp=panel,
                out_panel_dir=safe_out_dir,
                propose_premises_fn=propose_fn,
                admit_fn=_syn_admit,
                proposal_provenance=prop_prov,
                handoff_out_path=args.handoff_out,
                verifier_script_path=v_local,
                guard=syn_guard,
            )
            handoff_p = args.handoff_out if args.handoff_out is not None else (safe_out_dir / "ev3_receipt_handoff.json")
            print(json.dumps({
                "synthetic_cli_run_ev3_panel_complete": True,
                "ev3_results_json": str(res_p),
                "ev3_runner_manifest": str(rm_p),
                "ev3_runner_manifest_sha256": rm_sha,
                "ev3_receipt_handoff": str(handoff_p),
                "ev3_receipt_handoff_sha256": sha256_file(handoff_p),
            }, indent=2))
            return

        if not args.director_authorized:
            raise SystemExit("EXECUTION BLOCKED: --run-ev3-panel requires explicit --director-authorized.")
        if not args.g2_registry:
            raise SystemExit("EXECUTION BLOCKED: --run-ev3-panel requires --g2-registry.")
        if os.path.normcase(os.path.realpath(str(resolve_cross_os_path(args.out_panel_dir)))) != os.path.normcase(os.path.realpath(str(EVAL_PANELS_ROOT))):
            raise SystemExit(f"EXECUTION BLOCKED: production --out-panel-dir must be pinned EVAL_PANELS_ROOT ({EVAL_PANELS_ROOT}).")
        if args.handoff_out is not None:
            try:
                assert_within_dir(resolve_cross_os_path(args.handoff_out), EVAL_PANELS_ROOT, label="production_ev3_receipt_handoff")
            except PermissionError as exc:
                raise SystemExit(f"EXECUTION BLOCKED: production --handoff-out must reside inside EVAL_PANELS_ROOT ({EVAL_PANELS_ROOT}): {exc}") from exc
        guard, _ = verify_and_release_evaluator_guard(args.g2_registry, allow_synthetic_benchmark_only=False)
        b10_path = b10_sha = None
        if args.ev3_mode == "confirmatory":
            if not args.batch10_cert:
                raise SystemExit("EXECUTION BLOCKED: confirmatory --run-ev3-panel requires --batch10-cert.")
            b10_cert = guard.read_json(args.batch10_cert)
            b10_path = pathlib.Path(b10_cert["batch10_summary_path"])
            b10_sha = b10_cert["batch10_summary_sha256"]
        panel, _ = derive_panel_from_terminal_summaries(guard, b10_path, b10_sha, is_synthetic_fixture=False)
        propose_fn, prop_prov = build_checkpoint_backed_ev3_proposer(
            guard=guard, g2_registry_path=args.g2_registry, panel_targets_by_comp=panel, is_synthetic_fixture=False,
        )
        res_p, rm_p, rm_sha = run_production_ev3_panel_and_write_receipt(
            g2_registry_path=args.g2_registry,
            panel_targets_by_comp=panel,
            out_panel_dir=args.out_panel_dir,
            propose_premises_fn=propose_fn,
            proposal_provenance=prop_prov,
            handoff_out_path=args.handoff_out,
            guard=guard,
        )
        handoff_p = args.handoff_out if args.handoff_out is not None else (args.out_panel_dir / "ev3_receipt_handoff.json")
        print(json.dumps({
            "live_ev3_panel_complete": True,
            "ev3_results_json": str(res_p),
            "ev3_runner_manifest": str(rm_p),
            "ev3_runner_manifest_sha256": rm_sha,
            "ev3_receipt_handoff": str(handoff_p),
            "ev3_receipt_handoff_sha256": sha256_file(handoff_p),
        }, indent=2))
        return

    if not args.director_authorized:
        raise SystemExit("EXECUTION BLOCKED: Role 3 evaluator requires explicit --director-authorized after frozen G2 checkpoints.")
    if not args.g2_registry or not args.ev3_results_json or not args.ev3_runner_manifest_sha256:
        raise SystemExit("EXECUTION BLOCKED: --g2-registry, --ev3-results-json, and --ev3-runner-manifest-sha256 are required.")

    summary = run_post_freeze_dual_evaluation(
        g2_registry_path=args.g2_registry,
        ev3_results_json_path=args.ev3_results_json,
        ev3_runner_manifest_sha256=args.ev3_runner_manifest_sha256,
        ev3_receipt_handoff_path=args.ev3_receipt_handoff,
        out_dir=args.out_dir,
        ev3_mode=args.ev3_mode,
        batch10_cert_path=args.batch10_cert,
        dm_score_provider=None,
        is_synthetic_fixture=False,
    )
    print(json.dumps({"live_dual_eval_complete": True, "joint_verdict": summary["joint_iut_decision"]["joint_verdict"]}, indent=2))


if __name__ == "__main__":
    main()
