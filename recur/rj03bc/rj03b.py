"""Adaptive halting. Scores have shape (loop, case, opening)."""
import numpy as np

from ..rj03.experiment import TOL

GAPS = (0.01, 0.10, 0.25, 0.50)
PRIMARY = 0.10
CAP = 16


def first_exit(scores, threshold):
    """Return one-based first crossing or horizon + 1 if there was none."""
    if (not 0 < threshold <= 1 or len(scores) == 0 or scores.shape[-1] != 2
            or not np.isfinite(scores).all()):
        raise ValueError("Invalid threshold or rollout")
    hit = np.abs(scores[:, :, 1] - scores[:, :, 0]) >= threshold
    return np.where(hit.any(axis=0), hit.argmax(axis=0)+1, len(scores)+1)


def stop_online(start, transition, fact, threshold=PRIMARY, cap=CAP):
    """Remove decided rows from the active batch. No path length or label input."""
    if not 0 < threshold <= 1 or cap < 1:
        raise ValueError("Invalid threshold or cap")
    active = np.arange(len(start))
    choices = np.zeros(len(start), dtype=int)
    steps = np.zeros_like(choices)
    fallback = np.zeros(len(start), dtype=bool)
    state = start
    for k in range(1, cap+1):
        state = state @ transition[active]
        scores = np.einsum("nij,nj->ni", state, fact[active])
        delta = scores[:, 1]-scores[:, 0]
        if not np.isfinite(delta).all():
            raise ValueError("Nonfinite score")
        crossed = np.abs(delta) >= threshold
        finished = crossed | (k == cap)
        ids = active[finished]
        choices[ids] = delta[finished] > TOL
        steps[ids] = k
        fallback[ids] = ~crossed[finished]
        if finished.all():
            break
        active, state = active[~finished], state[~finished]
    return choices, steps, fallback


def verify_online(inputs, matrix, scores):
    start, _, fact = inputs
    pick, steps, fallback = stop_online(start, matrix, fact)
    first = first_exit(scores, PRIMARY)
    expected = np.minimum(first, CAP)
    final = scores[expected-1, np.arange(len(start))]
    if (not np.array_equal(steps, expected) or not np.array_equal(fallback, first > CAP)
            or not np.array_equal(pick, final[:, 1]-final[:, 0] > TOL)):
        raise ValueError("Online halting disagrees with retrospective scoring")
    return pick, steps, fallback
