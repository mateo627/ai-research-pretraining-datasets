"""Recheck the comparison using only the four original GitHub CSVs and aggregate tables.

No dependencies beyond Python 3.10+. Keep the files in the directory specified
as the sole argument. The check reads CSV fields as inert strings.
"""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
VERSION = {'unperturbed':'O', 'brokenmath-style_llm':'A', 'regex_perturbed':'B'}


def fingerprint(fp):
    h = hashlib.sha256()
    with fp.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()


def read(fp):
    with fp.open(encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


def key(v):
    return (v['problem_id'], v['node_id'], VERSION[v['type_of_perturbation']])


def assess(folder, table_dir=HERE):
    assert __debug__
    csv.field_size_limit(8388608)
    meta = json.loads((table_dir/'github.json').read_text())
    files = {k:folder/m['file'] for k,m in meta.items()}
    for k,p in files.items():
        assert p.stat().st_size == meta[k]['bytes'] and fingerprint(p)==meta[k]['sha256'],p
    truth = {}
    for t in ('A','B'):
        for v in read(files[t]):
            v.pop('')
            k = key(v)
            assert k[-1] in ('O',t) and truth.setdefault(k,v)==v
    assert len(truth)==40650
    pairs = {}
    for (p,n,v),q in truth.items():
        if v!='O':
            pairs[p,n,v] = q['step_content']!=truth[p,n,'O']['step_content']
    assert len(pairs)==25568 and sum(not x for x in pairs.values())==30
    results = defaultdict(dict)
    mismatch = Counter()
    for t in ('C','D'):
        for v in read(files[t]):
            p,n,r = key(v)
            a = truth[p,n,r]
            diff = [k for k in a if a[k]!=v[k]]
            model = v['autoformalizer_model']
            if diff:
                assert diff==['step_content']
                if t=='D':
                    assert a['step_content'].replace(chr(92),'')==v['step_content'].replace(chr(92),'')
                mismatch[t,model,r]+=1
            arm = results[t,model,r]
            assert (p,n) not in arm
            arm[p,n] = (v['proof_result'],not diff)
    assert sum(mismatch.values())==16168
    assert all(len(q)==12784 for q in results.values()) and len(results)==20
    modes = {}
    for t in ('A','B'):
        models = [(g,m) for g,m,v in results if v==t]
        modes[t] = {(p,n) for (p,n,v),edited in pairs.items() if v==t and
                    all(results[g,m,r][p,n][1] for g,m in models for r in ('O',t))}
    matched = set()
    for row in read(table_dir/'metrics.csv'):
        g,m,t,q = (row[c] for c in ('release','model','perturbation','scope'))
        assert (g,m,t,q) not in matched
        matched.add((g,m,t,q))
        scores = []
        for (p,n),(a,same) in results[g,m,'O'].items():
            b,same2 = results[g,m,t][p,n]
            if q=='exact_for_model' and not (same and same2):
                continue
            if q.startswith('exact_') and q!='exact_for_model' and (p,n) not in modes[t]:
                continue
            if q=='exact_and_changed' and not pairs[p,n,t]:
                continue
            scores.append((p,a,b))
        n = len(scores)
        fail = sum(y in ('TC-Fail','AF-Fail') for _,a,b in scores for y in (a,b))
        fn = sum(a=='Refuted' for _,a,b in scores)
        fp = sum(b=='Proved' for _,a,b in scores)
        good = sum(a=='Proved' and b=='Refuted' for _,a,b in scores)
        uncertain = sum(a not in ('Proved','Refuted') or b not in ('Proved','Refuted') for _,a,b in scores)
        assert n==int(row['pairs']) and len(set(p for p,_,_ in scores))==int(row['problems'])
        assert (fail,fn,fp,good,uncertain)==tuple(int(row[k]) for k in
            ('failures','original_refuted','variant_proved','desired','inconclusive'))
        assert abs((fail+fn+fp)/(2*n)-float(row['UFLB']))<5.001e-9
    assert len(matched)==48
    print('Four GitHub files, 255,680 attempts and 48 comparisons verified.')


if __name__=='__main__':
    assess(Path(sys.argv[1]))
