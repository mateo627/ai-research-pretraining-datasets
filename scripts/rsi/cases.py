"""Balanced, family-disjoint propositional problems and Lean jobs."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from pathlib import Path
import random

PROBE = Path(__file__).with_name("Probe.lean")
NAMES = ("P", "Q", "R", "S", "T")
BINARY = {"And": "∧", "Or": "∨"}


@lru_cache(None)
def shapes(n):
    """All ordered full binary trees with n leaves, excluding variable names."""
    if n == 1:
        return (None,)
    return tuple((a, b) for i in range(1, n)
                 for a in shapes(i) for b in shapes(n - i))


def term(shape, ops, leaves):
    if shape is None:
        return ["ref", next(leaves)]
    op = next(ops)
    return ["app", ["app", ["const", op], term(shape[0], ops, leaves)],
            term(shape[1], ops, leaves)]


def pretty(t):
    if t[0] == "ref":
        return NAMES[t[1]]
    if t[0] == "forall":
        return f"({pretty(t[1])} → {pretty(t[2])})"
    return f"({pretty(t[1][2])} {BINARY[t[1][1][1]]} {pretty(t[2])})"


@dataclass(frozen=True)
class Case:
    family: int
    split: str
    task: str
    order: int
    swap: int
    choices: tuple
    demand: list

    @property
    def key(self):
        return f"rj_{self.family}_{self.task}_{self.order}_{self.swap}"

    @property
    def correct(self):
        return self.order ^ self.swap

    @property
    def actions(self):
        return ("left", "right") if self.task == "or" else ("apply fa", "apply fb")

    @property
    def context(self):
        ctx = [[p, ["sort"]] for p in NAMES]
        if self.task == "apply":
            for name, arg in zip(("fa", "fb"), self.choices):
                ctx.append([name, ["forall", arg, ["ref", 4]]])
        return ctx + [["h", self.demand]]

    @property
    def goal(self):
        if self.task == "apply":
            return ["ref", 4]
        return ["app", ["app", ["const", "Or"], self.choices[0]], self.choices[1]]

    @property
    def source(self):
        # No declaration name, proof, case number or branch order metadata.
        args = " ".join(f"({name} : {pretty(t)})" for name, t in self.context[5:])
        return f"(P Q R S T : Prop) {args} : {pretty(self.goal)}"

    def simulated(self):
        """Python fixture. No elaboration or proof checking occurs."""
        hyps = "\n".join(f"{n} : {pretty(t)}" for n, t in self.context[5:])
        return [{"locals": self.context, "target": t,
                 "pretty": f"P Q R S T : Prop\n{hyps}\n⊢ {pretty(t)}"}
                for t in (self.goal, *self.choices)]


def panel(seed, families):
    # 14 shapes with 5 leaves x 16 connective sequences = 224 families.
    schemas = [(s, ops) for s in shapes(5) for ops in product(BINARY, repeat=4)]
    if not 4 <= families <= len(schemas):
        raise ValueError("families must be between 4 and 224")
    rng = random.Random(seed)
    rng.shuffle(schemas)
    cases = []
    for i, (shape, ops) in enumerate(schemas[:families]):
        # Keep the same multiset. Swapping two distinct atoms changes the formula.
        leaves = rng.sample(range(4), 4) + [rng.randrange(4)]
        j, k = rng.sample(range(4), 2)
        alt = leaves.copy()
        alt[j], alt[k] = alt[k], alt[j]
        pair = tuple(term(shape, iter(ops), iter(xs)) for xs in (leaves, alt))
        split = "test" if i % 4 == 0 else "train"
        for task, order, swap in product(("or", "apply"), (0, 1), (0, 1)):
            cases.append(Case(i, split, task, order, swap, pair[::1 - 2 * order], pair[swap]))
    return cases


def lean_job(cases):
    lines = PROBE.read_text(encoding="utf-8").splitlines()
    locations = {}
    for c in cases:
        lines.extend(["", f"theorem {c.key} {c.source} := by"])
        for pos, step in enumerate(("rj_before", *("rj_branch " + a for a in c.actions))):
            lines.append(f"  {step}")
            locations[len(lines)] = (c.key, pos)
        # Test only this exact continuation. Successful controls are full theorems.
        lines.extend([f"  fail_if_success ({c.actions[1-c.correct]}; exact h)",
                      f"  {c.actions[c.correct]}", "  exact h",
                      f"#print axioms {c.key}"])
    return "\n".join(lines) + "\n", locations
