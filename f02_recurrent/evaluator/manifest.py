"""
Fail-Closed Input, Toolchain, Baseline & Exclusion Authentication (§6.1 of F02 spec).

Uses explicit ValueError/RuntimeError checks (NEVER Python `assert`) so all checks
remain active even under `python -O`.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

# Pinned absolute runtime artifacts from Astra P0 independent audit (0b14ab43...)
PINNED_LEAN_BIN = "/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/bin/lean"
PINNED_LEAN_LIB = "/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/lib/lean/libleanshared.so"
PINNED_OAI_CACHE = "/opt/research_cache/oai_kernel_v4341"

PINNED_RUNTIME_HASHES = {
    "lean_bin": (PINNED_LEAN_BIN, "e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550"),
    "libleanshared": (PINNED_LEAN_LIB, "6b30cc963d065fc9d2f87f7e9cbe0682b23000ae5425bccd769c5d477fa74f13"),
    "lean_toolchain": (f"{PINNED_OAI_CACHE}/lean-toolchain", "d5edba4e4b8faad9c1baeadb265716d20d03be4d1a2647dc5e35b0c0325bea7b"),
    "lakefile": (f"{PINNED_OAI_CACHE}/lakefile.lean", "039ff65d885843a79d73fafeee0746e1a0df489efe7796ae8dc224ec0f402772"),
    "lake_manifest": (f"{PINNED_OAI_CACHE}/lake-manifest.json", "614bf473650976788a1d32be5d18cfe0b018a6d19b553a907e720fd53b2841d0"),
    "mathlib_tuple_basic_olean": (
        f"{PINNED_OAI_CACHE}/.lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Data/Fin/Tuple/Basic.olean",
        "3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2",
    ),
    "mathlib_root_olean": (
        f"{PINNED_OAI_CACHE}/.lake/packages/mathlib/.lake/build/lib/lean/Mathlib.olean",
        "065be85a86482547d3349f913e9aedc228bd81c651937d0a7e0550a112ef94fc",
    ),
}

PINNED_DEV_INPUT_HASHES = {
    "v3_roster": (
        "/mnt/rsi-lab/work/path2_pilot/pilot_v3/p2_v3_exclusive_dev_roster.json",
        "bbbf8569a8e1f0c5ecc840b105678176b6e29b5bd151d830b0c4619077173af2",
    ),
    "v3_allowlist": (
        "/mnt/rsi-lab/work/path2_pilot/pilot_v3/exclusive_dev_module_allowlist.json",
        "65a60b4dbd94479d261f16b58e1959d6dd50f868b4dc28ed79e677dd60d96a6b",
    ),
    "v3_summary": (
        "/mnt/rsi-lab/work/path2_pilot/pilot_v3/pilot_v3_summary.json",
        "3edd898e9b1721a0b6910fa223042663843cff71d2bb0d8f6146e42f0762f981",
    ),
    "v3_baseline_ledger": (
        "/mnt/rsi-lab/work/path2_pilot/pilot_v3/per_attempt_ledger.jsonl",
        "3abdae1c37553009b592a158317b9a4645761cf25d21c686e3f263fce594a6a5",
    ),
    "f01_clean_oai_allowlist": (
        "/mnt/rsi-lab/work/f01_heavy_train/data/clean_oai_modules_allowlist.json",
        "9bf92ffd7ef49481309151e367a35144280dd3f41a7957f4fa4d653ae68cb2d0",
    ),
}

# Exact 18 minimum excluded roster IDs from Astra P0 audit (Set SHA-256 = 15e7103dc63ceeb707b6902a0f515e16f16c79fb8aa899cba5f340214fe05bd1)
PINNED_EXCLUDED_18_IDS: Tuple[str, ...] = (
    "p2v3::AtomicGaussian::real_mul_bounds::38f1ea2a",
    "p2v3::BalancedRyser::choose_le_exp_mul_div_pow::47476b40",
    "p2v3::BalancedRyser::neg_two_mul_le_log_one_sub::506b4b2e",
    "p2v3::Brenier::midpoint_derivative_ge_geometric_mean::c8ec4ee4",
    "p2v3::CubicTorus::smoothTransition_deriv_zero_gt::3c7284df",
    "p2v3::CubicTorus::smoothTransition_deriv_zero_neg::d71489fb",
    "p2v3::DimensionTenPair::sqrtTwo_ne::40207fb8",
    "p2v3::FalconerAllDimensions::sqrt_dimension_le::48011095",
    "p2v3::HeilbronnTriangle::sample_half_le_nat_floor::d2baab49",
    "p2v3::PowerFreeValues::leadingCoeff_nonneg_of_eventually_nat_eval_nonneg::0620bdf4",
    "p2v3::PowerFreeValues::succ_le_geometric::088ef62c",
    "p2v3::SKFullSupport::abs_sub_upper::a31ef90f",
    "p2v3::SKFullSupport::tanh_nonneg_of_nonneg::f8bbfa65",
    "p2v3::SLELowerPositivity::gaussian_square_integral::a0d3bd39",
    "p2v3::SLELowerPositivity::gaussian_square_memLp::cecd73a0",
    "p2v3::SLELowerPositivity::measurable_real_gradient::4ad17a9b",
    "p2v3::TorsionFreeZeroDivisors::disk_mem::cdb9db26",
    "p2v3::TorsionFreeZeroDivisors::finRotate_same::4efd331a",
)
PINNED_EXCLUDED_18_SET_SHA256 = "15e7103dc63ceeb707b6902a0f515e16f16c79fb8aa899cba5f340214fe05bd1"


def sha256_file(path: str | Path) -> str:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Required pinned file missing: {p}")
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def sha256_id_list(ids: List[str]) -> str:
    payload = "".join(f"{x}\n" for x in ids).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def authenticate_pinned_files(pin_table: Dict[str, Tuple[str, str]]) -> Dict[str, str]:
    """Fail-closed unconditional SHA-256 verification (immune to `python -O`)."""
    verified: Dict[str, str] = {}
    for label, (fpath, expected) in pin_table.items():
        actual = sha256_file(fpath)
        if actual != expected:
            raise RuntimeError(
                f"PIN_HASH_MISMATCH[{label}]: {fpath} actual={actual} != expected={expected}"
            )
        verified[label] = actual
    return verified


def build_offline_lean_path(cache_root: str = PINNED_OAI_CACHE) -> str:
    """
    Construct deterministic offline LEAN_PATH from the pinned cache without calling `lake env`.
    Includes every compiled package lib directory under `.lake/packages/*/.lake/build/lib/lean`
    plus the root project build lib if present.
    """
    root = Path(cache_root)
    if not root.is_dir():
        raise FileNotFoundError(f"Pinned Lean cache missing: {root}")
    dirs: List[str] = []
    pkg_root = root / ".lake" / "packages"
    if pkg_root.is_dir():
        for pkg in sorted(pkg_root.iterdir()):
            lib_dir = pkg / ".lake" / "build" / "lib" / "lean"
            if lib_dir.is_dir():
                dirs.append(str(lib_dir))
    root_lib = root / ".lake" / "build" / "lib" / "lean"
    if root_lib.is_dir():
        dirs.append(str(root_lib))
    if not dirs:
        raise RuntimeError(f"No compiled .olean directories found under {cache_root}")
    return ":".join(dirs)


@dataclass
class BaselineJoinResult:
    total_roster: int
    baseline_solved_ids: Set[str]
    baseline_timeout_ids: Set[str]
    baseline_completed_miss_ids: Set[str]
    excluded_18_ids: Set[str]
    provisional_eligible_targets: List[dict]
    reconciliation: Dict[str, int]


def authenticate_and_join_dev_roster(
    runtime_pins: Dict[str, Tuple[str, str]] = PINNED_RUNTIME_HASHES,
    dev_pins: Dict[str, Tuple[str, str]] = PINNED_DEV_INPUT_HASHES,
    excluded_ids: Tuple[str, ...] = PINNED_EXCLUDED_18_IDS,
    expected_excluded_sha: str = PINNED_EXCLUDED_18_SET_SHA256,
) -> Tuple[Dict[str, str], BaselineJoinResult]:
    """
    Fail-closed authentication of runtime + dev inputs + exact 1-to-1 baseline ledger join
    + exact 18-exclusion binding + zero F01 training module overlap.
    """
    verified_hashes = {}
    verified_hashes.update(authenticate_pinned_files(runtime_pins))
    verified_hashes.update(authenticate_pinned_files(dev_pins))

    # Verify exact 18 exclusion set digest
    sorted_ex = sorted(excluded_ids)
    if len(set(sorted_ex)) != len(sorted_ex):
        raise ValueError("Duplicate ID in exclusion set")
    ex_sha = sha256_id_list(sorted_ex)
    if ex_sha != expected_excluded_sha:
        raise RuntimeError(f"EXCLUSION_SET_SHA_MISMATCH: {ex_sha} != {expected_excluded_sha}")
    excluded_set = set(sorted_ex)

    roster_data = json.load(open(dev_pins["v3_roster"][0]))
    targets: List[dict] = roster_data["targets"]
    if not targets:
        raise ValueError("Empty roster")

    # Verify unique target IDs and zero overlap with F01 clean OAI training modules
    f01_allow_mods = set(json.load(open(dev_pins["f01_clean_oai_allowlist"][0]))["clean_oai_modules"])
    dev_allow_by_comp = json.load(open(dev_pins["v3_allowlist"][0]))["exclusive_modules_by_component"]
    roster_by_id: Dict[str, dict] = {}
    for t in targets:
        tid = t["target_id"]
        if tid in roster_by_id:
            raise ValueError(f"Duplicate target_id in roster: {tid}")
        mod = t["source_module"]
        if mod in f01_allow_mods:
            raise RuntimeError(f"CONTAMINATION: roster module {mod} present in F01 train allowlist!")
        comp = t["component_id"]
        if comp not in dev_allow_by_comp or mod not in set(dev_allow_by_comp[comp]):
            raise RuntimeError(f"OWNERSHIP_ERROR: {tid} module {mod} not exclusively owned by {comp}")
        roster_by_id[tid] = t

    # Verify all 18 excluded IDs resolve cleanly in the roster
    missing_ex = excluded_set - set(roster_by_id.keys())
    if missing_ex:
        raise RuntimeError(f"Missing excluded IDs in roster: {sorted(missing_ex)}")

    # Parse baseline ledger (arm == 'NO_PREMISES') with strict 1-to-1 coverage
    baseline_status: Dict[str, str] = {}
    with open(dev_pins["v3_baseline_ledger"][0]) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("arm") != "NO_PREMISES":
                continue
            tid = rec.get("target_id")
            if tid not in roster_by_id:
                raise RuntimeError(f"Unknown target_id in baseline ledger: {tid}")
            if tid in baseline_status:
                raise RuntimeError(f"Duplicate NO_PREMISES baseline record for {tid}")
            st = rec.get("status")
            if not st:
                raise RuntimeError(f"Missing baseline status for {tid}")
            baseline_status[tid] = st

    missing_base = set(roster_by_id.keys()) - set(baseline_status.keys())
    if missing_base:
        raise RuntimeError(f"Incomplete baseline ledger: missing {len(missing_base)} targets")

    solved_ids: Set[str] = set()
    timeout_ids: Set[str] = set()
    miss_ids: Set[str] = set()
    for tid, st in baseline_status.items():
        if st == "ADMITTED_KERNEL_VERIFIED":
            solved_ids.add(tid)
        elif st == "SINGLE_TARGET_WALL_TIMEOUT":
            timeout_ids.add(tid)
        elif st == "PROOF_SEARCH_FAILED":
            miss_ids.add(tid)
        else:
            raise RuntimeError(f"Unrecognized baseline terminal status {st!r} for {tid}")

    # Cross-check against pinned summary counts
    v3_sum = json.load(open(dev_pins["v3_summary"][0]))
    if len(solved_ids) != v3_sum["baseline_solved_excluded"]:
        raise RuntimeError(f"Baseline solve count mismatch: ledger={len(solved_ids)} != summary={v3_sum['baseline_solved_excluded']}")
    if len(timeout_ids) != v3_sum["baseline_infra_errors"]:
        raise RuntimeError(f"Baseline infra count mismatch: ledger={len(timeout_ids)} != summary={v3_sum['baseline_infra_errors']}")
    if len(miss_ids) != v3_sum["eligible_non_baseline_targets"]:
        raise RuntimeError(f"Baseline miss count mismatch: ledger={len(miss_ids)} != summary={v3_sum['eligible_non_baseline_targets']}")

    # Provisional eligible targets: ONLY completed baseline misses AND NOT in 18 exclusions
    provisional = [
        t for t in targets
        if t["target_id"] in miss_ids and t["target_id"] not in excluded_set
    ]

    join_res = BaselineJoinResult(
        total_roster=len(targets),
        baseline_solved_ids=solved_ids,
        baseline_timeout_ids=timeout_ids,
        baseline_completed_miss_ids=miss_ids,
        excluded_18_ids=excluded_set,
        provisional_eligible_targets=provisional,
        reconciliation={
            "total_roster": len(targets),
            "baseline_solves": len(solved_ids),
            "baseline_timeouts_quarantined": len(timeout_ids),
            "baseline_completed_misses": len(miss_ids),
            "exclusions_total": len(excluded_set),
            "exclusions_intersecting_solves": len(excluded_set & solved_ids),
            "exclusions_intersecting_misses": len(excluded_set & miss_ids),
            "provisional_eligible_count": len(provisional),
        },
    )
    return verified_hashes, join_res


def select_sorted_round_robin(targets: List[dict], cap: int) -> List[dict]:
    """Deterministic round-robin across sorted component_id and sorted target_id."""
    if cap <= 0:
        raise ValueError(f"cap must be > 0, got {cap}")
    if cap > len(targets):
        raise ValueError(f"Requested cap={cap} exceeds available eligible targets={len(targets)}; refusing silent shrink")
    by_comp: Dict[str, List[dict]] = {}
    for t in targets:
        by_comp.setdefault(t["component_id"], []).append(t)
    for ck in by_comp:
        by_comp[ck].sort(key=lambda x: x["target_id"])
    comp_keys = sorted(by_comp.keys())
    selected: List[dict] = []
    r_idx = 0
    while len(selected) < cap:
        added = False
        for ck in comp_keys:
            if r_idx < len(by_comp[ck]):
                selected.append(by_comp[ck][r_idx])
                added = True
                if len(selected) == cap:
                    break
        if not added:
            break
        r_idx += 1
    return selected
