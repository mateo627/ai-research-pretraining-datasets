"""Input views for one proof state. Never consume proof suffixes or labels."""
from collections import defaultdict
from functools import lru_cache
import hashlib
import re

VIEWS = ("raw", "tokens", "ast", "graph")


def windows(seq):
    # Retain absolute positions as well as local context. No vocabulary fitting.
    for i, item in enumerate(seq):
        yield f"pos:{i}:{item}"
        for n in (1, 2, 3):
            if i + n <= len(seq):
                yield f"{n}:{seq[i:i+n]!r}"


def edges(tree):
    if tree[0] == "app":
        return (("fn", tree[1]), ("arg", tree[2]))
    if tree[0] == "forall":
        return (("domain", tree[1]), ("body", tree[2]))
    return ()


def label(t):
    return f"{t[0]}:{t[1]}" if t[0] in ("ref", "const") else t[0]


def roots(state):
    for i, (_, ty) in enumerate(state["locals"]):
        yield f"decl{i}", ty
    yield "goal", state["target"]


def tree_features(t, root):
    yield root + "=" + label(t)
    for name, child in edges(t):
        yield from tree_features(child, root + "/" + name)


def graph_features(state):
    """Two rounds of directed neighborhood aggregation, including binder links."""
    labels, neighbors = {}, defaultdict(list)

    def connect(u, rel, v):
        neighbors[u].append((rel, v))
        neighbors[v].append(("back:" + rel, u))

    def visit(t, path):
        labels[path] = label(t)
        if t[0] == "ref":
            connect(path, "refers", f"decl{t[1]}")
        for rel, sub in edges(t):
            link = path + "/" + rel
            connect(path, rel, link)
            visit(sub, link)

    for root, ty in roots(state):
        labels[root] = root
        connect(root, "type", root + "/type")
        visit(ty, root + "/type")
    for node in labels:
        yield node + "=" + labels[node]
    for depth in (1, 2):
        updated = {}
        for node, value in labels.items():
            local = sorted((r, labels[u]) for r, u in neighbors[node])
            updated[node] = hashlib.blake2s(repr((value, local)).encode(), digest_size=8).hexdigest()
            yield f"round{depth}:{node}:{updated[node]}"
        labels = updated


def features(view, source, parent):
    if view == "raw":
        yield from windows(source)
    elif view == "tokens":
        yield from windows(re.findall(r"\w+|[^\w\s]", parent["pretty"]))
    elif view == "ast":
        for root, tree in roots(parent):
            yield from tree_features(tree, root)
    elif view == "graph":
        yield from graph_features(parent)
    else:
        raise ValueError(f"unknown input view {view}")


def target_features(tree):
    """Frozen shared target. Position matters even for the same bag of leaves."""
    leaves = []

    def walk(t):
        if t[0] == "ref":
            leaves.append(t[1])
        for _, child in edges(t):
            walk(child)

    walk(tree)
    for i, ref in enumerate(leaves):
        yield f"leaf:{i}:{ref}"
    yield from tree_features(tree, "formula")


@lru_cache(maxsize=65536)
def bucket(key):
    return int.from_bytes(hashlib.blake2s(key.encode(), digest_size=8).digest(), "big")


def vector(keys, width):
    import numpy as np

    x = np.zeros(width, dtype=np.float64)
    for k in keys:
        code = bucket(k)
        x[code % width] += 1 if code >> 63 else -1
    n = np.linalg.norm(x)
    if not n:
        raise ValueError("empty or degenerate encoding")
    return x / n
