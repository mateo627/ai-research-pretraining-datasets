"""
F02-REC §6.6 Statistical Estimands & Component-Clustered Bootstrap.

Strictly separates:
  - Greedy hit@1 (slot 1)
  - Observed mixed hit@k (1 greedy + k-1 sampled slots)
  - Homogeneous unbiased pass@k = 1 - C(n - c_i, k) / C(n, k) on stochastic draws ONLY
  - Paired per-target wins/losses/ties and 10,000-replicate component-clustered bootstrap 95% CIs (seed 20261209)
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

import numpy as np


def unbiased_pass_at_k_single(n: int, c: int, k: int) -> float:
    """Stable exact 1 - C(n - c, k) / C(n, k) for 1 <= k <= n."""
    if k < 1 or n < k:
        raise ValueError(f"Invalid pass@k arguments: n={n}, c={c}, k={k}")
    if c < 0 or c > n:
        raise ValueError(f"Invalid success count c={c} for n={n}")
    if n - c < k:
        return 1.0
    # Compute product_{j=0}^{k-1} (n - c - j) / (n - j) stably
    prod = 1.0
    for j in range(k):
        prod *= float(n - c - j) / float(n - j)
    return 1.0 - prod


def compute_arm_metrics(
    target_records: List[Dict[str, Any]],
    k_mixed: int,
    k_homogeneous_list: List[int],
) -> Dict[str, Any]:
    """
    target_records: list of dicts with:
      - target_id: str
      - component_id: str
      - greedy_accepted: bool (slot 1)
      - stochastic_accepted: list[bool] (slots 2..n_stoch+1, length n_stoch >= 0)
    """
    N = len(target_records)
    if N == 0:
        raise ValueError("Cannot compute metrics on empty target list")
    if k_mixed < 1:
        raise ValueError(f"k_mixed must be >= 1, got {k_mixed}")

    greedy_hits = 0
    mixed_hits = 0
    by_comp_greedy: Dict[str, List[int]] = {}
    by_comp_mixed: Dict[str, List[int]] = {}
    homog_sums: Dict[int, float] = {k: 0.0 for k in k_homogeneous_list}

    for rec in target_records:
        g = 1 if rec["greedy_accepted"] else 0
        stoch = [1 if x else 0 for x in rec["stochastic_accepted"]]
        all_slots = [g] + stoch
        if len(all_slots) < k_mixed:
            raise ValueError(f"Target {rec['target_id']} has {len(all_slots)} slots < k_mixed={k_mixed}")
        m = 1 if any(all_slots[:k_mixed]) else 0
        greedy_hits += g
        mixed_hits += m
        cid = rec["component_id"]
        by_comp_greedy.setdefault(cid, []).append(g)
        by_comp_mixed.setdefault(cid, []).append(m)

        n_s = len(stoch)
        c_s = sum(stoch)
        for kh in k_homogeneous_list:
            homog_sums[kh] += unbiased_pass_at_k_single(n_s, c_s, kh)

    macro_greedy = float(np.mean([np.mean(v) for v in by_comp_greedy.values()]))
    macro_mixed = float(np.mean([np.mean(v) for v in by_comp_mixed.values()]))
    return {
        "n_targets": N,
        "n_clusters": len(by_comp_greedy),
        "greedy_hit_at_1_count": greedy_hits,
        "greedy_hit_at_1": greedy_hits / float(N),
        "macro_component_greedy_hit_at_1": macro_greedy,
        f"observed_mixed_hit_at_{k_mixed}_count": mixed_hits,
        f"observed_mixed_hit_at_{k_mixed}": mixed_hits / float(N),
        f"macro_component_mixed_hit_at_{k_mixed}": macro_mixed,
        "homogeneous_pass_at_k": {f"pass@{kh}": homog_sums[kh] / float(N) for kh in k_homogeneous_list},
    }


def paired_component_bootstrap(
    outcomes_a: Dict[str, Tuple[str, int]],
    outcomes_b: Dict[str, Tuple[str, int]],
    n_replicates: int = 10000,
    seed: int = 20261209,
) -> Dict[str, Any]:
    """
    Paired difference (B - A) with component-clustered bootstrap (10,000 replicates, seed 20261209).
    outcomes_a/b map target_id -> (component_id, binary_outcome 0/1).
    """
    tids = sorted(outcomes_a.keys())
    if tids != sorted(outcomes_b.keys()) or not tids:
        raise ValueError("Paired arms must have identical non-empty target IDs")

    # Group paired outcomes by independent component cluster
    clusters: Dict[str, List[Tuple[int, int]]] = {}
    wins_b = 0
    losses_b = 0
    ties_both_1 = 0
    ties_both_0 = 0
    for tid in tids:
        ca, ya = outcomes_a[tid]
        cb, yb = outcomes_b[tid]
        if ca != cb:
            raise ValueError(f"Component mismatch on {tid}: {ca} != {cb}")
        clusters.setdefault(ca, []).append((int(ya), int(yb)))
        if yb > ya:
            wins_b += 1
        elif yb < ya:
            losses_b += 1
        elif yb == 1:
            ties_both_1 += 1
        else:
            ties_both_0 += 1

    c_keys = sorted(clusters.keys())
    n_c = len(c_keys)
    c_sizes = np.array([len(clusters[ck]) for ck in c_keys], dtype=np.float64)
    c_sum_a = np.array([sum(p[0] for p in clusters[ck]) for ck in c_keys], dtype=np.float64)
    c_sum_b = np.array([sum(p[1] for p in clusters[ck]) for ck in c_keys], dtype=np.float64)
    c_mean_diff = (c_sum_b - c_sum_a) / c_sizes

    point_tw = float((c_sum_b.sum() - c_sum_a.sum()) / c_sizes.sum())
    point_mc = float(c_mean_diff.mean())

    if n_c < 2:
        return {
            "n_targets": len(tids),
            "n_clusters": n_c,
            "limited_clusters_warning": True,
            "wins_b_over_a": wins_b,
            "losses_b_vs_a": losses_b,
            "ties_both_solved": ties_both_1,
            "ties_both_unsolved": ties_both_0,
            "target_weighted_diff": point_tw,
            "target_weighted_ci95": None,
            "macro_component_diff": point_mc,
            "macro_component_ci95": None,
        }

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n_c, size=(n_replicates, n_c))
    boot_sizes = c_sizes[idx].sum(axis=1)
    boot_tw = (c_sum_b[idx].sum(axis=1) - c_sum_a[idx].sum(axis=1)) / boot_sizes
    boot_mc = c_mean_diff[idx].mean(axis=1)

    ci_tw = [float(np.percentile(boot_tw, 2.5)), float(np.percentile(boot_tw, 97.5))]
    ci_mc = [float(np.percentile(boot_mc, 2.5)), float(np.percentile(boot_mc, 97.5))]

    return {
        "n_targets": len(tids),
        "n_clusters": n_c,
        "limited_clusters_warning": n_c < 10,
        "wins_b_over_a": wins_b,
        "losses_b_vs_a": losses_b,
        "ties_both_solved": ties_both_1,
        "ties_both_unsolved": ties_both_0,
        "target_weighted_diff": point_tw,
        "target_weighted_ci95": ci_tw,
        "macro_component_diff": point_mc,
        "macro_component_ci95": ci_mc,
        "cluster_sizes": {ck: int(len(clusters[ck])) for ck in c_keys},
        "bootstrap_replicates": n_replicates,
        "bootstrap_seed": seed,
    }
