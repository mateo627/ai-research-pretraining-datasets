"""Build a fixed, paired propositional panel without reading any corpora."""

from __future__ import annotations

import hashlib
import itertools
import json
from dataclasses import dataclass
from pathlib import Path

OPS = ("And", "Or", "Iff", "Imp")
SYMBOL = dict(zip(OPS, ("∧", "∨", "↔", "→"), strict=True))
# Keep both associations and both orders of each reserved operator pair together.
TEST = {frozenset(("And", "Or")), frozenset(("Iff", "Imp"))}
ATOMS = tuple(f"p{i}" for i in range(6))
Form = str | tuple[str, "Form", "Form"]
ACTIONS = {"hypothesis": ("apply lh", "apply rh"), "order": ("apply Or.inl", "apply Or.inr")}


def digest(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def render(f: Form) -> str:
    if isinstance(f, str):
        return f
    op, left, right = f
    return f"({render(left)} {SYMBOL[op]} {render(right)})"


def expr(f: Form) -> list:
    """Expected Lean Expr for this grammar. Also used for fixture-only runs."""
    if isinstance(f, str):
        return ["ref", f]
    op, left, right = f
    if op == "Imp":
        return ["forall", expr(left), expr(right)]
    return ["app", ["app", ["const", op], expr(left)], expr(right)]


@dataclass(frozen=True)
class Case:
    pair: str
    family: str
    split: str
    edit: str
    fact: Form
    options: tuple[Form, Form]

    @property
    def actions(self):
        return ACTIONS[self.edit]

    @property
    def winner(self) -> int:
        return self.options.index(self.fact)

    @property
    def premises(self) -> dict[str, Form]:
        left, right = self.options
        terms = {"h": self.fact}
        if self.edit == "hypothesis":
            terms.update(lh=("Imp", left, "z"), rh=("Imp", right, "z"))
        return terms

    @property
    def goal(self) -> Form:
        if self.edit == "order":
            return ("Or", *self.options)
        return "z"

    @property
    def statement(self) -> str:
        args = " ".join(f"({k} : {render(v)})" for k, v in self.premises.items())
        return f"({' '.join(ATOMS)} z : Prop) {args} : {render(self.goal)}"

    @property
    def key(self) -> str:
        return digest(self.statement)[:20]

    def expected(self, action: int | None = None) -> dict:
        goal = self.goal if action is None else self.options[action]
        props = [*ATOMS, "z"]
        ctx = [[p, ["sort", "Prop"]] for p in props]
        ctx.extend([k, expr(v)] for k, v in self.premises.items())
        lines = [" ".join(props) + " : Prop"]
        lines.extend(f"{k} : {render(v)}" for k, v in self.premises.items())
        lines.append("⊢ " + render(goal))
        return {"hypotheses": ctx, "goal": expr(goal), "text": "\n".join(lines)}

    def manifest(self) -> dict:
        return {
            "key": self.key,
            "statement": self.statement,
            "actions": self.actions,
            "pair": self.pair,
            "family": self.family,
            "split": self.split,
            "edit": self.edit,
        }


def _formula(outer, inner, side, atoms):
    a, b, c = atoms
    if side == "L":
        return outer, (inner, a, b), c
    return outer, a, (inner, b, c)


def generate(pairs_per_family: int = 8) -> list[Case]:
    """32 syntax families, 24 for training, 8 held out. Two states per pair."""
    if pairs_per_family not in (2, 4, 8, 16, 32, 64):
        raise ValueError("Use 2, 4, 8, 16, 32 or 64 pairs per family")
    panel = []
    for outer, inner, side in itertools.product(OPS, OPS, "LR"):
        family = f"{outer}-{inner}-{side}"
        split = "test" if frozenset((outer, inner)) in TEST else "train"

        for edit in ACTIONS:
            # Stable per-family permutations. The edit changes either h or the
            # order of disjuncts, never the actions. Vary overlap with the foil.
            salt = f"RJ-02B-v1/{family}/{edit}/"
            triples = sorted(
                itertools.permutations(ATOMS, 3), key=lambda p: digest(salt + "".join(p))
            )
            used = set()
            for i in range(pairs_per_family // 2):
                pair = digest(salt + str(i))[:16]
                for triple in triples:
                    rest = sorted(set(ATOMS) - set(triple), key=lambda p: digest(pair + p))
                    changed = sorted(range(3), key=lambda j: digest(pair + str(j)))[: 1 + i % 3]
                    alt = tuple(rest[j] if j in changed else t for j, t in enumerate(triple))
                    if triple not in used and alt not in used:
                        used.update((triple, alt))
                        break
                else:
                    raise ValueError("Exhausted distinct pairs")
                a = _formula(outer, inner, side, triple)
                b = _formula(outer, inner, side, alt)
                panel.append(Case(pair, family, split, edit, a, (a, b)))
                fact, order = (b, (a, b)) if edit == "hypothesis" else (a, (b, a))
                panel.append(Case(pair, family, split, edit, fact, order))
    if len({c.key for c in panel}) != len(panel):
        raise ValueError("Repeated statement or digest")
    return sorted(panel, key=lambda c: c.key)


def sources(panel: list[Case]) -> dict[str, str]:
    """No theorem text, tactics or custom imports supplied by an external file."""
    audit = ["set_option autoImplicit false", "set_option linter.unusedVariables false"]
    traces = [Path(__file__).with_name("Probe.lean").read_text(encoding="utf-8").rstrip()]
    manifest = []
    for c in panel:
        manifest.append(json.dumps(c.manifest(), sort_keys=True, ensure_ascii=False))
        left, right = c.actions
        traces.extend(
            (
                f"\nexample {c.statement} := by",
                f'  rj_probe "{c.key}/0" => {left}',
                f'  rj_probe "{c.key}/1" => {right}',
                f"  first | ({left}; assumption) | ({right}; assumption)",
            )
        )
        name = f"rj_{c.key}"
        audit.extend(
            (
                f"\ntheorem {name} {c.statement} := by",
                f"  fail_if_success ({c.actions[1 - c.winner]}; assumption)",
                f"  {c.actions[c.winner]}",
                "  assumption",
                f"#print axioms {name}",
            )
        )
    return {
        name: "\n".join(lines) + "\n"
        for name, lines in (
            ("panel.jsonl", manifest),
            ("Transitions.lean", traces),
            ("Replay.lean", audit),
        )
    }
