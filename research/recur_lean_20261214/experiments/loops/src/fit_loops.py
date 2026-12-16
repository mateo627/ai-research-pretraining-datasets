"""Fit the fixed study grid on CPU. Run from the directory containing these modules."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import time
import torch
import numpy as np
from torch.nn import functional as F
from sequences import Stream, SPECS, TASKS
from looped import ARMS, Looped

STEPS = {'char': 12000, 's4': 40000, 'c5': 20000}
SEEDS = (17, 29, 43, 61, 79, 101, 127, 149)


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def dump(path, obj):
    tmp = path.with_suffix('.json.part')
    tmp.write_text(json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+'\n')
    tmp.replace(path)


def save_net(path, net):
    tmp = path.with_suffix('.part')
    with tmp.open('wb') as f:
        np.savez(f, **{k: v.detach().numpy() for k, v in net.state_dict().items()})
    tmp.replace(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def restore(path, net):
    with np.load(path, allow_pickle=False) as z:
        net.load_state_dict({k: torch.from_numpy(v) for k, v in z.items()}, strict=True)
    return net.eval()


def rate(i, n):
    warm = min(800, n//10)
    if i < warm:
        return .002 * (i+1)/warm
    return .0002 + .0009*(1 + math.cos(math.pi*(i-warm)/(n-1-warm)))


def train(args, task, arm, seed):
    short = f'{task}-{arm}-{seed:03}'
    dest = Path(args.out)
    dest.mkdir(parents=True, exist_ok=True)
    path, log = dest/(short+'.npz'), dest/(short+'.json')
    n = args.smoke or STEPS[task]
    code = hashlib.sha256(b''.join(Path(__file__).with_name(name).read_bytes()
                                 for name in ('fit_loops.py', 'looped.py', 'sequences.py'))).hexdigest()
    if log.exists():
        meta = json.loads(log.read_text())
        assert meta['steps'] == n and meta['training_code'] == code
        assert hashlib.sha256(path.read_bytes()).hexdigest() == meta['model']
        return
    t, c, begin = time.monotonic(), time.process_time(), utc()
    print(begin, short, 'start', flush=True)
    torch.manual_seed(seed)
    data = Stream(task, seed, args.text)
    net = Looped(SPECS[task], arm)
    optimizer = torch.optim.AdamW(net.parameters(), lr=.002, betas=(.9, .98), weight_decay=.01)
    rng = np.random.default_rng(seed+50400)
    depths = np.stack([rng.permutation([1, 2, 3, 4]) for _ in range(n//4)]).flatten()
    assert len(depths) == n and sum(depths) == n*2.5
    fingerprint = hashlib.sha256(depths.astype('i1').tobytes())
    running, recent, clipped = [], [], 0
    for i, d in enumerate(depths):
        x, y = data.batch()
        fingerprint.update(x.astype('u1').tobytes())
        optimizer.zero_grad(set_to_none=True)
        optimizer.param_groups[0]['lr'] = rate(i, n)
        p = net(torch.from_numpy(x), int(d))[:, -y.shape[1]:]
        loss = F.cross_entropy(p.flatten(0, 1), torch.from_numpy(y).flatten())
        loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
        clipped += int(norm.item() > 1.)
        optimizer.step()
        recent.append(loss.item())
        if (i+1) % 1000 == 0 or i+1 == n:
            running.append([i+1, round(float(np.mean(recent)), 7), round(time.process_time()-c, 2)])
            recent.clear()
            if (i+1) % 5000 == 0:
                print(utc(), short, i+1, '/', n, 'updates', flush=True)
    model_sha = save_net(path, net)
    with torch.no_grad():
        check = restore(path, Looped(SPECS[task], arm))
        assert torch.equal(net(torch.from_numpy(x), 4), check(torch.from_numpy(x), 4))
    result = dict(task=task, arm=arm, seed=seed, steps=n, model=model_sha, training_code=code,
                  parameters=sum(p.numel() for p in net.parameters()), stream=fingerprint.hexdigest(),
                  positions=int(n*SPECS[task].batch*SPECS[task].length), counts=dict(Counter(map(int, depths))),
                  filtered=data.rejections, clip_count=clipped, learning_curve=running,
                  begin=begin, end=utc(), cpu_s=round(time.process_time()-c, 3),
                  elapsed_s=round(time.monotonic()-t, 3), torch=str(torch.__version__), numpy=np.__version__)
    dump(log, result)
    print(utc(), short, 'done', result['cpu_s'], result['elapsed_s'], flush=True)


def jobs():
    for j, seed in enumerate(SEEDS):
        for i in range(len(ARMS)):
            for k in range(len(TASKS)):
                yield TASKS[(k+j) % len(TASKS)], ARMS[(i+j) % len(ARMS)], seed


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--text', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=1, help='Static partitions. This command runs one.')
    ap.add_argument('--index', type=int, default=0)
    ap.add_argument('--smoke', type=int, default=0, help='Check I/O with a short training run in a separate output directory')
    ap.add_argument('--first', type=int, default=0, help='Optional early test for the first N jobs')
    a = ap.parse_args()
    assert 0 <= a.index < a.workers
    if a.smoke:
        assert a.smoke >= 16 and a.smoke % 4 == 0
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    for idx, task_args in enumerate(jobs()):
        if a.first and idx >= a.first:
            break
        if idx % a.workers == a.index:
            train(a, *task_args)
