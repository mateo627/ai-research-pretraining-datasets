"""Fit the RJ-03 controls once. Compare policies at fixed weights and on identical cases."""
from __future__ import annotations

from collections import defaultdict

import numpy as np

from ..rj03 import experiment as original, model, panel
from . import rj03b as halt, rj03c as stability

ARMS = ("joint", "value", "latent", "mismatch", "rule")


def fit(seeds):
    cases = panel.generate()
    records = panel.trajectories(cases)
    # Preserve the earlier initialization, optimizer restarts and order exactly.
    stored = original.fit_stages(cases, records, 60, seeds)
    return {k: v["weights"] for k, v in stored.items()
            if k.split("/")[0] in ARMS and k.split("/")[1] in ("continue", "fixed")
            and (not k.startswith("rule/") or k.endswith(f"/{seeds[0]}"))}


def evaluate(cases, weights, role, seed, dtype, experiments):
    states = [c.state for c in cases]
    inputs = tuple(x.astype(dtype) for x in model.encode(states))
    matrix, traces = stability.rollout(inputs, weights.astype(dtype))
    scores = traces["last"]
    n = len(cases)
    idx = np.arange(n)
    if "B" in experiments:
        online = halt.verify_online(inputs, matrix, scores)
    # Only after prediction, attach the reference and the original budget-based readout.
    lengths = np.array([list(map(len, panel.routes(s))) for s in states])
    gold = lengths.argmin(1)
    budget = np.array([s.budget-2 for s in states])
    at_budget = scores[budget-1, idx]
    if dtype == np.float64:
        _, baseline, _, _ = original.choose(weights, states)
        np.testing.assert_allclose(at_budget, baseline, rtol=1e-11, atol=1e-12)
    stay = matrix[idx, inputs[2].argmax(1), inputs[2].argmax(1)].mean()
    base = dict(panel=cases[0].split, objective=role, seed=seed, precision=dtype.__name__)
    rows, details = [], []
    tol = original.TOL

    def record(name, values, first=None):
        delta = values[:, :, 1] - values[:, :, 0]
        flips, reversals = stability.changes(delta)
        for j, gap in enumerate(delta):
            k = 0 if name == "budget" else j+1
            steps = budget if k == 0 else (k if first is None else np.minimum(k, first))
            margin = gap*(2*gold-1)
            rows.append(dict(**base, readout=name, K=k, n=n, correct=int(((gap > tol) == gold).sum()),
                             ties=int((abs(gap) <= tol).sum()), strict_wrong=int((margin < -tol).sum()),
                             min_margin=float(margin.min()), median_margin=float(np.median(margin)),
                             max_margin=float(margin.max()), mean_fact_stay=float(stay),
                             mean_steps=float(np.mean(steps)),
                             fallbacks="" if first is None else int((first > k).sum()),
                             choice_flips=int(flips[j]), strict_reversals=int(reversals[j])))

    record("budget", at_budget[None, ...])
    record("last", scores)
    if "C" in experiments:
        for name in ("absorb", "sum"):
            record(name, traces[name])
    if "B" in experiments:
        for gap in halt.GAPS:
            first = halt.first_exit(scores, gap)
            slots = np.minimum(np.arange(1, len(scores)+1)[:, None], first)
            record(f"exit_{gap:.2f}", scores[slots-1, idx], first)
    for i, case in enumerate(cases):
        row = dict(**base, family=case.family, key=case.key, left=int(lengths[i, 0]),
                   right=int(lengths[i, 1]), gold=int(gold[i]))
        if "B" in experiments:
            picks, times, fallback = online
            row.update(exit_choice=int(picks[i]), exit_step=int(times[i]), fallback=int(fallback[i]))
        if "C" in experiments:
            sign = 2*gold[i]-1
            gaps = scores[:, i, 1]-scores[:, i, 0]
            wins = gaps*sign > tol
            loss = (gaps*sign < -tol) & np.maximum.accumulate(wins)
            row.update(first_strict_win=int(wins.argmax()+1) if wins.any() else "",
                       first_later_strict_loss=int(loss.argmax()+1) if loss.any() else "")
            for k in (10, 13, 16):
                for name, val in traces.items():
                    row[f"{name}_margin_{k}"] = float((val[k-1, i, 1]-val[k-1, i, 0])*sign)
        details.append(row)
    return rows, details


def score(groups, weights, experiments):
    rows, decisions = [], []
    for key, values in sorted(weights.items()):
        arm, _, seed = key.split("/")
        w = np.asarray(values)
        if w.shape != (len(model.FEATURES),) or not np.isfinite(w).all():
            raise ValueError("Invalid fitted weights")
        for cases in groups.values():
            for dtype in ((np.float64, np.float32) if arm == "joint" else (np.float64,)):
                curves, details = evaluate(cases, w, arm, int(seed), dtype, experiments)
                rows.extend(curves)
                decisions.extend(details)
    return rows, decisions


def report(rows, experiments, count, full):
    lines = ["# RECUR-JEPA · " + " and ".join("RJ-03"+e for e in experiments), "",
             (f"Lean replay checked {count} generated scripts." if count else
              "**Synthetic fixture only. No Lean verification.**"),
             "Full panel." if full else "Smoke subset, one seed. Use the full panel for comparisons.",
             "", "Correct shorter openings per seed in float64. Ranges show the minimum and maximum "
             "across seeds. Each row reuses the same cases. The fixed rule has no seed variation.", ""]
    grouped = defaultdict(list)
    for r in rows:
        if r["precision"] == "float64":
            grouped[r["panel"], r["objective"], r["readout"], r["K"]].append(r)

    def cell(key, metric="correct"):
        values = [round(r[metric], 3) for r in grouped[key]]
        return str(min(values)) if min(values) == max(values) else f"{min(values)}–{max(values)}"

    for e in experiments:
        if e == "B":
            cols = [("last", 16), ("exit_0.01", 16), ("exit_0.10", 16), ("exit_0.25", 16), ("exit_0.50", 16)]
            lines += ["## RJ-03B · Adaptive halting", "",
                      "The primary gap is 0.10 with a 16-step cap. Mean steps use this policy. "
                      "A missed threshold falls back to the last step.", "",
                      "| Panel | Model | N | Last | 0.01 | 0.10 | 0.25 | 0.50 | Mean steps |"]
        else:
            cols = [("budget", 0), ("last", 10), ("last", 13), ("last", 16), ("sum", 16), ("absorb", 13)]
            lines += ["## RJ-03C · Recurrent stability", "",
                      "The budget reference uses the known proof horizon. Last reads a fixed step, "
                      "sum accumulates scores and absorb retains all probability at the fact.", "",
                      "| Panel | Model | N | Budget | Last 10 | Last 13 | Last 16 | Sum 16 | Absorb 13 |"]
        lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
        for panel_name, arm in sorted({k[:2] for k in grouped}):
            key = (panel_name, arm)
            n = grouped[key+cols[0]][0]["n"]
            vals = [cell(key+c) for c in cols]
            if e == "B":
                vals.append(cell(key+("exit_0.10", 16), "mean_steps"))
            lines.append("| " + " | ".join([panel_name, arm, str(n), *vals]) + " |")
        lines.append("")
    lines += ["The audit also computes full traces. Step counts describe policy work. "
              "No latency, GPU savings or general theorem-proving improvement is inferred.",
              "Both scripts can prove the goal. Only the shorter one fits the generated budget. "
              "Lean checks proof validity where enabled. The distance comparison uses graph algorithms."]
    return "\n".join(lines)+"\n"
