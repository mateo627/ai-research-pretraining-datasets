"""Small NumPy predictor, fixed target encoder and matched direct control."""

from __future__ import annotations

import numpy as np

from .views import HALF, WIDTH

HIDDEN = 64
BATCH = 64
LR = 0.004
ACTIONS = ("apply lh", "apply rh", "apply Or.inl", "apply Or.inr")
ARMS = ("predict", "direct")


def encode_target(coordinates):
    """Freeze one orthogonal embedding, shared across both slots and all arms."""
    rng = np.random.default_rng(20261214)
    rotation, _ = np.linalg.qr(rng.standard_normal((HALF, HALF)))
    x = np.asarray(coordinates, dtype=np.float32).reshape(-1, 2, HALF)
    return (x @ rotation.astype(np.float32)).reshape(-1, 2 * HALF)


def direct_target(closed):
    # Both codes have the same norm as the two concatenated six-hot formulae.
    sign = np.where(np.asarray(closed), 1, -1).astype(np.float32)
    return np.repeat(sign[:, None], 2 * HALF, axis=1) * np.float32((6 / HALF) ** 0.5)


def initialize(rng):
    def normal(shape, scale):
        return (rng.standard_normal(shape) * scale).astype(np.float32)

    return {
        "encoder": normal((WIDTH, HIDDEN), WIDTH**-0.5),
        "bias": np.zeros(HIDDEN, dtype=np.float32),
        "action": normal((len(ACTIONS), HIDDEN), 0.6),
        "head": normal((HIDDEN, 2 * HALF), HIDDEN**-0.5),
        "offset": np.zeros(2 * HALF, dtype=np.float32),
    }


def forward(weights, x, actions):
    state = np.tanh(x @ weights["encoder"] + weights["bias"])
    joint = state * (1 + weights["action"][actions])
    return joint @ weights["head"] + weights["offset"], state, joint


def gradients(weights, x, actions, target):
    predicted, state, joint = forward(weights, x, actions)
    delta = (predicted - target) * (2 / target.size)
    upstream = delta @ weights["head"].T
    action_grad = np.zeros_like(weights["action"])
    np.add.at(action_grad, actions, state * upstream)
    hidden = upstream * (1 + weights["action"][actions]) * (1 - state**2)
    return {
        "head": joint.T @ delta,
        "offset": delta.sum(axis=0),
        "action": action_grad,
        "encoder": x.T @ hidden,
        "bias": hidden.sum(axis=0),
    }


def fit(x, actions, target, seed, epochs):
    """All arguments are training rows only. Fixed update count, no early stopping."""
    if x.shape != (len(actions), WIDTH) or target.shape != (len(actions), 2 * HALF):
        raise ValueError("Bad training shapes")
    if epochs < 1 or not len(x) or len(x) % BATCH:
        raise ValueError("Expected whole training batches and positive epochs")
    mean = x.mean(axis=0)
    scale = np.sqrt(np.mean((x - mean) ** 2))
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Degenerate training view")
    normalized = (x - mean) / scale
    rng = np.random.default_rng(seed)
    w = initialize(rng)
    m = {k: np.zeros_like(v) for k, v in w.items()}
    v = {k: np.zeros_like(v) for k, v in w.items()}
    step = 0
    for _ in range(epochs):
        for ix in rng.permutation(len(x)).reshape(-1, BATCH):
            step += 1
            grads = gradients(w, normalized[ix], actions[ix], target[ix])
            for k, g in grads.items():
                m[k] = 0.9 * m[k] + 0.1 * g
                v[k] = 0.999 * v[k] + 0.001 * g**2
                corrected = m[k] / (1 - 0.9**step)
                w[k] -= LR * corrected / (np.sqrt(v[k] / (1 - 0.999**step)) + 1e-8)
    if not all(np.isfinite(a).all() for a in w.values()):
        raise ValueError("Non-finite weights")
    return dict(w, mean=mean, scale=scale)


def predict(weights, x, actions):
    normalized = (x - weights["mean"]) / weights["scale"]
    return forward(weights, normalized, actions)[0]


def score(prediction, arm):
    """Only predicted vectors are available to the two-choice policy."""
    if arm == "predict":
        goal, fact = np.split(prediction, 2, axis=-1)
        return -np.sum((goal - fact) ** 2, axis=-1)
    if arm == "direct":
        return prediction.mean(axis=-1)
    raise ValueError("Unknown arm")
