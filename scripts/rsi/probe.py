"""Small action-conditioned predictors for the four-view ablation."""
from collections import defaultdict
from time import perf_counter

from .views import VIEWS, features, target_features, vector


def ridge(x, y, penalty):
    """Same centered, multi-output ridge fit for each tactic. No test normalization."""
    import numpy as np

    mx, my = x.mean(0), y.mean(0)
    u = x - mx
    w = np.linalg.solve(u.T @ u + penalty * np.eye(u.shape[1]), u.T @ (y - my))
    return w, my - mx @ w


def predict(x, fit):
    import numpy as np

    w, b = fit
    pred = x @ w + b
    return pred / np.maximum(np.linalg.norm(pred, axis=1, keepdims=True), 1e-12)


def choice(delta):
    """Positive margin favors the first action. Abstain on ties."""
    return None if abs(delta) <= 1e-10 else int(delta < 0)


def select(p, wanted):
    """The prior target h is available before executing any tactic."""
    a, b = p
    return choice(float((a - b) @ wanted))


def assignment_credit(p, targets):
    a, b = p
    assignment = choice(float((a - b) @ (targets[0] - targets[1])))
    return 0.5 if assignment is None else float(assignment == 0)


def structural_choice(parent):
    """Hand-coded reference for these two templates, using the parent alone."""
    ctx = dict(parent["locals"])
    if "fa" in ctx:
        options = [ctx[name][1] for name in ("fa", "fb")]
    else:
        goal = parent["target"]
        options = [goal[1][2], goal[2]]
    matches = [i for i, opt in enumerate(options) if opt == ctx["h"]]
    return matches[0] if len(matches) == 1 else None


def patch_choices(base, donor, wanted, masks):
    """Patch the same coordinates of both outputs, then redo the cosine readout."""
    import numpy as np

    changed = np.where(masks[:, None, :], donor, base)
    changed /= np.maximum(np.linalg.norm(changed, axis=2, keepdims=True), 1e-12)
    return [choice(float(d)) for d in (changed[:, 0] - changed[:, 1]) @ wanted]


def order_partners(cases):
    lookup = {(c.family, c.task, c.order, c.swap): i for i, c in enumerate(cases)}
    return [lookup[c.family, c.task, 1 - c.order, c.swap] for c in cases]


def alignment(cases, held, partners, predictions):
    """Compare the same subgoal across action slots against a same-slot foil."""
    import numpy as np

    # One observation per unordered pair, including wrong or abstained decisions.
    base = [i for i in held if cases[i].order == 0]
    p = predictions[base]
    q = predictions[[partners[i] for i in base]]
    matched = (p * q[:, ::-1]).sum(axis=2).mean(axis=1)
    same_slot = (p * q).sum(axis=2).mean(axis=1)
    delta = matched - same_slot
    return dict(pairs=len(base), matched_cosine=float(matched.mean()),
                same_slot_cosine=float(same_slot.mean()), margin=float(delta.mean()),
                wins=int((delta > 1e-10).sum()), ties=int((np.abs(delta) <= 1e-10).sum()))


def intervene(cases, train, held, partners, predictions, wanted, rows, seed):
    """Select dimensions on training pairs only. Evaluate both transfer directions."""
    import numpy as np

    width = predictions.shape[-1]
    k = max(1, width // 10)
    delta = predictions[train] - predictions[[partners[i] for i in train]]
    energy = np.mean(delta ** 2, axis=(0, 1))
    top = np.argsort(-energy, kind="stable")[:k]
    masks = np.zeros((33, width), dtype=bool)
    masks[0, top] = True
    rng = np.random.default_rng(seed)
    for mask in masks[1:]:
        mask[rng.choice(width, k, replace=False)] = True
    effects = []
    for i in held:
        j = partners[i]
        row = rows[i]
        eligible = row["hit"] and rows[j]["hit"]
        row.update(patch_eligible=eligible, patch_flip=None, random_flip_rate=None)
        if eligible:
            actions = patch_choices(predictions[i], predictions[j], wanted[i], masks)
            flips = [a == cases[j].correct for a in actions]
            row.update(patch_flip=flips[0], random_flip_rate=float(np.mean(flips[1:])))
            effects.append((row["patch_flip"], row["random_flip_rate"]))
    top_rate, random_rate = np.mean(effects, axis=0).tolist() if effects else (None, None)
    return dict(coordinates=top.tolist(), random_controls=len(masks) - 1,
                eligible=len(effects), held_out=len(held), top_flip_rate=top_rate,
                random_flip_rate=random_rate,
                excess_flip=top_rate - random_rate if effects else None)


def outcomes(cases, traces, width):
    import numpy as np

    def enc(t):
        return vector(target_features(t), width)

    actual, wanted = [], []
    for c in cases:
        parent, a, b = traces[c.key]
        pair = [enc(t["target"]) for t in (a, b)]
        if np.allclose(*pair):
            raise ValueError("colliding targets, increase width")
        actual.append(pair)
        # This is a common goal signal, available before executing either tactic.
        wanted.append(enc(dict(parent["locals"])["h"]))
    return np.array(actual), np.array(wanted)


def compare(cases, traces, width, penalty, out, verified, seed):
    import numpy as np

    y, wanted = outcomes(cases, traces, width)
    test = [i for i, c in enumerate(cases) if c.split == "test"]
    partners = order_partners(cases)
    report, records = {}, []
    for view in VIEWS:
        start = perf_counter()
        x = np.array([vector(features(view, c.source, traces[c.key][0]), width) for c in cases])
        fits, groups = {}, {}
        predictions = np.empty_like(y)
        for task in ("or", "apply"):
            train = [i for i, c in enumerate(cases) if c.task == task and c.split == "train"]
            held = [i for i in test if cases[i].task == task]
            groups[task] = train, held
            for action in (0, 1):
                fit = ridge(x[train], y[train, action], penalty)
                fits[f"{task}_{action}_W"], fits[f"{task}_{action}_b"] = fit
                predictions[train + held, action] = predict(x[train + held], fit)
        seconds = perf_counter() - start
        np.savez(out / (view + ".npz"), **fits)
        rows = {}
        for i in test:
            c = cases[i]
            p = predictions[i]
            selected = select(p, wanted[i])
            match = assignment_credit(p, y[i])
            row = dict(view=view, case=c.key, family=c.family, task=c.task,
                       order=c.order, swap=c.swap, assignment_credit=match,
                       action=None if selected is None else c.actions[selected],
                       hit=selected == c.correct, tie=selected is None,
                       mean_successor_cosine=float(np.mean([p[j] @ y[i, j] for j in (0, 1)])))
            records.append(row)
            rows[i] = row
        by_task, patches = {}, {}
        for task, (train, held) in groups.items():
            by_task[task] = summarize([rows[i] for i in held], verified)
            by_task[task]["alignment"] = alignment(cases, held, partners, predictions)
            patches[task] = intervene(cases, train, held, partners, predictions, wanted, rows, seed)
        metrics = summarize(rows.values(), verified)
        report[view] = dict(metrics, predictor_parameters=sum(v.size for v in fits.values()),
                            alignment=alignment(cases, test, partners, predictions),
                            by_task=by_task, intervention=patches,
                            encode_fit_predict_seconds=round(seconds, 5))
    return report, records


def summarize(rows, verified):
    import numpy as np

    # Both cases must be solved. A forced change alone earns no credit.
    rows = {(r["family"], r["task"], r["order"], r["swap"]): r for r in rows}
    pairs = defaultdict(list)
    for (f, task, order, swap), r in rows.items():
        if not swap:
            pairs["changed_h"].append(r["hit"] and rows[f, task, order, 1]["hit"])
        if not order:
            pairs["reversed_options"].append(r["hit"] and rows[f, task, 1, swap]["hit"])
    stats = {key: float(np.mean([row[key] for row in rows.values()]))
             for key in ("assignment_credit", "mean_successor_cosine")}
    stats.update({key + "_both_correct": float(np.mean(values)) for key, values in pairs.items()})
    hits = sum(r["hit"] for r in rows.values())
    return dict(stats, test_cases=len(rows), ties=sum(r["tie"] for r in rows.values()),
                selection_rate=hits / len(rows), verified_at_1=hits if verified else None)


def paired(records, seed):
    """Family bootstrap. Covers grouped test sampling only, not training uncertainty."""
    import numpy as np

    by_view = {v: defaultdict(list) for v in VIEWS}
    for r in records:
        by_view[r["view"]][r["family"]].append(r["hit"])
    families = sorted(by_view["raw"])
    rng = np.random.default_rng(seed)
    ix = rng.integers(0, len(families), size=(2000, len(families)))
    result = {}
    for view in VIEWS[1:]:
        delta = np.array([np.mean(by_view[view][f]) - np.mean(by_view["raw"][f])
                          for f in families])
        result[view] = dict(rate_delta=float(delta.mean()),
                            interval95=np.quantile(delta[ix].mean(1), [0.025, 0.975]).tolist())
    return result
