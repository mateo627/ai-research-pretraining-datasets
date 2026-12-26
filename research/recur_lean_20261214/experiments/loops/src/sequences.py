"""Frozen deterministic cases for the causal language and state-tracking pilots."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import numpy as np

SOURCE = ('https://raw.githubusercontent.com/karpathy/char-rnn/'
          '6f9487a6fe5b420b7ca9afb0d7c078e37c1d1b4e/data/tinyshakespeare/input.txt')
DIGEST = '86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed'
TASKS = ('char', 's4', 'c5')
MOVES = ((0, 1, 2, 3), (1, 0, 2, 3), (1, 2, 3, 0), (3, 0, 1, 2))


@dataclass(frozen=True)
class Spec:
    tokens: int
    classes: int
    width: int
    batch: int
    length: int
    window: int


SPECS = {'s4': Spec(5, 24, 64, 64, 16, 4),
         'c5': Spec(5, 5, 64, 64, 16, 4),
         'char': Spec(65, 65, 64, 16, 96, 8)}


@lru_cache(maxsize=1)
def s4_table():
    group = list(permutations(range(4)))
    return np.array([[group.index(tuple(g[m[i]] for i in range(4))) for m in MOVES]
                     for g in group], dtype=np.int64)


def state_targets(task, actions):
    """Every target depends only on that prefix. The previous label is never an input."""
    if task == 'c5':
        return np.cumsum(np.array([0, 1, 2, 4])[actions], axis=1) % 5
    assert task == 's4'
    transitions = s4_table()
    labels = np.empty(actions.shape, dtype=np.int64)
    h = np.zeros(len(actions), dtype=np.int64)
    for j, a in enumerate(actions.T):
        h = transitions[h, a]
        labels[:, j] = h
    return labels


def state_batch(task, moves):
    start = np.full((len(moves), 1), 4, dtype=np.int64)
    return np.concatenate((start, moves), 1), state_targets(task, moves)


def prefix_id(moves, k=12):
    """One integer for k base-four digits, k <= 16."""
    assert 1 <= k <= 16
    return np.asarray(moves[:, :k], dtype=np.int64) @ (4 ** np.arange(k, dtype=np.int64))


def load_text(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != DIGEST or len(raw) != 1115394:
        raise ValueError('Use the pinned input file from ' + SOURCE)
    x = np.frombuffer(raw, np.uint8)
    table, codes = np.unique(x, return_inverse=True)
    assert len(table) == 65 and table.max() < 128
    i, j = len(x) * 90 // 100, len(x) * 95 // 100
    assert np.array_equal(np.unique(x[:i]), table)
    return (codes[:i], codes[i:j], codes[j:])


def text_cases(data, length):
    n = (len(data) - 1) // length
    assert n > 0
    return data[:n*length].reshape(n, length), data[1:n*length+1].reshape(n, length)


@lru_cache(maxsize=1)
def heldout():
    """Disjoint 12-move prefixes in development and test, paired across all arms."""
    taken = set()
    rng = np.random.default_rng(20261215)
    panels = []
    for size in (1024, 2048):
        rows = []
        while len(rows) < size:
            a = rng.integers(4, size=(size, 64), dtype=np.int64)
            for z, u in zip(a, prefix_id(a)):
                if int(u) not in taken:
                    taken.add(int(u))
                    rows.append(z)
                    if len(rows) == size:
                        break
        panels.append(np.ascontiguousarray(rows))
    return tuple(panels), frozenset(taken)


class Stream:
    def __init__(self, task, seed, path):
        self.task = task
        self.spec = SPECS[task]
        self.rng = np.random.default_rng(seed + 12000)
        self.rejections = 0
        if task == 'char':
            self.train, self.dev, self.test = load_text(path)
        else:
            (self.dev, self.test), self.reserved = heldout()

    def batch(self):
        s = self.spec
        if self.task == 'char':
            anchors = self.rng.integers(len(self.train)-s.length, size=(s.batch, 1))
            chars = self.train[anchors + np.arange(s.length + 1)]
            return chars[:, :-1], chars[:, 1:]
        actions = self.rng.integers(4, size=(s.batch, s.length))
        while True:
            reject = [i for i, k in enumerate(prefix_id(actions)) if int(k) in self.reserved]
            if not reject:
                break
            self.rejections += len(reject)
            actions[reject, :] = self.rng.integers(4, size=(len(reject), s.length))
        return state_batch(self.task, actions)

    def evaluation(self, split):
        assert split in ('dev', 'test')
        data = self.dev if split == 'dev' else self.test
        if self.task == 'char':
            return text_cases(data, self.spec.length)
        return state_batch(self.task, data)
