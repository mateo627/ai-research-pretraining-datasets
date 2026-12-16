"""Check causality, the duplication identity and finite gradients on training batches."""
import argparse
import itertools
import time
import torch
import numpy as np
from sequences import TASKS, Stream, SPECS, MOVES, prefix_id, state_targets, heldout
from looped import Looped, ARMS
from torch.nn import functional as F


def tests(path, profile):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    moves = np.array(list(itertools.product(range(4), repeat=6)))
    labels = state_targets('s4', moves)
    for seq, states in zip(moves, labels):
        items = list(range(4))
        for move, wanted in zip(seq, states):
            items = [items[i] for i in MOVES[move]]
            assert tuple(items) == list(itertools.permutations(range(4)))[wanted]
    assert len(set(labels[:, -1])) == 24
    assert np.array_equal(state_targets('c5', moves)[-1], [4, 3, 2, 1, 0, 4])
    _, forbidden = heldout()
    assert len(forbidden) == 3072
    print('Exhaustive six-move S4 products checked', len(labels))
    for task in TASKS:
        seq = Stream(task, 11, path)
        if task != 'char':
            for _ in range(128):
                assert forbidden.isdisjoint(prefix_id(seq.batch()[0][:, 1:]))
        inputs, targets = map(torch.from_numpy, seq.batch())
        ref = None
        probe = inputs[:4].clone()
        for arm in ARMS:
            torch.manual_seed(771)
            net = Looped(SPECS[task], arm)
            count = sum(p.numel() for p in net.parameters())
            x = probe
            with torch.no_grad():
                one = net(x, 1)
                if ref is None:
                    ref = one.clone()
                delta = (one - ref).abs().max().item()
                if arm != 'duplicate':
                    torch.testing.assert_close(one, ref, atol=2e-6, rtol=2e-5)
                else:
                    assert delta > 1.e-5
                y = net(x, 5)
                z = net(x[:, :9], 5)
                torch.testing.assert_close(y[:, :9], z, atol=4e-6, rtol=2e-5)
            op = torch.optim.AdamW(net.parameters(), lr=.002)
            t = time.process_time()
            for j in range(profile):
                inputs, targets = map(torch.from_numpy, seq.batch())
                pred = net(inputs, 4-j%4)[:, -targets.shape[1]:]
                loss = F.cross_entropy(pred.flatten(0, 1), targets.flatten())
                op.zero_grad(set_to_none=True)
                loss.backward()
                if not j:
                    assert all(p.grad is not None and p.grad.isfinite().all() for p in net.parameters())
                torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0, error_if_nonfinite=True)
                op.step()
            print(task, arm, count, 'first Δ', '%.3g' % delta, 'ms/step',
                  round((time.process_time()-t)*1000/profile, 2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--text', required=True)
    parser.add_argument('--profile', type=int, default=8)
    args = parser.parse_args()
    tests(args.text, args.profile)
