"""Paired held-out metrics. A state has two actions, a pair has two states."""

from __future__ import annotations

from collections import defaultdict

import numpy as np

from .model import score
from .views import HALF

RANK = 4
SHAMS = 16


def pairing(cases):
    """Indices refer to the supplied split, never to an assumed sort order."""
    groups = defaultdict(list)
    for i, case in enumerate(cases):
        groups[case.pair].append(i)
    partner = np.empty(len(cases), dtype=int)
    for group in groups.values():
        if len(group) != 2:
            raise ValueError("Incomplete pair")
        i, j = group
        a, b = cases[i], cases[j]
        if (a.family, a.edit, a.split) != (b.family, b.edit, b.split) or a.winner == b.winner:
            raise ValueError("Mismatched counterfactual pair")
        partner[i], partner[j] = j, i
    return partner


def retrieval(y, prediction):
    # Both successors are real applications. Ranking asks which immediate
    # subgoal resulted from the specified action, regardless of later closure.
    truth = y[:, :, :HALF]
    goal = prediction[:, :, :HALF]
    own = np.sum((goal - truth) ** 2, axis=-1)
    foil = np.sum((goal - truth[:, ::-1]) ** 2, axis=-1)
    return ((own < foil) + 0.5 * (own == foil)).mean(axis=1)


def directions(differences, rng):
    """Fit on train-pair deltas. Shams rotate the same per-action patch."""
    _, _, vt = np.linalg.svd(differences.reshape(-1, differences.shape[-1]), full_matrices=False)
    basis = vt[:RANK].T
    if basis.shape[1] != RANK:
        raise ValueError("Too few examples for the intervention rank")
    # Resolve the arbitrary SVD column signs for repeatable matched controls.
    largest = np.abs(basis).argmax(axis=0)
    basis *= np.sign(basis[largest, np.arange(RANK)])
    controls = []
    for _ in range(SHAMS):
        q, r = np.linalg.qr(rng.standard_normal(basis.shape))
        controls.append(q * np.sign(np.diag(r)))
    return basis, np.stack(controls)


def intervene(train, held, train_z, test_z, seed):
    """Patch predictions for the same action. Neither outcome selects the patch."""
    rng = np.random.default_rng(seed + 100003)
    ti, vi = pairing(train), pairing(held)
    changed = np.empty(len(held), dtype=int)
    control = np.empty((SHAMS, len(held)), dtype=int)
    sizes = np.empty(len(held))
    for edit in ("hypothesis", "order"):
        t = np.array([c.edit == edit for c in train])
        v = np.array([c.edit == edit for c in held])
        subspace, sham = directions(train_z[ti[t]] - train_z[t], rng)
        original = test_z[v]
        coords = (test_z[vi[v]] - original) @ subspace
        patch = coords @ subspace.T
        # k-dimensional rotation, same norm per state and action. No labels.
        random_patches = np.einsum("nak,bdk->bnad", coords, sham)
        sizes[v] = np.linalg.norm(patch, axis=-1).mean(axis=-1)
        changed[v] = score(original + patch, "predict").argmax(axis=1)
        control[:, v] = score(original[None] + random_patches, "predict").argmax(axis=2)
    return changed, control, sizes


def evaluate(arm, train, held, train_z, test_z, truth, correct, seed):
    mates = pairing(held)
    if test_z.shape != (len(held), 2, 2 * HALF) or not np.isfinite(test_z).all():
        raise ValueError("Malformed predictions")
    # Freeze the choice before consulting the held-out successors or outcomes.
    scores = score(test_z, arm)
    picked = scores.argmax(axis=1)
    solved = picked == correct
    metrics = {
        "top1": float(solved.mean()),
        "correct": int(solved.sum()),
        "ties": int((scores[:, 0] == scores[:, 1]).sum()),
        "both_in_pair": float((solved & solved[mates]).mean()),
        "switch": float((picked != picked[mates]).mean()),
        "by_family": {},
    }
    for family in sorted({c.family for c in held}):
        mask = np.array([c.family == family for c in held])
        metrics["by_family"][family] = float(solved[mask].mean())
    detail = [
        {
            "key": c.key,
            "pair": c.pair,
            "family": c.family,
            "edit": c.edit,
            "choice": int(picked[i]),
            "opening": c.actions[picked[i]],
            "correct_choice": int(correct[i]),
            "hit": int(solved[i]),
            "score0": float(scores[i, 0]),
            "score1": float(scores[i, 1]),
        }
        for i, c in enumerate(held)
    ]
    if arm == "predict":
        rank = retrieval(truth, test_z)
        patched, controls, norms = intervene(train, held, train_z, test_z, seed)
        donor = correct[mates]
        transplant = patched == donor
        sham = (controls == donor[None, :]).mean(axis=0)
        metrics.update(
            successor_top1=float(rank.mean()),
            successor_mse=float(np.mean((truth - test_z) ** 2)),
            donor_base=float((picked == donor).mean()),
            donor_patch=float(transplant.mean()),
            donor_sham=float(sham.mean()),
            controlled_effect=float(np.mean(transplant - sham)),
            by_edit={},
        )
        for edit in sorted({c.edit for c in held}):
            v = np.array([c.edit == edit for c in held])
            metrics["by_edit"][edit] = {
                "top1": float(solved[v].mean()),
                "successor_top1": float(rank[v].mean()),
                "controlled_effect": float(np.mean(transplant[v] - sham[v])),
            }
        for i, row in enumerate(detail):
            row.update(
                successor_top1=float(rank[i]),
                donor_key=held[mates[i]].key,
                donor_choice=int(donor[i]),
                patched_choice=int(patched[i]),
                matched_control_donor_rate=float(sham[i]),
                patch_norm=float(norms[i]),
            )
    return metrics, detail


def paired_summary(results, seeds, view):
    """Average over seeds within a syntax family before resampling families."""
    arms = {(r["seed"], r["arm"]): r for r in results if r["view"] == view}
    pred = [arms[s, "predict"] for s in seeds]
    direct = [arms[s, "direct"] for s in seeds]
    families = sorted(pred[0]["by_family"])
    contrasts = np.array(
        [
            [a["by_family"][f] - b["by_family"][f] for f in families]
            for a, b in zip(pred, direct, strict=True)
        ]
    )
    rng = np.random.default_rng(20261214)
    samples = rng.choice(contrasts.mean(axis=0), size=(2000, len(families)))
    interval = np.quantile(samples.mean(axis=1), [0.025, 0.975])
    return {
        **{
            field: float(np.mean([r[field] for r in pred]))
            for field in (
                "top1",
                "both_in_pair",
                "switch",
                "successor_top1",
                "donor_patch",
                "donor_base",
                "donor_sham",
                "controlled_effect",
            )
        },
        "direct_top1": float(np.mean([r["top1"] for r in direct])),
        "top1_difference": float(contrasts.mean()),
        "family_bootstrap_95": interval.tolist(),
    }
