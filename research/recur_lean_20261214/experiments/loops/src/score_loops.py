"""Evaluate every frozen loop checkpoint on the specified panels.

Each saved result uses a particular training fingerprint and scorer digest.
Missing checkpoints are left untouched, allowing evaluation during training.
"""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import time

import numpy as np
import torch

from fit_loops import jobs, restore, dump, utc, STEPS
from sequences import SPECS, Stream
from looped import Looped

DEPTHS = (1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 24, 32, 64)
LENGTHS = (4, 8, 12, 16, 24, 32, 48, 64)
THRESHOLDS = (0., .5, .6, .7, .8, .9, .95, .99)
FIELDS = ('answer', 'nll', 'confidence', 'brier', 'movement')


def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def metrics(h, prev, logits, truth):
    if not torch.isfinite(logits).all() or not torch.isfinite(h).all():
        raise FloatingPointError('non-finite state or logits')
    dy = (h.double() - prev.double()).norm(dim=-1)
    shift = dy / prev.double().norm(dim=-1).clamp_min(1e-12)
    lp = torch.log_softmax(logits.double(), -1)
    prob = lp.exp()
    chosen = lp.gather(-1, truth[..., None]).squeeze(-1)
    confidence, pred = prob.max(dim=-1)
    brier = prob.square().sum(dim=-1) + 1. - 2. * chosen.exp()
    return dict(answer=pred, nll=-chosen, confidence=confidence, brier=brier, movement=shift)


@torch.inference_mode()
def panel(net, task, xy, split, batch):
    x, y = map(torch.from_numpy, xy)
    if task == 'char':
        columns = torch.arange(y.shape[1])
    else:
        columns = torch.tensor(LENGTHS) - 1
    depths = DEPTHS if split == 'test' else DEPTHS[:8]
    shape = (len(depths), len(x), len(columns))
    out = {k: np.empty(shape, 'i2' if k == 'answer' else 'f8') for k in FIELDS}
    true = y.index_select(1, columns)
    # State tracking starts with the auxiliary start token at index 0.
    positions = columns + (x.shape[1] - y.shape[1])
    for start in range(0, len(x), batch):
        sl = slice(start, start+batch)
        tokens = x[sl]
        prev = net.pre(net.emb(tokens)).index_select(1, positions)
        for d, hidden in enumerate(net.steps(tokens, depths[-1]), 1):
            now = hidden.index_select(1, positions)
            if d in depths:
                try:
                    z = metrics(now, prev, net.head(now), true[sl])
                except FloatingPointError as e:
                    raise FloatingPointError(f'{split} depth {d} batch {start}: {e}') from e
                idx = depths.index(d)
                for k, v in z.items():
                    out[k][idx, sl] = v.numpy()
            prev = now
    out['truth'] = true.numpy()
    out['depths'] = np.array(depths)
    return out


def selected(panel, stopping, pos):
    rows = np.arange(len(stopping))
    return {k: panel[k][stopping-1, rows, pos] for k in FIELDS}


def scores(given, truth, base):
    same = given['answer'] == base
    y = given['answer'] == truth
    y4 = base == truth
    gain = y & ~y4
    loss = ~y & y4
    assert y.sum() == y4.sum()+gain.sum()-loss.sum()
    z = dict(n=truth.size, correct=int(y.sum()), accuracy=float(y.mean()),
             gain_vs4=int(gain.sum()), loss_vs4=int(loss.sum()), agree_vs4=float(same.mean()))
    for k in FIELDS[1:]:
        z[k] = float(given[k].mean())
        assert np.isfinite(z[k]), k
    assert -.0000001 <= z['brier'] <= 2.0000001
    assert z['nll'] >= 0 and 0 <= z['confidence'] <= 1
    assert 0 <= z['accuracy'] <= 1 and z['movement'] >= 0
    return z


def fixed_summary(p, task):
    char = task == 'char'
    report = []
    for pos, length in enumerate([96] if char else LENGTHS):
        col = slice(None) if char else pos
        truth = p['truth'][:, col]
        base = p['answer'][3, :, col]
        for i, d in enumerate(p['depths']):
            if char and d in (5, 7):
                continue
            vals = {k: p[k][i, :, col] for k in FIELDS}
            report.append(dict(depth=int(d), length=length, **scores(vals, truth, base)))
    return report


def stopping(panel, pos, policy):
    n = panel['answer'].shape[1]
    if policy[0] == 'fixed':
        return np.full(n, policy[1], dtype=int)
    a = panel['answer'][:8, :, pos]
    c = panel['confidence'][:8, :, pos]
    ok = (a[1:] == a[:-1]) & (c[1:] >= policy[1])
    # The eighth answer is always used if no earlier condition holds.
    ok[-1] = True
    return np.argmax(ok, axis=0) + 2


def evaluate_rule(panel, pos, policy):
    stop = stopping(panel, pos, policy)
    vals = selected(panel, stop, pos)
    return dict(mode=policy[0], value=policy[1], length=LENGTHS[pos],
                mean_depth=float(stop.mean()), distribution=dict(sorted(Counter(stop.tolist()).items())),
                **scores(vals, panel['truth'][:, pos], panel['answer'][3, :, pos]))


def choose(dev):
    policies = [('fixed', d) for d in range(1, 5)] + [('adaptive', t) for t in THRESHOLDS]
    candidates = [evaluate_rule(dev, LENGTHS.index(16), p) for p in policies]
    feasible = [i for i, r in enumerate(candidates) if r['mean_depth'] <= 4.]
    best = min(feasible, key=lambda i: (-candidates[i]['correct'], candidates[i]['mean_depth'],
                                        int(policies[i][0] != 'fixed'), i))
    return policies[best], candidates, best


def score(opts, task, arm, seed):
    stem = f'{task}-{arm}-{seed:03}'
    path = opts.models / (stem+'.npz')
    log = path.with_suffix('.json')
    dst = opts.out / (stem+'.json')
    if not log.exists():
        return False
    meta = json.loads(log.read_text())
    assert (task, arm, seed) == (meta['task'], meta['arm'], meta['seed'])
    assert meta['steps'] == STEPS[task]
    assert digest(path) == meta['model']
    code = sha256(b''.join(Path(__file__).with_name(f).read_bytes() for f in
                           ('fit_loops.py', 'looped.py', 'sequences.py'))).hexdigest()
    assert meta['training_code'] == code
    spec = dict(task=task, arm=arm, seed=seed, model=meta['model'], scorer=digest(__file__),
                training_code=code, stream=meta['stream'], batch=opts.batch)
    if dst.exists():
        saved = json.loads(dst.read_text())
        assert all(saved[k] == v for k, v in spec.items()), 'Use a new output directory for changed scores'
        return True
    t, c = time.monotonic(), time.process_time()
    try:
        net = restore(path, Looped(SPECS[task], arm))
        data = Stream(task, seed, opts.text)
        if task != 'char':
            # Selection is frozen on development before evaluating the test panel.
            rule, candidates, idx = choose(panel(net, task, data.evaluation('dev'), 'dev', opts.batch))
            spec.update(development=candidates, chosen=idx)
        test = panel(net, task, data.evaluation('test'), 'test', opts.batch)
        spec.update(fixed=fixed_summary(test, task))
        if task != 'char':
            spec['policy'] = [evaluate_rule(test, i, rule) for i in range(len(LENGTHS))]
        spec.update(status='scored')
    except FloatingPointError as exc:
        spec.update(status='diverged', error=str(exc))
    spec.update(cpu=round(time.process_time()-c, 3), elapsed=round(time.monotonic()-t, 3), end=utc())
    dump(dst, spec)
    print(spec['end'], stem, spec['status'], spec['elapsed'], flush=True)
    return True


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--text', type=Path, required=True)
    a.add_argument('--models', type=Path, required=True)
    a.add_argument('--out', type=Path, required=True)
    a.add_argument('--batch', type=int, default=32)
    a.add_argument('--complete', action='store_true')
    opts = a.parse_args()
    assert opts.batch > 0
    opts.out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    count = sum(score(opts, *j) for j in jobs())
    print(count, 'checked of', len(list(jobs())))
    if opts.complete and count != len(list(jobs())):
        raise ValueError('Incomplete training grid')


if __name__ == '__main__':
    main()
