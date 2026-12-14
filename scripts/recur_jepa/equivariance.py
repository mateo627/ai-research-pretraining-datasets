"""Paired statements and constructive equivalence certificates for RJ-02C."""
from dataclasses import dataclass
from itertools import combinations, product
import json
import random
import re
import subprocess

from .cases import BINARY, shapes, term
from .verify import digest

TRANSFORMS = ("rename", "reorder", "associate", "commute", "decompose", "fold")
NAMES = ("P", "Q", "R", "D", "x", "y", "z", "k", "n")
RENAMED = ("U", "V", "W", "E", "a", "b", "c", "j", "m")
PRELUDE = """import Lean
set_option autoImplicit false
set_option linter.unusedVariables false

def rjcFold (p : Prop) : Prop := p
"""


def render(tree, leaves, ops):
    if tree[0] == "ref":
        return leaves[tree[1]]
    fn = tree[1]
    return ops[fn[1][1]](render(fn[2], leaves, ops), render(tree[2], leaves, ops))


def truth(tree):
    # All 32 valuations of three propositions and two independent equalities.
    bits = [sum(((i >> j) & 1) << i for i in range(32)) for j in range(5)]
    return render(tree, bits, {"And": int.__and__, "Or": int.__or__})


def schema_pairs(seed, count):
    """Reordering leaves cannot change a homogeneous formula's truth function."""
    schemas = [(s, ops) for s in shapes(5) for ops in product(BINARY, repeat=4)
               if len(set(ops)) > 1]
    if not 4 <= count <= len(schemas):
        raise ValueError("families must be between 4 and 196")
    rng = random.Random(seed)
    rng.shuffle(schemas)
    for shape, ops in schemas[:count]:
        indices = rng.sample(range(5), 5)
        a = term(shape, iter(ops), iter(indices))
        swaps = list(combinations(range(5), 2))
        rng.shuffle(swaps)
        for i, j in swaps:
            alt = indices.copy()
            alt[i], alt[j] = alt[j], alt[i]
            b = term(shape, iter(ops), iter(alt))
            if truth(a) != truth(b):
                yield a, b
                break
        else:
            raise ValueError("no distinct second formula")


def binders(names):
    return f"({' '.join(names[:4])} : Prop) ({' '.join(names[4:])} : Nat)"


def formula(tree, names, associate=False, fold=False):
    p, q, r, _, x, y, z, k, n = names

    def atom(t):
        lhs = f"{x} + ({t} + {k})" if associate else f"({x} + {t}) + {k}"
        return f"({lhs} = {n})"

    leaves = (p, q, r, atom(y), atom(z))
    value = render(tree, leaves, {"And": lambda a, b: f"({a} ∧ {b})",
                                  "Or": lambda a, b: f"({a} ∨ {b})"})
    return f"(rjcFold {value})" if fold else value


@dataclass(frozen=True)
class View:
    family: int
    order: int
    transform: str
    base: tuple

    @property
    def key(self):
        return f"rjc_{self.family}_{self.order}_{self.transform}"

    @property
    def split(self):
        return "test" if self.family % 4 == 0 else "train"

    def has(self, name):
        return self.transform in (name, "composition")

    @property
    def flip(self):
        return int(self.has("commute"))

    @property
    def names(self):
        return RENAMED if self.has("rename") else NAMES

    @property
    def options(self):
        return tuple(formula(self.base[i ^ self.flip], self.names, self.has("associate"),
                             self.has("fold")) for i in range(2))

    @property
    def actions(self):
        if self.has("decompose"):
            return ("refine Or.inl (id ?_)", "refine Or.inr (id ?_)")
        return ("left", "right")

    def context(self, given):
        h = "w" if self.has("rename") else "h"
        hyps = [(h, self.options[given]), ("d", self.names[3])]
        return hyps[::-1] if self.has("reorder") else hyps

    def statement(self, given):
        args = " ".join(f"({n} : {ty})" for n, ty in self.context(given))
        return f"∀ {binders(self.names)} {args}, ({' ∨ '.join(self.options)})"


def panel(seed, families):
    for f, trees in enumerate(schema_pairs(seed, families)):
        transforms = ("original", *TRANSFORMS)
        if f % 4 == 0:
            transforms += ("composition",)
        for order in (0, 1):
            for name in transforms:
                yield View(f, order, name, trees[::1 - 2 * order])


def certificate(view):
    """Prove both slot correspondences and transport of the entire disjunction.

    Applying the transformed lambda to the original binders checks alpha-renaming.
    Both actions must leave their declared goal and close with the supplied witness.
    """
    src = [formula(t, NAMES) for t in view.base]
    dst = [f"((fun {binders(view.names)} => {opt}) {' '.join(NAMES)})"
           for opt in view.options]
    flip = view.flip
    eqs = [f"({a} ↔ {dst[i ^ flip]})" for i, a in enumerate(src)]
    goal = f"(({' ∨ '.join(src)}) ↔ ({' ∨ '.join(dst)}))"
    lines = [f"theorem {view.key} :",
             f"    (∀ {binders(NAMES)}, {eqs[0]} ∧ {eqs[1]} ∧ {goal}) ∧",
             f"    ({view.statement(0)}) ∧ ({view.statement(1)}) := by",
             "  constructor", "  · intro " + " ".join(NAMES)]
    for i in (0, 1):
        lines.append(f"    have e{i} : {eqs[i]} := by")
        if view.has("associate"):
            plain = formula(view.base[i], NAMES, associate=True)
            lines.append(f"      change {src[i]} ↔ {plain}")
            lines.append("      rw [Nat.add_assoc x y k, Nat.add_assoc x z k]")
        else:
            lines.append("      exact Iff.rfl")
    left, right = ("Or.inr", "Or.inl") if flip else ("Or.inl", "Or.inr")
    lines += ["    refine ⟨e0, e1, ?_⟩", "    constructor",
              f"    · exact fun u => Or.elim u (fun a => {left} (e0.mp a)) "
              f"(fun b => {right} (e1.mp b))",
              f"    · exact fun u => Or.elim u (fun a => {left} (e{flip}.mpr a)) "
              f"(fun b => {right} (e{1-flip}.mpr b))", "  constructor"]
    for i in (0, 1):
        h = "w" if view.has("rename") else "h"
        intro = [*view.names, *(n for n, _ in view.context(i))]
        lines += ["  · intro " + " ".join(intro),
                  f"    fail_if_success ({view.actions[1-i]}; exact {h})",
                  f"    {view.actions[i]}", f"    change {view.options[i]}", f"    exact {h}"]
    lines.append(f"#print axioms {view.key}")
    return "\n".join(lines) + "\n"


def receipts(stdout, expected):
    seen = set()
    for line in stdout.splitlines():
        if not line.strip():
            continue
        msg = json.loads(line)
        text = msg["data"].strip()
        if msg["severity"] == "error" or "sorry" in text:
            raise ValueError(text[:300])
        if msg["severity"] == "information":
            m = re.fullmatch(r"'?(rjc_\w+)'? does not depend on any axioms\.?", text)
            if not m or m[1] in seen:
                raise ValueError(f"invalid or duplicate Lean receipt: {text[:200]}")
            seen.add(m[1])
    if seen != set(expected):
        raise ValueError("Lean receipt set differs from expected declarations")
    return sorted(seen)


def jobs(views, out, toolchain, timeout):
    """Prepare, or run each exact batch twice. A partial panel never reaches training."""
    batches = []
    for start in range(0, len(views), 48):
        batch = views[start:start + 48]
        source = PRELUDE + "".join("\n" + certificate(v) for v in batch)
        path = out / f"batch_{start:04d}.lean"
        path.write_bytes(source.encode())
        names = [v.key for v in batch]
        if len(set(names)) != len(names):
            raise ValueError("duplicate case")
        batches.append(dict(file=path.name, sha256=digest(path.read_bytes()), keys=names))
        if toolchain is None:
            continue
        for trial in (1, 2):
            run = subprocess.run([toolchain[0], "--json", str(path.resolve())], timeout=timeout,
                                 capture_output=True)
            log = out / f"{path.stem}_{trial}.jsonl"
            log.write_bytes(run.stdout)
            log.with_suffix(".stderr").write_bytes(run.stderr)
            if run.returncode or digest(path.read_bytes()) != batches[-1]["sha256"]:
                raise RuntimeError(f"Lean failed or input changed. Inspect {log} and .stderr")
            receipts(run.stdout.decode(), names)
    return dict(batches=batches, version=toolchain[1] if toolchain else None,
                replays=2 if toolchain else 0, certificates=len(views) if toolchain else None)
