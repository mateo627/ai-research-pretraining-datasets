"""Stability controls for a frozen transition and fixed, label-free depths."""
import numpy as np

from ..rj03 import model
from ..rj03.experiment import TOL

MAX_K = 32


def rollout(inputs, weights):
    start, features, fact = inputs
    transition = model.transition(weights, features)
    if (not np.isfinite(transition).all() or np.any(transition < 0)
            or not np.allclose(transition.sum(axis=-1), 1., atol=1e-6)):
        raise ValueError("Expected a stochastic transition")
    held = transition.copy()
    idx = np.arange(len(start))
    held[idx, fact.argmax(1)] = fact

    def collect(matrix):
        state = start
        scores = []
        for _ in range(MAX_K):
            state = state @ matrix
            scores.append(np.einsum("nij,nj->ni", state, fact))
        return np.stack(scores)

    scores = collect(transition)
    return transition, dict(last=scores, absorb=collect(held), sum=scores.cumsum(axis=0))


def changes(delta):
    """Count adjacent strict sign reversals separately from tie-broken choice flips."""
    signs = (delta > TOL).astype(int) - (delta < -TOL).astype(int)
    flipped = (signs[1:] > 0) != (signs[:-1] > 0)
    reversed_sign = signs[1:] * signs[:-1] < 0
    return np.r_[0, flipped.sum(1)], np.r_[0, reversed_sign.sum(1)]
