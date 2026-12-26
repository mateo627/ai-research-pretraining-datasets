"""Pair frozen development choices and test scores. Standard library, no training dependencies."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import statistics
from collections import Counter
from pathlib import Path

TASKS = ('char', 'c5', 's4')
ARMS = ('plain', 'carry', 'anchor', 'frozen', 'dual', 'duplicate')
SEEDS = (17, 29, 43, 61, 79, 101, 127, 149)
STEPS = dict(char=12000, c5=20000, s4=40000)
DEPTHS = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 64)
LENGTHS = (4, 8, 12, 16, 24, 32, 48, 64)
HERE = Path(__file__).resolve().parent
METRICS = ('accuracy', 'nll', 'confidence', 'brier', 'movement', 'agree_vs4', 'gain_vs4', 'loss_vs4')
mean = statistics.fmean


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(value, reason):
    if not value:
        raise ValueError(str(reason))


def bounds(numbers):
    # Student t critical value for 95% and seven degrees of freedom, descriptive across seeds.
    require(len(numbers) == 8, 'Expected eight matched seeds')
    mid = mean(numbers)
    radius = statistics.stdev(numbers) * 2.3646242510102993 / math.sqrt(8)
    return mid, mid - radius, mid + radius


def sign_probability(diffs):
    observed = abs(math.fsum(diffs))
    extreme = sum(abs(math.fsum(s * d for s, d in zip(mask, diffs))) >= observed - 1e-14
                  for mask in itertools.product((-1, 1), repeat=len(diffs)))
    return extreme / 2 ** len(diffs)


def verify_record(r, ref):
    require(r['n'] == ref['n'], 'count changed')
    require(r['correct'] == ref['correct'] + r['gain_vs4'] - r['loss_vs4'], r)
    require(abs(r['correct'] / r['n'] - r['accuracy']) < 1e-12, 'accuracy')
    require(0 <= r['gain_vs4'] <= r['n'] - ref['correct'], 'gains')
    require(0 <= r['loss_vs4'] <= ref['correct'], 'losses')
    require(0 <= r['confidence'] <= 1 and 0 <= r['agree_vs4'] <= 1, 'out of bounds')
    require(all(math.isfinite(r[k]) and r[k] >= (-1e-12 if k == 'brier' else 0) for k in METRICS), r)
    require(r['brier'] <= 2 + 1e-12, 'Brier score')
    require((1 - r['agree_vs4']) * r['n'] + 1e-9 >= r['gain_vs4'] + r['loss_vs4'], 'class changes')


def dev_choice(s):
    items = s['development']
    require(len(items) == 12 and all(x['length'] == 16 and x['n'] == 1024 for x in items), 'dev grid')
    grid = [('fixed', d) for d in range(1, 5)]
    grid.extend(('adaptive', t) for t in (0., .5, .6, .7, .8, .9, .95, .99))
    require([(x['mode'], x['value']) for x in items] == grid, 'full candidate set')
    for x in items:
        verify_record(x, items[3])
        verify_distribution(x)
    selected = min((j for j, r in enumerate(items) if r['mean_depth'] <= 4),
                   key=lambda i: (-items[i]['correct'], items[i]['mean_depth'],
                                  items[i]['mode'] != 'fixed', i))
    require(selected == s['chosen'], 'development choice changed')
    return items[selected]


def verify_distribution(row):
    hist = {int(k): v for k, v in row['distribution'].items()}
    allowed = {row['value']} if row['mode'] == 'fixed' else set(range(2, 9))
    require(set(hist) <= allowed and all(isinstance(b, int) and b > 0 for b in hist.values()), 'stop depths')
    require(sum(hist.values()) == row['n'], 'stop counts')
    steps = sum(h*v for h, v in hist.items())
    require(abs(row['mean_depth'] - steps/row['n']) < 1e-12, 'stop mean')


def write(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def audit(models, scores, output):
    train_code = hashlib.sha256(b''.join((HERE/f).read_bytes() for f in
                              ('fit_loops.py', 'looped.py', 'sequences.py'))).hexdigest()
    score_code = digest(HERE/'score_loops.py')
    resume_code = digest(HERE/'resume_loops.py')
    output.mkdir(parents=True, exist_ok=True)
    runs, streams, fixed, policies = [], {}, {}, {}
    development = []
    divergence = []
    missing = []
    args = list(itertools.product(TASKS, ARMS, SEEDS))
    for task, arm, seed in args:
        k = (task, arm, seed)
        name = f'{task}-{arm}-{seed:03}'
        fp = models/(name+'.json')
        sf = scores/(name+'.json')
        if not (fp.is_file() and sf.is_file()):
            missing.append(name)
            continue
        m, s = map(lambda f: json.loads(f.read_text()), (fp, sf))
        require((m['task'],m['arm'],m['seed']) == k == (s['task'],s['arm'],s['seed']), k)
        require(m['training_code'] == s['training_code'] == train_code and s['scorer'] == score_code, k)
        require(m['model'] == digest(fp.with_suffix('.npz')) == s['model'], k)
        require(s['stream'] == m['stream'] == streams.setdefault((task,seed),m['stream']), k)
        require(m['steps'] == STEPS[task] and m['counts'] == {str(i): m['steps']//4 for i in range(1,5)}, k)
        resumed = m.get('resumes', [])
        restartable = 'resume_driver' in m
        require(restartable == ('resumes' in m), k)
        if restartable:
            require(m['resume_driver'] == resume_code, k)
            require(resumed == sorted(resumed) and all(isinstance(i, int) and 0 < i < m['steps'] for i in resumed), k)
        require(m['positions'] == m['steps'] * (1536 if task == 'char' else 1024), k)
        runs.append(dict(task=task, arm=arm, seed=seed, params=m['parameters'], status=s['status'],
                         positions=m['positions'], steps=m['steps'], clipped=m['clip_count'], filtered=m['filtered'],
                         driver='resume_loops.py' if restartable else 'fit_loops.py',
                         restarts=len(resumed), restart_updates=' '.join(map(str, resumed)),
                         train_cpu=m['cpu_s'], train_elapsed=m['elapsed_s'], test_cpu=s['cpu'], test_elapsed=s['elapsed'],
                         model_sha256=m['model'], stream_sha256=m['stream'], score_sha256=digest(sf),
                         train_log_sha256=digest(fp), start=m['begin'], finish=m['end']))
        if s['status'] != 'scored':
            divergence.append((name, s.get('error','unknown')))
            continue
        lengths = [96] if task == 'char' else LENGTHS
        recorded_depths = set(DEPTHS) if task == 'char' else set(DEPTHS) | {5, 7}
        require(len(s['fixed']) == len(lengths) * len(recorded_depths), k)
        for row in s['fixed']:
            idx = (*k, row['length'], row['depth'])
            require(row['length'] in lengths and row['depth'] in recorded_depths and idx not in fixed, idx)
            fixed[idx] = row
        for l in lengths:
            base = fixed[(*k,l,4)]
            require(base['agree_vs4'] == 1 and base['gain_vs4'] == base['loss_vs4'] == 0, k)
            for depth in recorded_depths:
                rec = fixed[(*k,l,depth)]
                verify_record(rec, base)
                require(rec['n'] == (55680 if task == 'char' else 2048), k)
        if task == 'char':
            continue
        chosen = dev_choice(s)
        for ix, row in enumerate(s['development']):
            development.append(dict(task=task, arm=arm, seed=seed, candidate=ix, mode=row['mode'],
                                    value=row['value'], n=row['n'], correct=row['correct'],
                                    mean_depth=row['mean_depth'], selected=ix == s['chosen']))
        for row in s['policy']:
            l = row['length']
            require(row['mode'] == chosen['mode'] and row['value'] == chosen['value'], k)
            require(l in lengths and (*k,l) not in policies, k)
            verify_distribution(row)
            verify_record(row, fixed[(*k,l,4)])
            policies[(*k,l)] = dict(task=task, arm=arm, seed=seed, length=l, mode=row['mode'], value=row['value'],
                                     dev_acc16=chosen['accuracy'], dev_depth16=chosen['mean_depth'],
                                     test_mean_depth=row['mean_depth'], overrun=row['mean_depth']>4.,
                                     **{f'stop_{i}':row['distribution'].get(str(i),0) for i in range(1,9)},
                                     n=row['n'], correct=row['correct'], **{v:row[v] for v in METRICS})
    print(len(runs), 'runs checked.', len(missing), 'missing.', len(divergence), 'diverged.')
    if divergence:
        (output/'divergences.json').write_text(json.dumps(divergence,indent=2)+'\n')
    if missing or divergence:
        raise ValueError('Full matched analysis requires a complete finite grid')
    require(len(streams) == 24 and len(set(streams.values())) == 24, 'streams')
    require(len(policies) == 768, 'stopping policies')
    require(len(development) == 1152, 'development grid')
    write(output/'runs.csv', runs)
    write(output/'stopping.csv', list(policies.values()))
    write(output/'development.csv', development)
    values = [dict(task=t,arm=a,seed=s,length=l,depth=d,n=r['n'],correct=r['correct'],
                   **{metric:r[metric] for metric in METRICS})
              for (t,a,s,l,d),r in fixed.items() if d in DEPTHS]
    require(len(values) == 8*6*11*17, 'fixed size')
    write(output/'fixed.csv', values)
    summaries, comparisons = [], []
    for t in TASKS:
        main_length = 96 if t == 'char' else 16
        metric = 'nll' if t == 'char' else 'accuracy'
        orient = -1 if t == 'char' else 100
        for a in ARMS:
            for l in ([96] if t == 'char' else LENGTHS):
                for depth in DEPTHS:
                    rows = [fixed[t,a,s,l,depth] for s in SEEDS]
                    summaries.append(dict(task=t,arm=a,length=l,depth=depth,seeds=len(rows),
                                          n_per_seed=rows[0]['n'],**{metric:mean(r[metric] for r in rows) for metric in METRICS}))
        probes = [('dual',16,'dual',4)] + [(a,16,a,4) for a in ARMS if a!='dual']
        probes += [(a,d,b,d) for a,b in [('anchor','carry'),('dual','frozen'),('dual','duplicate')] for d in (4,16)]
        for a,d,b,e in probes:
            av = [fixed[t,a,s,main_length,d][metric] for s in SEEDS]
            bv = [fixed[t,b,s,main_length,e][metric] for s in SEEDS]
            change = [(x-y)*orient for x,y in zip(av,bv)]
            delta, lower, upper = bounds(change)
            main = (a,d,b,e) == ('dual',16,'dual',4)
            p = sign_probability(change) if main else None
            comparisons.append(dict(task=t, outcome=metric, variant=a,depth=d,control=b,base_depth=e,
                                    variant_mean=mean(av),base_mean=mean(bv),improvement=delta,low95=lower,
                                    high95=upper,positive_seeds=sum(x>0 for x in change),primary=main,
                                    exact_p=p,bonferroni_p=min(1.,3*p) if main else None,
                                    **{f'seed_{seed}':x for seed,x in zip(SEEDS,change)}))
    write(output/'means.csv', summaries)
    write(output/'contrasts.csv', comparisons)
    report = dict(runs=len(runs),streams=len(streams),fixed_rows=len(values),policy_rows=len(policies),
                  cpu_training_hours=sum(r['train_cpu'] for r in runs)/3600,
                  cpu_scoring_hours=sum(r['test_cpu'] for r in runs)/3600,
                  summed_training_wall_hours=sum(r['train_elapsed'] for r in runs)/3600,
                  summed_scoring_wall_hours=sum(r['test_elapsed'] for r in runs)/3600,
                  training_code_sha256=train_code,scorer_sha256=score_code,resume_driver_sha256=resume_code,
                  drivers=dict(Counter(r['driver'] for r in runs)),restarts=sum(r['restarts'] for r in runs),
                  analysis_sha256=digest(Path(__file__)),
                  primary=[row for row in comparisons if row['primary']])
    (output/'summary.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    print(json.dumps(report['primary'],indent=1))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--models', type=Path, default=Path('work/loop'))
    p.add_argument('--scores', type=Path, default=Path('work/loop-scores'))
    p.add_argument('--output', type=Path, default=Path('results'))
    a = p.parse_args()
    audit(a.models,a.scores,a.output)
