"""NumPy student, momentum teacher and matched RJ-02C objectives."""
from dataclasses import dataclass
from functools import lru_cache
import re

import numpy as np

from .views import vector

ARMS = ("successor_only", "aligned", "misaligned", "direct", "direct_misaligned")


@dataclass(frozen=True)
class Pair:
    source: object
    variant: object
    slot: int

    @property
    def flip(self):
        return self.variant.flip

    @property
    def key(self):
        return self.variant.key + f"_{self.slot}"


def pairs(views, split):
    originals = {(v.family, v.order): v for v in views if v.transform == "original"}
    return [Pair(originals[v.family, v.order], v, slot)
            for v in views if v.transform != "original" and v.split == split
            for slot in (0, 1)]


def tokens(text, prefix):
    for pos, tok in enumerate(re.findall(r"\w+|[^\w\s]", text)):
        yield f"{prefix}:{pos}:{tok}"


def parent_features(options, context, actions):
    # Only the printed disjunction, ordered hypotheses and two proposed tactics.
    for i, (opt, action) in enumerate(zip(options, actions)):
        yield from tokens(opt, f"goal{i}")
        yield from tokens(action, f"tactic{i}")
    for i, (name, ty) in enumerate(context):
        yield from tokens(f"{name} : {ty}", f"context{i}")


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def encode(rows, width, center=None):
    """Axes are pair, view, optional action, feature. Center on training data only."""
    @lru_cache(None)
    def goal(formula):
        return vector(tokens(formula, "formula"), width)

    @lru_cache(None)
    def state(options, context, actions):
        return vector(parent_features(options, context, actions), width)

    parents, targets, wanted = [], [], []
    for row in rows:
        for view, given in ((row.source, row.slot), (row.variant, row.slot ^ row.flip)):
            ctx = tuple(view.context(given))
            options = view.options
            parents.append(state(options, ctx, view.actions))
            targets.append([goal(opt) for opt in options])
            witness = next(ty for name, ty in ctx if name != "d")
            wanted.append(goal(witness))
    x = np.array(parents).reshape(-1, 2, width)
    y = np.array(targets).reshape(-1, 2, 2, width)
    h = np.array(wanted).reshape(-1, 2, width)
    if center is None:
        center = (x.mean(axis=(0, 1)), y.mean(axis=(0, 1, 2)))
    x, y, h = unit(x - center[0]), unit(y - center[1]), unit(h - center[1])
    if np.any(np.linalg.norm(y[:, :, 0] - y[:, :, 1], axis=-1) < 1e-9):
        raise ValueError("target feature collision, increase width")
    return x, y, h, center


def transport(values, flips):
    """Swap views. A disjunction reversal also permutes action slots."""
    other = values[:, ::-1].copy()
    other[flips] = other[flips, :, ::-1]
    return other


def initialize(cfg):
    rng = np.random.default_rng(cfg["seed"])
    dim = cfg["latent"]
    encoder = rng.normal(0, 0.3, (cfg["width"], dim))
    heads = rng.normal(0, dim ** -0.5, (dim, 2 * dim))
    return encoder, heads, encoder.copy()


def spread(z):
    """Variance floor and off-diagonal covariance penalty, with analytic gradient."""
    n, d = z.shape
    centered = z - z.mean(0)
    std = np.sqrt(np.mean(centered ** 2, axis=0) + 1e-6)
    gap = np.minimum(std - 0.25, 0)
    off = centered.T @ centered / n
    np.fill_diagonal(off, 0)
    grad = (2 * centered * (gap / std) + 4 * centered @ off) / (n * d)
    return float(np.mean(gap ** 2) + np.sum(off ** 2) / d), grad


def loss_grad(net, x, y, flips, weight, regularizer, direct=False):
    """Forward predictor plus symmetric cross-view prediction. Stop gradient at EMA."""
    w, u, ema = net
    xx, yy = x.reshape(-1, x.shape[-1]), y.reshape(-1, y.shape[-1])
    z = np.tanh(xx @ w)
    p = (z @ u).reshape(len(x), 2, 2, -1)
    target = np.tanh(yy @ ema).reshape(p.shape)
    local = p - target
    cross = p - transport(p if direct else target, flips)
    # The permutation T is a symmetric involution. Differentiating both sides
    # of 0.5 ||p - T p||² gives 2(p - T p), the same form as the teacher term.
    ls = float(np.mean(local ** 2))
    lc = float(np.mean(cross ** 2)) * (0.5 if direct else 1.0)
    dp = (2 / p.size) * ((1 - weight) * local + weight * cross)
    dp = dp.reshape(len(z), -1)
    du = z.T @ dp
    zs = np.tanh(yy @ w)
    vz, dz = spread(z)
    vs, ds = spread(zs)
    dw = xx.T @ ((dp @ u.T + regularizer * dz) * (1 - z ** 2))
    dw += regularizer * yy.T @ (ds * (1 - zs ** 2))
    loss = (1 - weight) * ls + weight * lc + regularizer * (vz + vs)
    return (loss, ls, lc, vz + vs), (dw, du)


def train(x, y, flips, arm, cfg):
    """Each arm gets identical initialization, batches, update count and learning rate."""
    if arm not in ARMS:
        raise ValueError(arm)
    net = initialize(cfg)
    weight = 0.0 if arm == "successor_only" else cfg["alignment"]
    mapping = ~flips if arm in ("misaligned", "direct_misaligned") else flips
    direct = arm in ("direct", "direct_misaligned")
    rng = np.random.default_rng(cfg["seed"] + 1)
    moments = [(np.zeros_like(a), np.zeros_like(a)) for a in net[:2]]
    history = []
    step = 0
    for epoch in range(cfg["epochs"]):
        order = rng.permutation(len(x))
        totals = np.zeros(4)
        for start in range(0, len(x), cfg["batch_pairs"]):
            ix = order[start:start + cfg["batch_pairs"]]
            losses, grads = loss_grad(net, x[ix], y[ix], mapping[ix], weight, cfg["spread"], direct)
            totals += np.array(losses) * len(ix)
            step += 1
            for param, g, (m, v) in zip(net[:2], grads, moments):
                m *= 0.9
                m += 0.1 * g
                v *= 0.999
                v += 0.001 * g ** 2
                corrected = (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.999 ** step)) + 1e-8)
                param -= cfg["learning_rate"] * corrected
            net[2][:] = cfg["ema"] * net[2] + (1 - cfg["ema"]) * net[0]
        if not np.isfinite(totals).all():
            raise ValueError("nonfinite training loss")
        loss, local, cross, reg = (totals / len(x)).tolist()
        history.append(dict(epoch=epoch + 1, updates=step, loss=loss, successor=local,
                            cross=cross, spread=reg))
    return net, history


def predict(net, x, h):
    """The policy never receives successors, transformation type or the transport map."""
    w, u, ema = net
    z = np.tanh(x @ w)
    goals = unit((z @ u).reshape(*x.shape[:-1], 2, -1))
    query = unit(np.tanh(h @ ema))
    return z, goals, query


def choose(goals, query):
    margin = ((goals[..., 0, :] - goals[..., 1, :]) * query).sum(-1)
    return np.where(np.abs(margin) <= 1e-10, -1, (margin < 0).astype(int))
