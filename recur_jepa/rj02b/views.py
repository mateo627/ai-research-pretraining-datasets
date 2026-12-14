"""Encoders never receive metadata, verdicts, theorems' IDs, or future states."""

from __future__ import annotations

import re
from collections import defaultdict
from hashlib import blake2b
from itertools import combinations

from .panel import ATOMS, OPS

VIEWS = ("raw", "tokens", "ast", "graph")
WIDTH = 512
# One atom at each of three positions, two operator labels and an association.
HALF = len(ATOMS) * 3 + len(OPS) * 2 + 2


def walk(term, path=""):
    """Ordered paths through elaborated Lean expressions (no source parsing)."""
    tag = term[0]
    if tag in {"sort", "ref", "const"}:
        yield path, tag, term[1]
    elif tag in {"app", "forall"}:
        yield path, tag, ""
        for role, child in zip(("f", "x") if tag == "app" else ("d", "b"), term[1:], strict=True):
            yield from walk(child, path + role)
    else:
        raise ValueError(f"Unexpected Expr: {tag}")


def roots(state):
    yield from state["hypotheses"]
    yield "⊢", state["goal"]


def dependency_graph(state):
    """Typed graph. A local variable declaration is shared by all its uses."""
    nodes, edges = {}, []
    for owner, term in roots(state):
        nodes[owner] = "goal" if owner == "⊢" else "hypothesis"
        for path, tag, value in walk(term):
            key = owner + "/" + path
            nodes[key] = tag if tag == "ref" else tag + value
            parent, label = (key[:-1], path[-1]) if path else (owner, "type")
            edges.append((parent, label, key))
            if tag == "ref":
                if value not in nodes:
                    raise ValueError(f"Unbound local reference: {value}")
                edges.append((key, "uses", value))
    return nodes, edges


def items(view, statement, state):
    """One view of the statement *before* applying either candidate."""
    if view == "raw":
        for i, byte in enumerate(statement.encode("utf-8")):
            yield f"{i}:{byte}"
    elif view == "tokens":
        # Identifier/delimiter tokenizer for the restricted pretty-printed grammar.
        for i, token in enumerate(re.findall(r"\w+|[^\s\w]", state["text"])):
            yield f"{i}:{token}"
    elif view == "ast":
        for owner, term in roots(state):
            for path, tag, value in walk(term):
                yield f"{owner}/{path}:{tag}:{value}"
    elif view == "graph":
        nodes, edges = dependency_graph(state)
        incoming = defaultdict(list)
        for src, relation, dst in edges:
            yield f"{src}:{nodes[src]}:{relation}:{nodes[dst]}"
            if relation == "uses":
                # A typed edge to a declaration, plus paths via the shared node.
                yield f"{src}:uses:{dst}"
                incoming[dst].append(src)
        for uses in incoming.values():
            for first, second in combinations(uses, 2):
                yield f"{first}:shares-local:{second}"
    else:
        raise ValueError(f"Unknown view {view}")


def features(view, statement, state):
    """Signed feature hashing gives every model exactly the same input width."""
    x = [0] * WIDTH
    for item in items(view, statement, state):
        h = blake2b(item.encode(), digest_size=8).digest()
        x[int.from_bytes(h[:4], "little") % WIDTH] += 1 if h[4] & 1 else -1
    return x


def binary(node):
    if node[0] == "forall":
        return "Imp", node[1], node[2]
    if node[0] == "app" and node[1][0] == "app" and node[1][1][0] == "const":
        return node[1][1][1], node[1][2], node[2]
    raise ValueError("Expected binary connective")


def coordinates(node):
    """Lossless slots for a three-leaf formula in this panel, before rotation."""
    outer, a, c = binary(node)
    if a[0] != "ref":
        inner, a, b = binary(a)
        side = 0
    else:
        inner, b, c = binary(c)
        side = 1
    vector = [0] * HALF
    for i, leaf in enumerate((a, b, c)):
        if leaf[0] != "ref":
            raise ValueError("Malformed formula")
        vector[i * len(ATOMS) + ATOMS.index(leaf[1])] = 1
    for i, op in enumerate((outer, inner)):
        vector[3 * len(ATOMS) + i * len(OPS) + OPS.index(op)] = 1
    vector[HALF - 2 + side] = 1
    return vector


def successor(state):
    """Common frozen target from the observed open subgoal and available fact."""
    return coordinates(state["goal"]) + coordinates(dict(state["hypotheses"])["h"])
