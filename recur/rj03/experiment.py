"""Fit on named training shapes, freeze decisions, then compare with replayed traces."""
from __future__ import annotations

from collections import defaultdict
import csv

import numpy as np

from . import model
from .panel import follow

TOL = 1e-8
SPLITS = ("retention", "transfer", "fork")


def choose(w, states, reset=False):
    """Return predictions from visible inputs only, including a fixed-budget curve."""
    inputs = model.encode(states)
    depth = np.array([s.budget-2 for s in states])
    _, outputs = model.roll(w, inputs, int(depth.max()), reset)
    pred = np.stack(outputs[1:])  # unroll step, case, opening, destination
    if not np.isfinite(pred).all():
        raise ValueError("Nonfinite predictions")
    mass = np.einsum("tijk,ik->tij", pred, inputs[2])
    idx = np.arange(len(states))
    scores = mass[depth-1, idx]
    gap = scores[:, 1] - scores[:, 0]
    choice = (gap > TOL).astype(int)
    return choice, scores, pred, mass


def evaluate_forks(w, cases, records, reset):
    """Commit to one side before computing scores for the two available rules."""
    picked, scores, _, _ = choose(w, [c.state for c in cases], reset)
    next_states = [follow(c.state, k) for c, k in zip(cases, picked, strict=True)]
    second, next_scores, _, _ = choose(w, next_states, reset)
    budget = np.array([c.state.budget for c in cases])
    costs = np.array([[p["cost"] for p in records[c.key]] for c in cases])
    good = costs.reshape(-1, 2, 2).min(2) <= budget[:, None]
    idx = np.arange(len(cases))
    selected = costs[idx, 2*picked+second]
    outcome = selected <= budget
    views = defaultdict(list)
    for c, hit in zip(cases, outcome, strict=True):
        views[c.family].append(bool(hit))
    pos = {(c.family, c.rename, c.switch, c.reverse, c.inner): i for i, c in enumerate(cases)}
    peer = [pos[c.family, c.rename, c.switch, c.reverse, 1-c.inner] for c in cases]
    stats = dict(
        cases=len(cases), hits=int(outcome.sum()), within_budget=float(outcome.mean()),
        first_hit=float(good[idx, picked].mean()),
        family_hits={k: sum(v) for k, v in sorted(views.items())},
        all_views=float(np.mean([all(v) for v in views.values()])),
        regret=float((selected-budget).mean()),
        brier=float(((scores-good)**2).mean()),
        inner_both=float((outcome & outcome[peer]).mean()),
        first_ties=int((np.abs(scores[:, 0]-scores[:, 1]) <= TOL).sum()),
        second_ties=int((np.abs(next_scores[:, 0]-next_scores[:, 1]) <= TOL).sum()),
    )
    rows = [
        dict(key=c.key, family=c.family, choice=int(picked[i]), second=int(second[i]),
             budget=int(budget[i]), cost=int(selected[i]), success=int(outcome[i]),
             left=float(scores[i, 0]), right=float(scores[i, 1]),
             second_left=float(next_scores[i, 0]), second_right=float(next_scores[i, 1]))
        for i, c in enumerate(cases)
    ]
    return stats, rows


def evaluate(w, cases, records, reset):
    if cases[0].split == "fork":
        return evaluate_forks(w, cases, records, reset)
    picked, scores, dist, mass = choose(w, [c.state for c in cases], reset)
    truth = [records[c.key] for c in cases]
    costs = np.array([[r["cost"] for r in row] for row in truth])
    budget = np.array([c.state.budget for c in cases])
    ok = costs <= budget[:, None]
    if not np.all(ok.sum(1) == 1):
        raise ValueError("Each choice must have exactly one in-budget continuation")
    idx = np.arange(len(cases))
    selected = costs[idx, picked]
    outcome = selected <= budget
    delta = scores[:, 1]-scores[:, 0]
    pos = {(c.family, c.rename, c.switch, c.reverse): i for i, c in enumerate(cases)}
    def peer(field):
        return np.array([pos[(c.family, c.rename ^ (field == "rename"),
                              c.switch ^ (field == "switch"), c.reverse ^ (field == "reverse"))]
                         for c in cases])

    # Diagnose only after decisions. Stop at the allowed horizon, before assumption.
    forecast = (dist @ model.TEACHER) @ model.TEACHER.T
    labels = np.array([[[r["goals"][min(k, len(r["goals"])-1)] for r in row]
                        for row in truth] for k in range(1, len(dist)+1)])
    hit = forecast.argmax(-1) == labels
    active = np.arange(len(dist))[:, None] < (budget-2)
    by_k = {}
    for k in (1, 2, 4, 8, 10):
        if k > len(dist):
            continue
        y = mass[np.minimum(k, budget-2)-1, idx]
        at_k = (y[:, 1]-y[:, 0] > TOL).astype(int)
        by_k[str(k)] = float(ok[idx, at_k].mean())
    all_views = defaultdict(list)
    for c, success in zip(cases, outcome, strict=True):
        all_views[c.family].append(bool(success))
    stats = dict(
        cases=len(cases), hits=int(outcome.sum()), within_budget=float(outcome.mean()),
        family_hits={k: sum(v) for k,v in sorted(all_views.items())},
        all_views=float(np.mean([all(v) for v in all_views.values()])),
        regret=float((selected-budget).mean()),
        brier=float(((scores-ok)**2).mean()),
        next_goal_top1=float(hit[0].mean()),
        future_goal_top1=float(hit[active].mean()),
        ties=int((np.abs(delta) <= TOL).sum()),
        counterfactual_both=float((outcome & outcome[peer("switch")]).mean()),
        changed_on_rewire=float((picked != picked[peer("switch")]).mean()),
        order_consistency=float((picked != picked[peer("reverse")]).mean()),
        rename_consistency=float((picked == picked[peer("rename")]).mean()),
        curve=by_k,
    )
    rows = [
        dict(key=c.key, family=c.family, choice=int(picked[i]), budget=int(budget[i]),
             cost=int(selected[i]), success=int(outcome[i]), left=float(scores[i, 0]),
             right=float(scores[i, 1]))
        for i,c in enumerate(cases)
    ]
    return stats, rows


def accepted(cases, records, choices):
    return [(c, int(k)) for c,k in zip(cases, choices, strict=True)
            if records[c.key][k]["cost"] <= c.state.budget]


def fit_stages(panel, records, steps, seeds):
    groups = {s: [c for c in panel if c.split == s] for s in ("early", "later")}
    stored = {}
    for seed in seeds:
        def save(arm, stage, w, **info):
            stored[f"{arm}/{stage}/{seed}"] = dict(weights=w.tolist(), **info)

        init = model.initial(seed)
        save("random", "init", init)
        # A fixed preference for following implications backwards, with an absorbing fact.
        save("rule", "fixed", np.array([0., 6., 0., 0., 6., 0.]))
        for arm in model.ARMS:
            first, data = model.fit(init, groups["early"], records, arm, steps)
            save(arm, "first", first, **data)
            for stage, split in [("continue", "later"), ("repeat", "early")]:
                w, data = model.fit(first, groups[split], records, arm, steps)
                save(arm, stage, w, **data)
            if arm != "joint":
                continue
            # One offline expert-iteration step. Counterbalance with always choosing
            # the first branch. Both models start at the same checkpoint.
            trial = groups["later"]
            selected = choose(first, [c.state for c in trial])[0]
            pools = {"self": accepted(trial, records, selected),
                     "left": accepted(trial, records, np.zeros(len(trial), int))}
            count = min(map(len, pools.values()))
            if count == 0:
                raise ValueError("No successful later episodes for a matched update")
            for stage, pool in pools.items():
                cases, choices = zip(*pool[:count], strict=True)
                w, data = model.fit(first, cases, records, arm, steps, selected=choices)
                save(arm, stage, w, attempted=len(trial), accepted=len(pool),
                     used=[[c.key, k] for c,k in pool[:count]], **data)
    return stored


def evaluate_stages(panel, records, checkpoints):
    # Reuse exactly the same weights for the no-feedback intervention.
    held = {s: [c for c in panel if c.split == s] for s in SPLITS}
    metrics, decisions = {}, []
    for run, ckpt in sorted(checkpoints.items()):
        arm, stage, seed = run.split("/")
        for policy in ([arm, "reset"] if arm == "joint" else [arm]):
            for split in SPLITS:
                measure, rows = evaluate(np.array(ckpt["weights"]), held[split], records,
                                         policy in ("reset", "static"))
                metrics[f"{policy}/{stage}/{seed}/{split}"] = measure
                decisions.extend(dict(policy=policy, stage=stage, seed=seed, split=split, **r)
                                 for r in rows)
    return metrics, decisions


def decisions_csv(rows):
    from io import StringIO
    s = StringIO()
    columns = list(dict.fromkeys(k for row in rows for k in row))
    writer = csv.DictWriter(s, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return s.getvalue()


def report(metrics, evidence, compiler, certificates):
    grouped = defaultdict(list)
    for k, v in metrics.items():
        arm, stage, _, split = k.split("/")
        grouped[arm, stage, split].append(v)
    def avg(group, key):
        return float(np.mean([v[key] for v in group]))

    lines = ["# RJ-03 · Multi-step branch choice", "",
             (f"Lean checked {certificates} generated paths. {compiler}" if evidence == "lean_replay"
              else "**Python fixture only. No Lean verification.**"),
             "", "Each case has two provable openings in the restricted grammar. "
             "A hit means the selected script finishes within the displayed command budget.",
             "", "| Model | Stage | Split | Opening | Hits | All views | Future goals | Brier ↓ | Excess commands ↓ |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for (arm, stage, split), group in sorted(grouped.items()):
        opening = avg(group, 'first_hit' if split == 'fork' else 'within_budget')
        future = '—' if split == 'fork' else f"{avg(group,'future_goal_top1'):.2%}"
        lines.append(f"| {arm} | {stage} | {split} | {opening:.2%} | {avg(group,'within_budget'):.2%} | "
                     f"{avg(group,'all_views'):.2%} | {future} | "
                     f"{avg(group,'brier'):.5f} | {avg(group,'regret'):.3f} |")
    lines.extend(["", "Always taking the first option scores 50% on single choices and 25% on forks. "
                  "Exact graph traversal scores 100% under this grammar. "
                  "Results average seeds on the same cases. Renamings and order changes are paired.",
                  "", "The fork panel requires two decisions. Other panels require one. "
                  "Brier measures the opening score against existence of a fitting continuation. "
                  "Future goal recovery is omitted where multiple continuations are legal.",
                  "", "The remaining steps are deterministic. "
                  "These are synthetic proof paths and do not establish open-ended proving or sustained self-improvement."])
    return "\n".join(lines)+"\n"
