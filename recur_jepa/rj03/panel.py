"""Paired propositional problems with observed inputs separated from proof traces."""
from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from random import Random

NODES = 24
SLOTS = ("apply Or.inl", "apply Or.inr")


@dataclass(frozen=True)
class State:
    fact: int
    rules: tuple[tuple[int, int], ...]
    options: tuple[int, int]
    budget: int  # Includes the opening and assumption.


@dataclass(frozen=True)
class Case:
    family: str
    split: str
    rename: int
    switch: int
    reverse: int
    state: State
    inner: int = 0

    @property
    def key(self):
        return sha256(json.dumps(asdict(self.state), sort_keys=True).encode()).hexdigest()[:20]


def families():
    # Identity of a shape is (short path length, additional edges, shared prefix).
    for split, depths, gaps, trunks in (
        ("early", (4, 5), (1, 2), (0, 1)),
        ("later", (6, 7), (1, 2), (0, 1)),
        ("retention", (4, 5), (3,), (0, 1)),
        ("transfer", (8, 9, 10), (1, 2, 3), (0, 2)),
    ):
        for d in depths:
            for gap in gaps:
                for trunk in trunks:
                    yield split, d, gap, trunk


def routes(s: State):
    """Reference costs from a forward BFS, independent of the neural transition."""
    edges = s.rules
    prev = {s.fact: []}
    queue = deque([s.fact])
    while queue:
        u = queue.popleft()
        for i, (src, dst) in enumerate(edges):
            if src == u and dst not in prev:
                prev[dst] = prev[u] + [i]
                queue.append(dst)
    return tuple(tuple(reversed(prev[g])) for g in s.options)


def trace(s: State, slot: int, second: int | None = None):
    """Execute the unique valid continuation after committing to one opening."""
    if slot not in (0, 1):
        raise ValueError("Expected a binary opening")
    goal = s.options[slot]
    path = [goal]
    steps = []
    while goal != s.fact:
        incoming = [i for i, (_, end) in enumerate(s.rules) if end == goal]
        if second is not None and not steps:
            if len(incoming) != 2 or second not in (0, 1):
                raise ValueError("Expected a second decision")
            rule = incoming[second]
        else:
            if len(incoming) != 1:
                raise ValueError("Expected a unique incoming rule")
            rule = incoming[0]
        steps.append(rule)
        goal = s.rules[rule][0]
        if goal in path:
            raise ValueError("Cyclic proof")
        path.append(goal)
    return {"goals": path, "steps": steps, "cost": 2 + len(steps)}


def _world(d, gap, trunk, rename):
    # Same graph topology under both independent renamings and rule shuffles.
    rng = Random(f"RJ03-v1/{d}/{gap}/{trunk}/{rename}")
    ids = rng.sample(range(NODES), NODES)
    a = ids[:d + 1]
    b = a[:trunk + 1] + ids[d + 1:2 * d + gap + 1 - trunk]
    assert len(b) == d + gap + 1
    edges = list(zip(a, a[1:])) + list(zip(b[trunk:], b[trunk + 1:]))
    # Irrelevant implications share the source, so merely finding the first outgoing
    # rule from the given atom does not recover a proof.
    rest = ids[2 * d + gap + 1 - trunk:]
    edges += list(zip([a[0]] + rest, rest))
    rng.shuffle(edges)
    cut = trunk + 1
    u, v = edges.index((a[cut], a[cut+1])), edges.index((b[cut+gap], b[cut+gap+1]))
    changed = edges.copy()
    changed[u], changed[v] = (b[cut+gap], a[cut+1]), (a[cut], b[cut+gap+1])
    return a[0], (a[-1], b[-1]), (tuple(edges), tuple(changed))


def generate():
    rows = []
    for split, d, gap, trunk in families():
        family = f"d{d}_g{gap}_t{trunk}"
        for rename in range(2):
            fact, goals, worlds = _world(d, gap, trunk, rename)
            for switch, rules in enumerate(worlds):
                for reverse in range(2):
                    state = State(fact, rules, goals[::-1] if reverse else goals, d + 2)
                    paths = routes(state)
                    lengths = [len(p) for p in paths]
                    if sorted(lengths) != [d, d + gap] or lengths[switch ^ reverse] != d:
                        raise ValueError("Broken branch transport")
                    for slot in range(2):
                        if tuple(trace(state, slot)["steps"]) != paths[slot]:
                            raise ValueError("Reference and replay disagree")
                    rows.append(Case(family, split, rename, switch, reverse, state))
    rows.extend(forks())
    if len({r.key for r in rows}) != len(rows):
        raise ValueError("Repeated input")
    return sorted(rows, key=lambda r: r.key)


def panel_text(panel):
    return "".join(json.dumps(dict(key=c.key, **asdict(c)), sort_keys=True) + "\n" for c in panel)


def trajectories(panel):
    return {c.key: paths_for(c) for c in panel}


def paths_for(c: Case):
    seconds = (0, 1) if c.split == "fork" else (None,)
    return [trace(c.state, k, b) for k in (0, 1) for b in seconds]


def follow(s: State, slot: int):
    """After the opening, replace its target with two possible predecessor goals."""
    options = tuple(a for a, b in s.rules if b == s.options[slot])
    if len(options) != 2:
        raise ValueError("Expected two incoming rules")
    return State(s.fact, s.rules, options, s.budget - 1)


def forks():
    """Out-of-training topology. Rewire the spine exits to change either decision."""
    for d in (6, 7, 8, 9):
        for t in (3, 4):
            for rename in range(2):
                rng = Random(f"RJ03-fork-v1/{d}/{t}/{rename}")
                ids = rng.sample(range(NODES), NODES)
                end = d + 3 - t
                spine = ids[:end+1]
                goals = tuple(ids[end+1:end+3])
                rest = ids[end+3:]
                tails = [rest[j*(t-1):(j+1)*(t-1)] for j in range(4)]
                fixed = list(zip(spine, spine[1:]))
                for j, tail in enumerate(tails):
                    fixed.extend(zip(tail, tail[1:]))
                    fixed.append((tail[-1], goals[j//2]))
                unused = rest[4*(t-1):]
                fixed += list(zip([spine[0]] + unused, unused))
                order = rng.sample(range(len(fixed)+4), len(fixed)+4)
                for switch in (0, 1):
                    for inner in (0, 1):
                        exits = [(spine[d-t+(j ^ (2*switch) ^ inner)], tail[0])
                                 for j, tail in enumerate(tails)]
                        edges = fixed + exits
                        rules = tuple(edges[i] for i in order)
                        for rev in (0, 1):
                            s = State(spine[0], rules, goals[::-1] if rev else goals, d+2)
                            c = Case(f"fork_d{d}_t{t}", "fork", rename, switch, rev, s, inner)
                            paths = paths_for(c)
                            costs = [p["cost"] for p in paths]
                            if sorted(costs) != list(range(d+2, d+6)) or costs.index(d+2)//2 != switch ^ rev:
                                raise ValueError("Invalid fork transport")
                            for k, shortest in enumerate(routes(s)):
                                if len(shortest)+2 != min(costs[2*k:2*k+2]):
                                    raise ValueError("Fork replay and BFS disagree")
                            yield c
