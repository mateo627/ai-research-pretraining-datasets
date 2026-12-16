"""Measure exact copy baselines and text overlap in the candidate migration splits.

Place this script next to the extracted migration reader and tables.
Pass the two pinned Mathlib snapshots. Outputs contain counts and row IDs only.
"""
import argparse,collections,csv,hashlib,json,re
from pathlib import Path
from reader import mappings,paired

def norm(raw):
    return ' '.join(raw.split())
def goal(raw):
    s=norm(raw)
    if not s:return ''
    words=s.split(' ',1)
    if len(words)<2 or any(k in words[0]for k in ['(',')','{','}',':','«','»','[',']','"']):return ''
    return words[1]
def key(text):
    return hashlib.sha256(text.encode()).digest()if text else None
def items(a,b):
    take=[q for q in mappings()if q['candidate']]
    assert len(take)==78687
    used=set()
    for r in paired(a,b,take):
        x=r['alignment'];p=r['source'];q=r['target']
        assert x['split']in ('train','validation','test')and x['id']not in used
        used.add(x['id'])
        facts={}
        for k in ('statement','proof'):
            facts[k+'_copy']=int(p[k]==q[k])
            facts[k+'_copy_folded']=int(norm(p[k])==norm(q[k]))
        facts['both_copy']=facts['proof_copy']*facts['statement_copy']
        facts['name_copy']=int(p['symbolic_name']==q['symbolic_name'])
        pg=goal(p['statement']);qg=goal(q['statement'])
        facts['target_parsed']=int(bool(qg))
        facts['both_parsed']=int(bool(pg)and bool(qg))
        facts['goal_copy_folded']=int(bool(pg)and pg==qg)
        tg=key(qg);tp=key(norm(q['proof']));ts=key(norm(q['statement']))
        facts['proof_long']=int(len(''.join(q['proof'].split()))>=70)
        facts['goal_long']=int(len(''.join(qg.split()))>=70)
        yield x,tg,tp,ts,facts
def put(path,rows):
    with path.open('w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)

def run(a,b,out):
    out.mkdir(exist_ok=True,parents=True)
    seq=list(items(a,b))
    masks=[collections.defaultdict(set)for _ in range(4)]
    def identities(tg,tp,ts):
        return [tg,tp,ts,(tg,tp)if tg and tp else None]
    for r,tg,tp,ts,facts in seq:
        for bins,j in zip(masks,identities(tg,tp,ts)):
            if j:bins[j].add(r['split'])
    rows=[];ct=collections.defaultdict(collections.Counter)
    for r,tg,tp,ts,facts in seq:
        split=r['split'];z=dict(id=r['id'],split=split)
        for label,bins,j in zip(('goal','proof','statement','goal_proof'),masks,identities(tg,tp,ts)):
            z[label+'_in_train']=int(split!='train'and j is not None and 'train'in bins[j])
            z[label+'_other_split']=int(j is not None and len(bins[j])>1)
        z.update(facts)
        for k in ('goal','proof'):
            z[k+'_long_in_train']=z[k+'_long']*z[k+'_in_train']
        z['target_fresh']=int(split!='train'and facts['target_parsed']and not (z['goal_in_train']or z['proof_in_train']or z['statement_in_train']))
        z['target_exclusive']=int(facts['target_parsed']and not (z['goal_other_split']or z['proof_other_split']or z['statement_other_split']))
        rows.append(z)
        for g in [(split,'All'),(split,r['domain'])]:
            ct[g].update({k:n for k,n in z.items()if k not in ('id','split')})
            ct[g]['rows']+=1
    sums=[dict(split=s,domain=d,**v)for (s,d),v in sorted(ct.items())]
    put(out/'candidate-flags.csv',rows)
    put(out/'copy-split-audit.csv',sums)
    ref=[q for q in sums if q['domain']=='All']
    assert sum(q['statement_copy']for q in ref)==7466 and sum(q['proof_copy']for q in ref)==15666
    assert sum(q['rows']for q in ref)==78687
    print('rows',sum(q['rows']for q in ref),'total joint copies',sum(q['both_copy']for q in ref))
    for q in ref:
        print(q['split'],{k:q[k]for k in ('rows','name_copy','both_copy','proof_copy','goal_copy_folded','proof_in_train','goal_in_train','goal_proof_in_train','goal_long_in_train','proof_long_in_train','target_fresh','target_exclusive')})
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source3',type=Path);p.add_argument('source4',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.source3,a.source4,a.out)
