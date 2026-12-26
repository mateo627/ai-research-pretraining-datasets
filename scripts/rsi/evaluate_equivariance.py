"""Paired evaluation and hidden-state interventions for the local experiment."""
from time import perf_counter

import numpy as np

from .equivariance import TRANSFORMS
from .latent import ARMS, choose, encode, pairs, predict, train, transport, unit


def diagnostics(z):
    flat = z.reshape(-1, z.shape[-1])
    s = np.linalg.svd(flat - flat.mean(0), compute_uv=False)
    energy = s ** 2
    rank = float(energy.sum() ** 2 / (energy @ energy)) if energy.sum() > 0 else 0.0
    return dict(mean_std=float(flat.std(0).mean()), participation_ratio=rank)


def partners(rows):
    """Reverse the original disjunction while holding the witness type fixed."""
    lookup = {(r.variant.family, r.variant.transform, r.variant.order, r.slot): i
              for i, r in enumerate(rows)}
    return [lookup[r.variant.family, r.variant.transform, 1-r.variant.order, 1-r.slot]
            for r in rows]


def masks_for(train_rows, z, seed):
    """Fit on transformed training views only. Each random control has equal size."""
    scores = np.mean((z[:, 1] - z[partners(train_rows), 1]) ** 2, axis=0)
    k = max(1, len(scores) // 10)
    masks = np.zeros((33, len(scores)), dtype=bool)
    masks[0, np.argsort(-scores, kind="stable")[:k]] = True
    rng = np.random.default_rng(seed + 2)
    for mask in masks[1:]:
        mask[rng.choice(len(scores), k, replace=False)] = True
    return masks


def evaluate(net, rows, x, y, h, masks):
    z, p, query = predict(net, x, h)
    actions = choose(p, query)
    # Decisions have already been made. All supervision below is diagnostic only.
    actual = unit(np.tanh(y @ net[2]))
    flips = np.array([bool(r.flip) for r in rows])
    matched = transport(p, flips)[:, 0]
    right = (p[:, 0] * matched).sum(-1).mean(-1)
    foil = (p[:, 0] * matched[:, ::-1]).sum(-1).mean(-1)
    cosine = (p * actual).sum(-1).mean(axis=(1, 2))
    other = partners(rows)
    results = []
    for i, row in enumerate(rows):
        a, b = map(int, actions[i])
        expected = row.slot ^ row.flip
        j = other[i]
        eligible = (b == expected and int(actions[j, 1]) == 1 - expected)
        intervention, control = None, None
        if eligible:
            patched = np.where(masks, z[j, 1], z[i, 1])
            outputs = unit((patched @ net[1]).reshape(len(masks), 2, -1))
            changed = choose(outputs, query[i, 1]) == 1 - expected
            intervention, control = bool(changed[0]), float(changed[1:].mean())
        results.append(dict(key=row.key, family=row.variant.family, transform=row.variant.transform,
                            source=row.source.key, variant=row.variant.key, source_choice=a,
                            variant_choice=b, expected_source=row.slot, expected_variant=expected,
                            source_hit=a == row.slot, variant_hit=b == expected,
                            both_correct=a == row.slot and b == expected,
                            consistent=a >= 0 and b == (a ^ row.flip),
                            abstained=a < 0 or b < 0, successor_cosine=float(cosine[i]),
                            matched_cosine=float(right[i]), foil_cosine=float(foil[i]),
                            margin=float(right[i] - foil[i]), patch_eligible=eligible,
                            patch_flip=intervention, random_flip_rate=control))
    return results, dict(parent=diagnostics(z), predicted=diagnostics(p), teacher=diagnostics(actual))


def summarize(rows, verified):
    summary = {k: float(np.mean([r[k] for r in rows])) for k in (
        "source_hit", "variant_hit", "both_correct", "consistent", "abstained",
        "successor_cosine", "matched_cosine", "foil_cosine", "margin")}
    eligible = [r for r in rows if r["patch_eligible"]]
    top = float(np.mean([r["patch_flip"] for r in eligible])) if eligible else None
    rng = float(np.mean([r["random_flip_rate"] for r in eligible])) if eligible else None
    return dict(summary, pairs=len(rows), verified_both=sum(r["both_correct"] for r in rows)
                if verified else None, eligible=len(eligible), patch_flip_rate=top,
                random_flip_rate=rng, excess_flip=top - rng if eligible else None)


def contrasts(arms, seed, treatment="aligned"):
    """Primary comparison on the held-out composition. Sample whole families."""
    grouped = {}
    for name, scores in arms.items():
        grouped[name] = {(r["family"], r["key"]): r["both_correct"]
                         for r in scores if r["transform"] == "composition"}
    reference = grouped[treatment]
    families = sorted({f for f, _ in reference})
    rng = np.random.default_rng(seed + 3)
    indices = rng.integers(0, len(families), size=(2000, len(families)))
    out = {}
    for name, control in grouped.items():
        if control.keys() != reference.keys():
            raise ValueError("unpaired arms")
        if name not in ("successor_only", "misaligned" if treatment == "aligned" else "direct_misaligned"):
            continue
        diff = np.array([np.mean([reference[key] - control[key]
                                  for key in reference if key[0] == f]) for f in families])
        out[treatment + "_minus_" + name] = dict(
            delta=float(diff.mean()), interval95=np.quantile(
                diff[indices].mean(1), [0.025, 0.975]).tolist())
    return out


def experiment(views, cfg, out, verified):
    train_rows, test_rows = pairs(views, "train"), pairs(views, "test")
    x, y, _, center = encode(train_rows, cfg["width"])
    flips = np.array([bool(r.flip) for r in train_rows])
    held_x, held_y, held_h, _ = encode(test_rows, cfg["width"], center)
    arms, records, curves = {}, {}, {}
    for name in ARMS:
        start = perf_counter()
        net, curves[name] = train(x, y, flips, name, cfg)
        elapsed = perf_counter() - start
        masks = masks_for(train_rows, np.tanh(x @ net[0]), cfg["seed"])
        scores, stats = evaluate(net, test_rows, held_x, held_y, held_h, masks)
        np.savez(out / (name + ".npz"), encoder=net[0], heads=net[1], teacher=net[2],
                 parent_center=center[0], goal_center=center[1], masks=masks)
        records[name] = scores
        by_view = {t: summarize([r for r in scores if r["transform"] == t], verified)
                   for t in (*TRANSFORMS, "composition")}
        arms[name] = dict(by_transform=by_view, diagnostics=stats, train_seconds=elapsed,
                          trainable_parameters=net[0].size + net[1].size,
                          intervention_coordinates=np.flatnonzero(masks[0]).tolist())
    report = dict(arms=arms, train_pairs=len(train_rows), held_out_pairs=len(test_rows),
                  composition_contrasts=contrasts(records, cfg["seed"]),
                  exploratory_contrasts=contrasts(records, cfg["seed"], "direct"))
    return report, records, curves
