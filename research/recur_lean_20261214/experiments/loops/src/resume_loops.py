"""Restartable driver for the fixed grid in fit_loops.py. No changes to the updates or stream."""
import argparse
import json
from collections import Counter
from pathlib import Path
import hashlib
import time
import numpy as np
import torch
from torch.nn import functional as F
from fit_loops import (STEPS, SPECS, Looped, Stream, jobs, dump, rate, restore, save_net, utc)

HERE = Path(__file__).resolve()


def train(args, task, arm, seed):
    short = f'{task}-{arm}-{seed:03}'
    dest = Path(args.out)
    dest.mkdir(parents=True, exist_ok=True)
    path, log = dest/(short+'.npz'), dest/(short+'.json')
    n = args.smoke or STEPS[task]
    code = hashlib.sha256(b''.join(HERE.with_name(name).read_bytes()
                                 for name in ('fit_loops.py', 'looped.py', 'sequences.py'))).hexdigest()
    driver = hashlib.sha256(HERE.read_bytes()).hexdigest()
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
    partial = dest/(short+'.partial')
    initial = 0
    key = [short, n, code, driver, str(torch.__version__), str(np.__version__)]
    resumed = []
    if partial.exists():
        saved = torch.load(partial, map_location='cpu', weights_only=True)
        assert key == saved['key']
        initial = saved['step']
        assert 0 < initial < n
        for _ in range(initial):
            old_x, _ = data.batch()
            fingerprint.update(old_x.astype('u1').tobytes())
        assert fingerprint.hexdigest() == saved['stream'] and data.rejections == saved['filtered']
        net.load_state_dict(saved['net'], strict=True)
        optimizer.load_state_dict(saved['optimizer'])
        torch.set_rng_state(saved['rng'])
        running, recent, clipped = saved['running'], saved['recent'], saved['clipped']
        begin = saved['begin']
        c -= saved['cpu']
        t -= saved['elapsed']
        resumed = saved['resumed'] + [initial]
        print(utc(), short, 'verified prefix', initial, flush=True)
    for i in range(initial, n):
        d = depths[i]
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
        if (i+1) % args.every == 0 and i+1 < n:
            tmp = partial.with_suffix('.writing')
            torch.save(dict(key=key, step=i+1, net=net.state_dict(), optimizer=optimizer.state_dict(),
                            rng=torch.get_rng_state(), running=running, recent=recent, clipped=clipped,
                            filtered=data.rejections, stream=fingerprint.hexdigest(), begin=begin,
                            cpu=time.process_time()-c, elapsed=time.monotonic()-t, resumed=resumed), tmp)
            tmp.replace(partial)
            if args.stop_after == i+1:
                assert args.smoke
                return
    model_sha = save_net(path, net)
    with torch.no_grad():
        check = restore(path, Looped(SPECS[task], arm))
        assert torch.equal(net(torch.from_numpy(x), 4), check(torch.from_numpy(x), 4))
    result = dict(task=task, arm=arm, seed=seed, steps=n, model=model_sha, training_code=code,
                  resume_driver=driver, resumes=resumed,
                  parameters=sum(p.numel() for p in net.parameters()), stream=fingerprint.hexdigest(),
                  positions=int(n*SPECS[task].batch*SPECS[task].length), counts=dict(Counter(map(int, depths))),
                  filtered=data.rejections, clip_count=clipped, learning_curve=running,
                  begin=begin, end=utc(), cpu_s=round(time.process_time()-c, 3),
                  elapsed_s=round(time.monotonic()-t, 3), torch=str(torch.__version__), numpy=np.__version__)
    dump(log, result)
    partial.unlink(missing_ok=True)
    print(utc(), short, 'done', result['cpu_s'], result['elapsed_s'], flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--text', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--index', type=int, default=0)
    ap.add_argument('--smoke', type=int, default=0)
    ap.add_argument('--stop-after', type=int, default=0)
    ap.add_argument('--first', type=int, default=0)
    ap.add_argument('--every', type=int, default=500)
    a = ap.parse_args()
    assert 0 <= a.index < a.workers and a.every > 0
    if a.smoke:
        assert a.smoke >= 16 and a.smoke % 4 == 0
    assert not a.stop_after or a.smoke and a.stop_after % a.every == 0
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    for idx, task_args in enumerate(jobs()):
        if a.first and idx >= a.first:
            break
        if idx % a.workers == a.index:
            train(a, *task_args)
