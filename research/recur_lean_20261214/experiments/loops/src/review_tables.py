"""Check the published loop experiment from its CSV tables, without PyTorch or model weights."""
import argparse
import csv
import hashlib
import itertools
import json
import math
from collections import Counter
from pathlib import Path
from statistics import fmean, stdev

HERE = Path(__file__).resolve().parent
SEEDS = (17, 29, 43, 61, 79, 101, 127, 149)
ARMS = ('plain', 'carry', 'anchor', 'frozen', 'dual', 'duplicate')
TASKS = ('char', 's4', 'c5')
DEPTHS = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 64)
TRACK = (4, 8, 12, 16, 24, 32, 48, 64)
METRICS = ('accuracy','nll','confidence','brier','movement','agree_vs4','gain_vs4','loss_vs4')
PARAMS = {'char': 94656, 'c5': 86976, 's4': 88192}
STEPS = {'char': 12000, 'c5': 20000, 's4': 40000}


def read(folder, key):
    with (folder / (key + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def check_number(a, b):
    if not math.isclose(float(a), float(b), rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError((a, b))


def index(rows, columns):
    out = {}
    for r in rows:
        k = tuple(r[c] if c in ('task', 'arm') else int(r[c]) for c in columns.split())
        if k in out:
            raise ValueError(('repeated row', k))
        out[k] = r
    return out


def outcomes(row, ref):
    n = int(row['n'])
    right = int(row['correct'])
    previous = int(ref['correct'])
    gained, lost = int(row['gain_vs4']), int(row['loss_vs4'])
    assert int(ref['n']) == n and 0 <= lost <= previous and 0 <= gained <= n-previous
    assert right == previous + gained - lost
    check_number(right/n, row['accuracy'])
    assert all(math.isfinite(float(row[k])) for k in METRICS)
    assert 0 <= float(row['agree_vs4']) <= 1 and 0 <= float(row['confidence']) <= 1
    assert -1e-12 <= float(row['brier']) <= 2 + 1e-12
    assert float(row['nll']) >= 0 and float(row['movement']) >= 0


def sign_test(values):
    ends = abs(sum(values))
    extreme = 0
    for subset in range(256):
        alt = sum((-v if subset & (1 << i) else v) for i, v in enumerate(values))
        extreme += abs(alt) >= ends - 1e-14
    return extreme / 256


def validate(folder):
    if not __debug__:
        raise RuntimeError('Run without -O for validation')
    report = json.loads((folder / 'summary.json').read_text())
    for path, field in [('resume_loops.py', 'resume_driver'), ('score_loops.py', 'scorer'),
                        ('analyze_loops.py', 'analysis')]:
        assert hashlib.sha256((HERE/path).read_bytes()).hexdigest() == report[field+'_sha256']
    frozen = b''.join((HERE/path).read_bytes() for path in ('fit_loops.py', 'looped.py', 'sequences.py'))
    assert hashlib.sha256(frozen).hexdigest() == report['training_code_sha256']
    runs = index(read(folder, 'runs'), 'task arm seed')
    assert set(runs) == set(itertools.product(TASKS, ARMS, SEEDS))
    assert report['runs'] == len(runs) == 144
    assert Counter(r['driver'] for r in runs.values()) == report['drivers']
    assert report['restarts'] == sum(int(r['restarts']) for r in runs.values())
    assert len({r['model_sha256'] for r in runs.values()}) == 144
    streams = {}
    for (t, a, s), r in runs.items():
        assert r['status'] == 'scored' and int(r['steps']) == STEPS[t]
        assert int(r['params']) == PARAMS[t] - 4096 * (a == 'plain')
        assert r['stream_sha256'] == streams.setdefault((t, s), r['stream_sha256'])
        assert int(r['restarts']) == len(r['restart_updates'].split())
        for name in ('stream_sha256', 'model_sha256', 'train_log_sha256', 'score_sha256'):
            assert len(r[name]) == 64 and len(bytes.fromhex(r[name])) == 32
    assert len(streams) == len(set(streams.values())) == report['streams'] == 24
    for key, name in [('train_cpu', 'cpu_training'), ('test_cpu', 'cpu_scoring'),
                      ('train_elapsed', 'summed_training_wall'), ('test_elapsed', 'summed_scoring_wall')]:
        check_number(sum(float(r[key]) for r in runs.values()) / 3600, report[name+'_hours'])

    fixed = index(read(folder, 'fixed'), 'task arm seed length depth')
    means = index(read(folder, 'means'), 'task arm length depth')
    assert len(fixed) == report['fixed_rows'] == 8976 and len(means) == 1122
    for t, a, depth in itertools.product(TASKS, ARMS, DEPTHS):
        for length in ([96] if t == 'char' else TRACK):
            rows = [fixed[t,a,s,length,depth] for s in SEEDS]
            pooled = means[t,a,length,depth]
            assert int(pooled['n_per_seed']) == (55680 if t == 'char' else 2048)
            assert int(pooled['seeds']) == 8
            for row, seed in zip(rows, SEEDS):
                assert row['n'] == pooled['n_per_seed']
                outcomes(row, fixed[t,a,seed,length,4])
                if depth == 4:
                    assert float(row['agree_vs4']) == 1 and row['gain_vs4'] == row['loss_vs4'] == '0'
            for c in METRICS:
                check_number(pooled[c], fmean(float(r[c]) for r in rows))

    dev = index(read(folder,'development'), 'task arm seed candidate')
    test = index(read(folder,'stopping'), 'task arm seed length')
    assert len(test) == report['policy_rows'] == 768 and len(dev) == 1152
    for t, a, s in itertools.product(('c5', 's4'), ARMS, SEEDS):
        choices = [dev[t,a,s,i] for i in range(12)]
        feasible = [r for r in choices if float(r['mean_depth']) <= 4]
        top = min(feasible, key=lambda r: (-int(r['correct']), float(r['mean_depth']),
                                           r['mode'] != 'fixed', int(r['candidate'])))
        assert [r for r in choices if r['selected'] == 'True'] == [top]
        assert all(int(r['n']) == 1024 and 0 <= int(r['correct']) <= 1024 for r in choices)
        for length in TRACK:
            row = test[t,a,s,length]
            assert row['mode'] == top['mode'] and row['value'] == top['value']
            check_number(row['dev_acc16'], int(top['correct'])/1024)
            check_number(row['dev_depth16'], top['mean_depth'])
            counts = [int(row[f'stop_{i}']) for i in range(1,9)]
            assert min(counts) >= 0 and sum(counts) == 2048
            check_number(row['test_mean_depth'], sum(i*c for i,c in enumerate(counts,1))/2048)
            assert (float(row['test_mean_depth']) > 4) == (row['overrun'] == 'True')
            outcomes(row, fixed[t,a,s,length,4])
            if row['mode'] == 'fixed':
                depth = int(row['value'])
                assert counts[depth-1] == 2048
                for c in METRICS:
                    check_number(row[c], fixed[t,a,s,length,depth][c])
            else:
                assert row['mode'] == 'adaptive' and counts[0] == 0

    contrasts = read(folder, 'contrasts')
    assert len(contrasts) == 36
    targets = {r['task']: r for r in report['primary']}
    assert set(targets) == set(TASKS) and len(report['primary']) == 3
    visited = set()
    for r in contrasts:
        t, a, b = r['task'], r['variant'], r['control']
        d, c = int(r['depth']), int(r['base_depth'])
        k = t, a, d, b, c
        assert k not in visited
        visited.add(k)
        if t == 'char':
            length, metric, scale = 96, 'nll', -1
        else:
            length, metric, scale = 16, 'accuracy', 100
        assert r['outcome'] == metric
        va = [float(fixed[t,a,s,length,d][metric]) for s in SEEDS]
        vb = [float(fixed[t,b,s,length,c][metric]) for s in SEEDS]
        diff = [scale*(u-v) for u,v in zip(va, vb)]
        check_number(r['variant_mean'], fmean(va))
        check_number(r['base_mean'], fmean(vb))
        assert sum(x > 0 for x in diff) == int(r['positive_seeds'])
        for seed, value in zip(SEEDS, diff):
            check_number(r[f'seed_{seed}'], value)
        radius = 2.3646242510102993*stdev(diff)/math.sqrt(8)
        check_number(r['improvement'], fmean(diff))
        check_number(r['low95'], fmean(diff) - radius)
        check_number(r['high95'], fmean(diff) + radius)
        if a == b == 'dual' and d == 16 and c == 4:
            assert r['primary'] == 'True'
            p = sign_test(diff)
            check_number(r['exact_p'], p)
            check_number(r['bonferroni_p'], min(1, 3*p))
            assert all(str(value) == r[name] for name,value in targets[t].items())
        else:
            assert r['primary'] == 'False' and r['exact_p'] == r['bonferroni_p'] == ''
    planned = {(t,a,16,a,4) for t,a in itertools.product(TASKS, ARMS)}
    planned.update((t,a,d,b,d) for t,d in itertools.product(TASKS, (4,16))
                   for a,b in [('anchor','carry'), ('dual','frozen'), ('dual','duplicate')])
    assert visited == planned
    print('Verified 144 model records, 8,976 fixed scores, 36 paired contrasts and 768 held-out policy scores.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path, default=HERE.parent / 'results')
    validate(parser.parse_args().folder)
