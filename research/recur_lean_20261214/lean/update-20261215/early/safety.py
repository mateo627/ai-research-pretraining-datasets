"""Reconcile the older naming snapshot with evidence from the full early histories.

The original split is preserved. The recommended field isolates single-label cases
that acquired another name or share a family with a different split.
"""
from collections import Counter,defaultdict
from reader import rows,HERE
from pathlib import Path
import argparse,hashlib,json,zipfile

def walk(source):
    info,=[i for i in json.loads((HERE/'reference.json').read_text(encoding='utf-8'))if i['reference']=='naming']
    with source.open('rb')as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=info['sha256']:raise ValueError(info['name'])
    q={r['id']:r for r in rows('signatures.jsonl')}
    with zipfile.ZipFile(source)as z:original=list(map(json.loads,z.open('samples.jsonl')))
    splits=defaultdict(set)
    for r in original:
        if r['id']in q and r['split']!='review':splits[q[r['id']]['family']].add(r['split'])
    for r in original:
        old=set(r['names'])
        t=q.get(r['id'])
        fresh=set()if not t else set(t['names'])-old
        cross=t is not None and len(splits[t['family']])>1
        recommended='review' if fresh or cross else r['split']
        yield dict(id=r['id'],snapshot=r['split'],found=int(bool(t)),additional_names=sorted(fresh),
                   family=t['family']if t else None,cross_split=int(cross),recommended=recommended)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',type=Path)
    p.add_argument('--all',action='store_true',help='Include unchanged original assignments')
    a=p.parse_args()
    for r in walk(a.names):
        if a.all or r['additional_names']or r['cross_split']:print(json.dumps(r,ensure_ascii=False,separators=(',',':')))
