"""Deterministic test graphs. The scoring policies never receive reference paths."""
from dataclasses import replace

from ..rj03 import panel as base


def worlds(depths, gaps, trunks, split):
    for d in depths:
        for gap in gaps:
            for trunk in trunks:
                if 2*d + gap + 1 - trunk > base.NODES:
                    continue
                for rename in range(2):
                    fact, options, variants = base._world(d, gap, trunk, rename)
                    for switch, rules in enumerate(variants):
                        for reverse in range(2):
                            goals = options[::-1] if reverse else options
                            state = base.State(fact, rules, goals, d+2)
                            lengths = tuple(map(len, base.routes(state)))
                            if sorted(lengths) != [d, d+gap] or lengths[switch ^ reverse] != d:
                                raise ValueError("Invalid rewire")
                            yield base.Case(f"d{d}_g{gap}_t{trunk}", split, rename,
                                            switch, reverse, state)


def detours(cases, paired=False):
    """Give one side another, longer route without changing either shortest cost."""
    for case in cases:
        s = case.state
        paths = base.routes(s)
        lengths = tuple(map(len, paths))
        short = lengths.index(min(lengths))
        for side in ((short, 1-short) if paired else (short,)):
            other = 1-side
            # Order the exclusive edges from the fact to the selected goal.
            sites = [i for i in reversed(paths[side]) if i not in paths[other]]
            if paired:
                # Equal placement depths on both sides. The new route costs at
                # least d+1 to reach its insertion point and cannot be shorter.
                d = min(lengths)
                sites = [sites[0], paths[side][lengths[side]-d]]
            for edge in sites:
                extra = (s.options[other], s.rules[edge][1])
                new = replace(s, rules=s.rules+(extra,))
                if tuple(map(len, base.routes(new))) != lengths:
                    raise ValueError("Detour changed a shortest distance")
                yield replace(case, state=new, split="paired" if paired else "detour")


def paths(case):
    """Construct two shortest scripts and cross-check BFS by topological relaxation."""
    s = case.state
    dist = {s.fact: 0}
    incoming = [[] for _ in range(base.NODES)]
    for src, dst in s.rules:
        incoming[dst].append(src)
    if incoming[s.fact]:
        raise ValueError("Incoming implication to the fact")
    while len(dist) < base.NODES:
        before = len(dist)
        for dst, parents in enumerate(incoming):
            if dst not in dist and parents and all(src in dist for src in parents):
                dist[dst] = 1 + min(dist[src] for src in parents)
        if len(dist) == before:
            raise ValueError("Cycle or unreachable atom")
    costs = [dist[g]+2 for g in s.options]
    if min(costs) != s.budget or costs[0] == costs[1]:
        raise ValueError("Expected one cheaper opening")
    result = []
    for goal, steps in zip(s.options, base.routes(s), strict=True):
        goals = [goal]
        for step in steps:
            src, dst = s.rules[step]
            if dst != goals[-1]:
                raise ValueError("Broken proof chain")
            goals.append(src)
        if goals[-1] != s.fact or len(steps) != dist[goal]:
            raise ValueError("Invalid proof distance")
        result.append(dict(goals=goals, steps=list(steps), cost=2+len(steps)))
    return result


def generate(full=True):
    original = base.generate()
    transfer = [c for c in original if c.split == "transfer"]
    longer = list(worlds((11, 12, 13), (1, 2, 3), (4, 5, 6), "longer"))
    fresh = worlds((8, 9, 10), (1, 2), (1, 3), "paired")
    panels = dict(transfer=transfer, longer=longer, detour=list(detours(transfer)),
                  paired=list(detours(fresh, paired=True)))
    prior = {c.key for c in original if c.split != "transfer"}
    for name, cases in panels.items():
        ids = {c.key for c in cases}
        if len(ids) != len(cases) or ids & prior:
            raise ValueError("Duplicate state or overlap with earlier graphs")
        prior.update(ids)
        if not full:
            panels[name] = cases[:32]
    return panels
