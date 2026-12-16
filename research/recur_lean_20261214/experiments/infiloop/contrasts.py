"""Create or verify the solution-free sensitivity and restart tables."""
import argparse
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
MODES = [('full', 24, 72), ('last', 24, 72), ('decay', 24, 72), ('fp32', 8, 72), ('extended', 8, 960)]


def data(path):
    return json.loads(path.read_text())


def write(name, rows):
    with (BASE / name).open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def read(name):
    with (BASE / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def export(folder):
    trajectories = []
    for mode, count, length in MODES:
        key = 'full' if mode == 'extended' else mode
        for i in range(0, count, 8):
            result = data(folder / f'{key}_{i:02d}.json')
            assert result['mode'] == key and result['batch'] == list(range(i, i + 8))
            assert result['cycle'] >= length
            for rank, row in zip(result['batch'], result['rows'], strict=True):
                trajectories.append(dict(mode=mode, rank=rank, cycles=length,
                    exact=''.join(str(x[0]) for x in row[:length]),
                    legal=''.join(str(x[1]) for x in row[:length])))
    attempts = []
    for i, r in enumerate(data(folder / 'adaptive.json'), 1):
        for rank, a in zip(r['batch'], r['rows'], strict=True):
            attempts.append(dict(schedule=i, rank=rank, **r['depth'], exact=a[0], legal=a[1]))
    write('trajectories.csv', trajectories)
    write('attempts.csv', attempts)


def verify():
    metrics = data(BASE / 'observed.json')
    refs = read('boards.csv')
    assert len(refs) == 96
    curves = {}
    for row in read('trajectories.csv'):
        key = row['mode'], int(row['rank'])
        assert key not in curves
        exact, legal = row['exact'], row['legal']
        assert len(exact) == len(legal) == int(row['cycles'])
        assert set(exact+legal) <= set('01') and all(a <= b for a, b in zip(exact, legal))
        curves[key] = exact, legal
    assert len(curves) == sum(n for _,n,_ in MODES)
    for mode, count, length in MODES:
        for rank in range(count):
            ex, valid = curves[mode, rank]
            assert len(ex) == length
            if mode in ('full', 'extended'):
                assert ex[:72] == refs[rank]['exact'] and valid[:72] == refs[rank]['legal']
        for d in (18, 36, 72):
            k = sum(curves[mode, i][0][d-1] == '1' for i in range(count))
            if mode in ('last', 'decay', 'fp32'):
                s = metrics['modes'][mode]['steps'][str(d)]['exact']
                assert s['n'] == count and s['k'] == k
                pair = metrics['comparisons'][mode][str(d)]
                cells = [(curves['full', i][0][d-1], curves[mode, i][0][d-1]) for i in range(count)]
                assert pair['lost'] == cells.count(('1', '0')) and pair['gained'] == cells.count(('0', '1'))
    long = metrics['extended']
    assert long['last_complete'] == 960
    for d, r in long['observations'].items():
        assert r['n'] == 8 and r['k'] == sum(curves['extended', i][0][int(d)-1] == '1' for i in range(8))
    assert long['ever_unsolved_after72'] == sum(
        x[71] == '1' and '0' in x[72:] for x, _ in (curves['extended', i] for i in range(8)))
    live = list(range(8))
    attempts = read('attempts.csv')
    counts = [0]*8
    layers = [0]*8
    exact = [0]*8
    restarts = metrics['restarts']
    assert set(int(x['schedule']) for x in attempts) == set(range(1, restarts['active_settings']+1))
    for i in range(1, restarts['active_settings'] + 1):
        batch = [r for r in attempts if int(r['schedule']) == i]
        assert [int(r['rank']) for r in batch] == live
        active = []
        assert len({(r['h_cycles'], r['l_cycles'], r['segments']) for r in batch}) == 1
        for row in batch:
            k = int(row['rank'])
            h, l, s = [int(row[t]) for t in ('h_cycles', 'l_cycles', 'segments')]
            assert min(h, l, s) >= 1 and 0 <= int(row['exact']) <= int(row['legal']) <= 1
            layers[k] += 2*h*(l+1)*s
            counts[k] += 1
            exact[k] = int(row['exact'])
            if row['legal'] == '0':
                active.append(k)
        live = active
    assert counts == restarts['attempts'] and layers == restarts['layers']
    assert sum(layers) == restarts['total_layers'] and sum(exact) == restarts['exact']['k']
    assert live == restarts['unresolved'] and 8-len(live) == restarts['accepted']['k']
    print('Verified', len(curves), 'trajectories and', len(attempts), 'restart attempts.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--export', type=Path, help='Directory with raw probe output from all six modes')
    args = ap.parse_args()
    if args.export:
        export(args.export)
    verify()
