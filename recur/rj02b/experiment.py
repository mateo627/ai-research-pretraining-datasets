"""Matched runs. Fit and normalize on training cases only."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from .evaluate import evaluate, paired_summary, pairing
from .model import (
    ACTIONS,
    ARMS,
    BATCH,
    HIDDEN,
    LR,
    direct_target,
    encode_target,
    fit,
    predict,
)
from .views import VIEWS, WIDTH, features, successor


def budget(train_states, test_states, epochs):
    rows = train_states * 2
    return {
        "training_transitions": rows,
        "test_states": test_states,
        "actions_per_state": 2,
        "attempts_per_state": 1,
        "epochs": epochs,
        "batch": BATCH,
        "learning_rate": LR,
        "updates": epochs * rows // BATCH,
        "examples_seen": epochs * rows,
        "input_width": WIDTH,
        "hidden": HIDDEN,
    }


def _signature(array):
    return hashlib.sha256(array.tobytes()).hexdigest()


def run(panel, transitions, seeds, epochs, out: Path, evidence):
    """Return paired estimates; the caller attaches the evidence level."""
    from .model import initialize

    if len(transitions) != 2 * len(panel) or any(
        transitions[2 * i + k]["key"] != f"{case.key}/{k}"
        for i, case in enumerate(panel)
        for k in (0, 1)
    ):
        raise ValueError("Trace identity or order mismatch")
    train = [c for c in panel if c.split == "train"]
    held = [c for c in panel if c.split == "test"]
    if {c.family for c in train} & {c.family for c in held}:
        raise ValueError("Overlapping template families")
    pairing(train)
    pairing(held)
    train_mask = np.array([c.split == "train" for c in panel])
    tr = np.repeat(train_mask, 2)
    act = np.array([ACTIONS.index(a) for c in panel for a in c.actions])
    closed = np.array([r["closed"] for r in transitions], dtype=bool)
    truth = encode_target([successor(r["after"]) for r in transitions])
    targets = {"predict": truth[tr], "direct": direct_target(closed[tr])}
    outcome = closed[~tr].reshape(-1, 2)
    if not (outcome.sum(axis=1) == 1).all():
        raise ValueError("Expected exactly one correct choice per state")

    plan = budget(len(train), len(held), epochs)
    template = initialize(np.random.default_rng(0))
    plan["parameters"] = sum(t.size for t in template.values())
    plan["dense_macs_per_forward"] = template["encoder"].size + template["head"].size
    plan["seeds"] = seeds
    plan["constant_choice"] = float(outcome[:, 0].mean())
    plan["paired_test_cases"] = len(held) // 2
    plan["training_families"] = sorted({c.family for c in train})
    plan["test_families"] = sorted({c.family for c in held})

    # A grammar-specific symbolic reference. Neither model has access to its decision.
    def symbolic(state):
        ctx, goal = dict(state["hypotheses"]), state["goal"]
        left = ctx["lh"][1] if "lh" in ctx else goal[1][2]
        return 0 if left == ctx["h"] else 1

    policy = [symbolic(r["before"]) for i, r in enumerate(transitions) if i % 2 == 0 and not tr[i]]
    plan["symbolic_choice"] = float((policy == outcome.argmax(axis=1)).mean())
    models = out / "models"
    models.mkdir()
    metrics, decisions, timing = [], [], {}
    for view in VIEWS:
        start = perf_counter()
        x = np.array(
            [
                features(view, c.statement, transitions[2 * i]["before"])
                for i, c in enumerate(panel)
            ],
            dtype=np.float32,
        )
        if len({_signature(v) for v in x}) != len(panel):
            raise ValueError(f"{view}: representation collision between states")
        xtr, xte = np.repeat(x[train_mask], 2, axis=0), np.repeat(x[~train_mask], 2, axis=0)
        timing[view] = {"feature_seconds": perf_counter() - start}
        for seed in seeds:
            for arm in ARMS:
                start = perf_counter()
                w = fit(xtr, act[tr], targets[arm], seed, epochs)
                elapsed = perf_counter() - start
                run_id = f"{view}-{arm}-{seed}"
                np.savez(models / f"{run_id}.npz", **w)
                start = perf_counter()
                test_z = predict(w, xte, act[~tr]).reshape(len(held), 2, -1)
                timing[view][run_id] = {
                    "fit_seconds": elapsed,
                    "forward_seconds": perf_counter() - start,
                }
                train_z = predict(w, xtr, act[tr]).reshape(len(train), 2, -1)
                result, rows = evaluate(
                    arm,
                    train,
                    held,
                    train_z,
                    test_z,
                    truth[~tr].reshape(len(held), 2, -1),
                    outcome.argmax(axis=1),
                    seed,
                )
                metrics.append(dict(view=view, arm=arm, seed=seed, **result))
                decisions.extend(
                    dict(evidence=evidence, view=view, arm=arm, seed=seed, **row) for row in rows
                )
    with (out / "decisions.csv").open("w", encoding="utf-8", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(decisions[0]))
        writer.writeheader()
        writer.writerows(decisions)
    (out / "timing.json").write_text(json.dumps(timing, indent=2), encoding="utf-8")
    summaries = {view: paired_summary(metrics, seeds, view) for view in VIEWS}
    return {"budget": plan, "summary": summaries, "runs": metrics}
