"""Read selected source text or catalogue entries as JSON lines. Never invokes Lean."""
import csv
import json
import hashlib
from pathlib import Path
import argparse

HOME=Path(__file__).resolve().parent
def rows(name):
    with (HOME/name).open(encoding="utf-8-sig",newline="")as f:
        yield from csv.DictReader(f)

def payload(r):
    if not r['member']:return None
    p=(HOME/r['member']).resolve()
    if not p.is_relative_to(HOME/'source'):raise ValueError("Unexpected path")
    b=p.read_bytes()
    if len(b)!=int(r['bytes'])or hashlib.sha256(b).hexdigest()!=r['sha256']:
        raise ValueError(r['source'])
    return b

def examples(group=None,split=None,domain=None,subdomain=None,metadata=False,all_links=False,
             separate=False,unflagged=False):
    for r in rows('inventory.csv'):
        if group and group!=r['group']:continue
        if split and split!=r['partition']:continue
        if not all_links and r['reason']!='include':continue
        if domain and domain!=r['domain']:continue
        if subdomain and subdomain!=r['subdomain']:continue
        if separate and r['related_to_earlier']=='1':continue
        if unflagged and r['proof_marker']=='1':continue
        if not metadata:
            b=payload(r)
            r['text']=b.decode('utf-8')if b is not None else None
        yield r

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--group',choices=('leansnippets','Spectral'))
    p.add_argument('--split',choices=('train','test','validation','reference'))
    p.add_argument('--domain')
    p.add_argument('--subdomain')
    p.add_argument('--metadata',action='store_true')
    p.add_argument('--all-links',action='store_true',help='Include omissions with their documented reason')
    p.add_argument('--separate',action='store_true',help='Skip groups related to an earlier source file')
    p.add_argument('--unflagged',action='store_true',help='Skip textual marker hits')
    p.add_argument('--limit',type=int)
    opts=vars(p.parse_args())
    n=opts.pop('limit')
    if n is not None and n<1:p.error("Use a positive limit")
    for i,e in enumerate(examples(**opts),1):
        print(json.dumps(e,ensure_ascii=False,separators=(',',':')))
        if n==i:break
