from pathlib import Path
from collections import Counter
import hashlib,json
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(task,params):
    return sha(json.dumps([task,params],ensure_ascii=False,separators=(',',':'),sort_keys=True).encode())
def main():
    for l in Path('SHA256SUMS.txt').read_text().splitlines():
        d,p=l.split('  ',1);assert sha(Path(p).read_bytes())==d
    rows=[json.loads(l) for l in Path('cases.jsonl').read_text().splitlines()]
    assert len(rows)==len({r['id']for r in rows})==392
    assert len({(r['study'],r['index'])for r in rows})==392
    modules={a['path']:a for a in map(json.loads,Path('evidence.jsonl').read_text().splitlines())}
    assert {(r['study'],j) for r in rows for j in r['source_indices']}=={(s,j) for s,n in [('Rewrite',240),('Synthesis',64),('Repetition',96)]for j in range(n)}
    assert sum(len(r['source_indices'])for r in rows)==400
    for r in rows:
        assert identity(r['study'],r['inputs'])==r['id']
        for m in r['evidence']:assert m in modules
        assert r['lean_source_retained']==any(p.endswith('.lean')for p in r['evidence'])
    a,b,c=([r for r in rows if r['study']==s]for s in ['Rewrite','Synthesis','Repetition'])
    assert len(a)==240 and sum(r['matched']for r in a)==182336
    assert [r['index']for r in a if r['retry']]==[102]
    assert all(r['label']=='PASS'for r in a)
    assert len(b)==56 and sum(r['matched']for r in b)==16912
    for r in b:
        scope=r['inputs']['coverage']
        assert r['matched']==scope['planned_rows'] and r['matched']<=scope['mapped_domain_rows']
        assert scope['mapped_domain_rows']==2**(scope['pin_bits']+scope['state_bits'])
        assert (r['label']=='MATCHED_COMPLETE')==(scope['kind']=='complete')
    assert Counter(r['label']for r in c)=={'REFUTED':64,'INCONCLUSIVE':32}
    assert all(r['label']==r['expected'] for r in c)
    print('Integrity passed for 392 records',sum(r['lean_source_retained']for r in rows),'with case-specific Lean links')
if __name__=='__main__':main()
