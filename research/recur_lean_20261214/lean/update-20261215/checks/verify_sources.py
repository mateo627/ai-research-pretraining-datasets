"""Verify this archive's stored source modules, line citations and import links. Read-only. No Lean or network access."""
from pathlib import Path,PurePosixPath
from collections import Counter
import hashlib, json, re, csv
def need(ok,name):
    if not ok:raise ValueError(str(name))
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def get(r,f):
    t=PurePosixPath(f)
    need(not t.is_absolute() and '..'not in t.parts and '\\' not in f,f)
    p=(r/f).resolve();need(p.is_relative_to(r),f)
    return p.read_bytes()
def verify(root):
    root=Path(root).resolve()
    for ln in get(root,'SHA256SUMS.txt').decode().splitlines():
        digest,p=ln.split('  ',1);need(sha(get(root,p))==digest,p)
    manifest=json.loads(get(root,'manifest.json'))
    modules=[json.loads(x)for x in get(root,'modules.jsonl').splitlines()]
    catalog={x['id']:x for x in modules};need(len(catalog)==len(modules)==manifest['paths'],'count')
    keep=set();texts={};orig=set()
    for row in modules:
        label=row['id'];source=row['key'],row['path'];need(source not in orig,source);orig.add(source)
        need(re.fullmatch('[a-f0-9]{64}',row['sha256']),label)
        if not row['member']:
            need(row['status']in ('Earlier index','Earlier fingerprint','Local alias'),label)
            continue
        need(row['status']=='Included',label)
        b=get(root,row['member'])
        need(row['bytes']==len(b)and row['sha256']==sha(b) and row['git']==git(b),label)
        need(sha(b.strip()) not in keep,label);keep.add(sha(b.strip()))
        texts[label]=b.decode('utf-8-sig').split('\n')
    need(len(keep)==manifest['included'],len(keep))
    totals={}
    for f in ('declarations','imports','literature'):
        if f not in manifest:continue
        seen=set();lines=get(root,f+'.jsonl').splitlines();need(len(lines)==manifest[f],f);totals[f]=len(lines)
        for t in lines:
            x=json.loads(t);mid=x['module'];line=x['line'];label=x['name'];anchor=(mid,line,x['column'],label)
            need(anchor not in seen,anchor);seen.add(anchor)
            need(mid in texts and 1<=line<=len(texts[mid]),anchor)
            value=texts[mid][line-1]
            need(value[x['column']-1:].startswith(label),anchor)
            need(sha(value.encode())==x['line_sha256'],anchor)
            if x.get('target'):need(x['target']in catalog and catalog[x['target']]['key']==catalog[mid]['key'],anchor)
    return {'paths':len(catalog),'included':len(keep),**totals}
if __name__=='__main__':print(json.dumps(verify(Path(__file__).parent),indent=2))
