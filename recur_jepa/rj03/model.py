"""A tied, dense differentiable transition. No hard lookup of the legal predecessor."""
from __future__ import annotations

import numpy as np

from .panel import NODES

# Each candidate node pair receives one scalar score. Even non-neighbors compete.
FEATURES = ("stay", "predecessor", "successor", "to_fact", "stay_at_fact", "edge_to_fact")
WIDTH = 12
TRAIN_HORIZON = 9
SEEDS = (17, 29, 43)
ARMS = ("value", "latent", "joint", "mismatch", "static")
TEACHER = np.random.default_rng(304).normal(size=(NODES, WIDTH))
TEACHER /= np.linalg.norm(TEACHER, axis=1, keepdims=True)


def encode(states):
    """Only the visible state is accepted. Budgets never enter the transition."""
    n = len(states)
    fact = np.eye(NODES)[[s.fact for s in states]]
    start = np.eye(NODES)[[s.options for s in states]]
    relation = np.zeros((n, NODES, NODES))
    for i, state in enumerate(states):
        a, b = np.array(state.rules).T
        relation[i, b, a] = 1.
    eye = np.broadcast_to(np.eye(NODES), relation.shape)
    dest = np.broadcast_to(fact[:, None, :], relation.shape)
    features = np.stack((eye, relation, relation.transpose(0, 2, 1),
                         dest, eye * dest, relation * dest), axis=-1)
    return start, features, fact


def teacher(records, length):
    """After the fact is reached, pad by keeping the same goal."""
    paths = np.array([[np.pad(r["goals"], (0, length+1-len(r["goals"])), mode="edge")
                       for r in record] for record in records])
    return paths[:, :, 1:].transpose(2, 0, 1)


def transition(w, features):
    scores = features @ w
    exp = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return exp / exp.sum(axis=-1, keepdims=True)


def roll(w, inputs, length, reset=False):
    p, features, _ = inputs
    t = transition(w, features)
    outputs = [p]
    for _ in range(length):
        outputs.append((p if reset else outputs[-1]) @ t)
    return t, outputs


def loss_grad(w, inputs, paths, arm):
    """Explicit backpropagation through all visits to the shared transition."""
    if arm not in ARMS:
        raise ValueError("Unknown training arm")
    start, features, fact = inputs
    reset = arm == "static"
    t, states = roll(w, inputs, len(paths), reset)
    # Same scalar value readout in every arm. It estimates arrival by the given step.
    latent_weight = {"latent": 1., "value": 0.}.get(arm, 0.5)
    loss = 0.
    dt = np.zeros_like(t)
    pending = np.zeros_like(start)
    for i in reversed(range(len(paths))):
        p = states[i+1]
        ids = paths[i]
        target = TEACHER[ids[:, ::-1] if arm == "mismatch" else ids]
        error = p @ TEACHER - target
        reached = ids == fact.argmax(1)[:, None]
        residual = (p * fact[:, None, :]).sum(-1) - reached
        loss += latent_weight * (error**2).sum() + (1-latent_weight) * (residual**2).sum()
        grad = pending + latent_weight * (error @ TEACHER.T)
        grad += (1-latent_weight) * residual[:, :, None] * fact[:, None, :]
        dt += (start if reset else states[i]).transpose(0, 2, 1) @ grad
        pending = 0. if reset else grad @ t.transpose(0, 2, 1)
    dlogits = t * (dt - (dt*t).sum(-1, keepdims=True))
    dw = np.einsum("bij,bijk->k", dlogits, features) / paths.size
    return float(loss / (2 * paths.size)), dw


def initial(seed):
    return np.random.default_rng(seed).normal(0., 0.35, size=len(FEATURES))


def fit(w, cases, records, arm, steps, selected=None):
    # All phases restart Adam. A later phase receives only its predecessor's weights.
    w = w.copy()
    inputs = encode([c.state for c in cases])
    rows = [records[c.key] for c in cases]
    length = TRAIN_HORIZON
    if selected is not None:
        # Only the successful selected branch receives loss. No sibling is used as a label.
        indices = np.arange(len(cases))
        start, features, fact = inputs
        inputs = start[indices, selected][:, None, :], features, fact
        rows = [[r[k]] for r, k in zip(rows, selected, strict=True)]
    paths = teacher(rows, length)
    m, v = np.zeros_like(w), np.zeros_like(w)
    for i in range(1, steps+1):
        loss, grad = loss_grad(w, inputs, paths, arm)
        if not np.isfinite(loss) or not np.isfinite(grad).all():
            raise ValueError("Nonfinite update")
        m = 0.9*m + 0.1*grad
        v = 0.999*v + 0.001*grad*grad
        w -= 0.12 * (m/(1-0.9**i))/(np.sqrt(v/(1-0.999**i))+1e-8)
    return w, dict(loss_before_last_update=loss, horizon=length, updates=steps, states=len(cases))
