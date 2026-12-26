"""Recompute the two-window results from the retained evaluation records. Python 3.11+."""
import argparse
import csv
import hashlib
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

SEEDS = (17, 29, 43, 61)
ARMS = ('last', 'mix', 'write', 'value', 'inject', 'full', 'no_inject', 'moe',
        'untied', 'wide', 'sleep_moe', 'sleep', 'depth3', 'sleep4', 'once')
EXTRA = {'last', 'mix', 'full', 'moe', 'sleep', 'sleep_moe', 'sleep4', 'depth3'}
CACHE = ('sleep', 'sleep4', 'sleep_moe')
MODES = ('oracle', 'dense', 'final4', 'residual4', 'sparse', 'columns', 'combined')
TASKS = ('pairs', 'chars')
HERE = Path(__file__).resolve().parent
CONTRASTS = [
    ('allocation', 'sleep', 'depth3'), ('allocation', 'sleep4', 'depth3'),
    ('allocation', 'sleep4', 'sleep'), ('memory', 'sleep', 'full'),
    ('memory', 'sleep_moe', 'moe'), ('memory', 'sleep4', 'once'),
    ('experts', 'moe', 'full'), ('experts', 'moe', 'wide'),
    ('experts', 'sleep_moe', 'sleep'), ('attention', 'untied', 'moe'),
    ('injection', 'full', 'no_inject'), ('additional passes', 'full', 'once'),
    ('additional passes', 'depth3', 'full'),
    *[('component', y, x) for x, y in zip(ARMS[:5], ARMS[1:6])]
]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(p):
    obj = json.loads(p.read_text(encoding='utf-8'))
    json.dumps(obj, allow_nan=False)
    return obj


def export(folder, name, rows):
    assert rows
    fields = list(rows[0])
    assert all(list(row) == fields for row in rows)
    with (folder / (name + '.csv')).open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def stats(xs):
    xs = list(xs)
    assert len(xs) == 4 and all(math.isfinite(x) for x in xs)
    return dict(zip(('s17', 's29', 's43', 's61'), xs)) | dict(
        mean=mean(xs), minimum=min(xs), maximum=max(xs),
        better=sum(x > 0 for x in xs), tied=xs.count(0), worse=sum(x < 0 for x in xs))


def source(run, name, task, seed, record):
    cfg = record['design']
    assert (cfg['task'], cfg['design'], cfg['seed']) == (task, name, seed)
    assert (cfg['d'], cfg['b'], cfg['steps']) == (48, 16, 1536 if task == 'pairs' else 1024)
    assert cfg['files'] == {a: digest(HERE / a) for a in ('blocks.py', 'tasks.py', 'run.py')}
    assert len(record['checkpoint']) == len(record['train_stream']) == 64
    weights = run.parent / 'weights' / (run.stem + '.pt')
    if weights.exists():
        assert digest(weights) == record['checkpoint']
    assert record['test']['n'] == (2048 if task == 'pairs' else 871)
    assert record['dev']['n'] == 512
    assert set(record['extra_lengths']) == ({'4', '12'} if task == 'pairs' else set())
    assert set(record['extra_depths']) == ({'4', '8'} if name in EXTRA else set())
    assert record['account']['applications'] == 2 * cfg['config']['a'] + cfg['config']['s']


def analyze(root, output, partial=False):
    output.mkdir(exist_ok=True, parents=True)
    streams = defaultdict(set)
    scores, tests, metadata, caches = {}, [], [], []
    bytes_seen = {}
    raw = {}
    for seed, task, name in itertools.product(SEEDS, TASKS, ARMS):
        path = root / f'{task}-{seed}-{name}.json'
        if partial and not path.is_file():
            continue
        run = load(path)
        raw[seed, task, name] = path, run
        source(path, name, task, seed, run)
        streams[task, seed].add(run['train_stream'])
        assert len(streams[task, seed]) == 1
        bytes_seen[path.relative_to(root).as_posix()] = digest(path)
        cfg = run['design']['config']
        who = dict(task=task, seed=seed, arm=name)
        metadata.append(dict(**who, **cfg, **run['account'],
                             **{k: run[k] for k in ('train_stream', 'checkpoint', 'train_cpu', 'train_wall',
                                                    'grad_peak', 'grad_mean', 'clipped')}))
        cases = {'dev': run['dev'], 'test': run['test']}
        for panel in ('lengths', 'depths'):
            cases.update({panel + k: v for k, v in run['extra_' + panel].items()})
        for panel, values in cases.items():
            scores[task, seed, name, panel] = values
            loads = values['loads']
            assert not loads or len(loads) == 4 and abs(sum(loads) - 1) < 1e-5
            assert 0 <= values['acc'] <= 1 and values['loss'] >= 0
            tests.append(dict(**who, panel=panel,
                              **{k: v for k, v in sorted(values.items()) if k != 'loads'},
                              **{f'expert_{i}': loads[i] if loads else '' for i in range(4)}))
    assert len({next(iter(x)) for x in streams.values()}) == len(streams)
    differences = []
    for task in TASKS:
        metrics = ('acc', 'full_acc', 'loss') if task == 'pairs' else ('loss', 'first_loss', 'acc')
        panels = ['test', 'lengths4', 'lengths12'] if task == 'pairs' else ['test']
        for metric, panel in itertools.product(metrics, panels):
            def read(s, a, p=panel):
                return scores[task, s, a, p][metric] * (-1 if 'loss' in metric else 1)
            def row(kind, label, changes):
                differences.append(dict(task=task, metric=metric, panel=panel,
                                        comparison=kind, intervention=label, **stats(changes)))
            for kind, a, b in CONTRASTS:
                if partial and not all((task, s, x, panel) in scores for s in SEEDS for x in (a, b)):
                    continue
                row(kind, f'{a} vs {b}', [read(s, a) - read(s, b) for s in SEEDS])
            arms = ('sleep_moe', 'moe', 'sleep', 'full')
            if all((task, s, x, panel) in scores for s in SEEDS for x in arms):
                row('exploratory interaction', 'sleep gain with experts minus sleep gain with dense MLP',
                    [(read(s, arms[0])-read(s, arms[1]))-(read(s, arms[2])-read(s, arms[3])) for s in SEEDS])
            if panel == 'test':
                for a, d in itertools.product(sorted(EXTRA), (4, 8)):
                    if partial and not all((task, s, a, panel) in scores for s in SEEDS):
                        continue
                    row('extra depth', f'{a} at {d} vs trained depth', [
                        read(s, a, 'depths'+str(d)) - read(s, a) for s in SEEDS])
    for s, name, (task, n) in itertools.product(SEEDS, CACHE, [('chars', 8), ('pairs', 8), ('pairs', 12)]):
        path = root / 'cache' / f'{task}-{s}-{name}-{n}.json'
        if partial and not path.is_file():
            continue
        run_path, train = raw[s, task, name]
        cached = load(path)
        bytes_seen[path.relative_to(root).as_posix()] = digest(path)
        assert cached['context'] == dict(seed=s, task=task, name=name, pairs=n if task == 'pairs' else None,
            code=digest(HERE / 'flash.py'), weights=train['checkpoint'], results=digest(run_path),
            framework=train['design']['version'])
        a = cached['metrics']
        assert set(a) == set(MODES)
        ref = a['oracle']
        assert a['dense']['max_abs'] == 0 and a['dense']['changed'] == 0
        trained = train['extra_lengths']['12'] if n == 12 else train['test']
        assert abs(ref['acc'] - trained['acc']) < 1e-6
        assert math.isclose(ref['nll'], trained['loss'], rel_tol=2e-5, abs_tol=1e-6), path
        for mode in MODES:
            v = a[mode]
            assert v['total'] == cached['sequences'] * (n if task == 'pairs' else 32)
            assert v['bytes'] == v['indices'] + v['scales'] + v['values']
            assert math.isclose(v['nll'] - ref['nll'], v['nll_change'], abs_tol=1e-12)
            assert v['cpu'] > 0 and math.isclose(v['hits']/v['total'], v['acc'])
            caches.append(dict(task=task, seed=s, arm=name, pairs=n if task == 'pairs' else '', mode=mode,
                **dict(sorted(v.items())), cache_ratio=v['bytes']/ref['bytes'],
                accuracy_gain=v['acc']-ref['acc'], exact_gain=v['exact']-ref['exact']))
    if not partial:
        assert len(raw) == 120 and len(tests) == 488
        assert len(caches) == 252 and len(bytes_seen) == 156
        assert len(differences) == 12 * (len(CONTRASTS)+1) + 6 * 16
    for name, table in [('runs', metadata), ('scores', tests), ('paired', differences), ('cache', caches)]:
        if table:
            export(output, name, table)
    (output / 'evidence.sha256').write_text(''.join(v+'  '+k+'\n' for k,v in sorted(bytes_seen.items())))
    print('Training records', len(raw), 'evaluations', len(tests), 'paired rows', len(differences),
          'cache conditions', len(caches), 'partial', partial)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', type=Path, default=HERE/'out')
    ap.add_argument('--output', type=Path, default=HERE/'tables')
    ap.add_argument('--partial', action='store_true', help='Check an unfinished set without producing final totals')
    args = ap.parse_args()
    analyze(args.input, args.output, args.partial)
