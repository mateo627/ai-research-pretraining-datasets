"""Validate econometrics declaration records against each publisher manifest and optional source archive."""
from pathlib import Path
import hashlib,json,re,csv,io,tarfile,urllib.request,argparse
from collections import Counter
PIN='add3c5525ccec9f0c140209510cce2e29a31853d'
def need(q,t):
    if not q:raise ValueError(str(t))
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def get(root,k):
    p=(root/k).resolve();need(p.is_relative_to(root),k);return p.read_bytes()
def readtable(root,f):return list(csv.DictReader(io.StringIO(get(root,f).decode('utf-8-sig'))))
def fetch_tree(keys):
    url='https://codeload.github.com/LeanEconomics/LeanEconometrics/tar.gz/'+PIN
    keep={};n=0
    with urllib.request.urlopen(url,timeout=90)as incoming,tarfile.open(fileobj=incoming,mode='r|gz')as z:
        for r in z:
            if not r.isfile():continue
            path=r.name.partition('/')[2]
            if path not in keys:continue
            n+=r.size;need(n<85000000 and path not in keep and r.size<8000000,path)
            with z.extractfile(r)as v:keep[path]=v.read()
    need(set(keep)==keys,'Revision entries')
    return keep
def verify(root,online=False):
    root=Path(root).resolve()
    for line in get(root,'SHA256SUMS.txt').decode().splitlines():
        digest,file=line.split('  ',1);need(sha(get(root,file))==digest,file)
    meta=json.loads(get(root,'release.json'));need(meta['revision']==PIN,'Wrong revision')
    tables=readtable(root,'packages.csv');catalog=readtable(root,'declarations.csv')
    refs={r['path']:r for r in readtable(root,'source-checks.csv')}
    tree=fetch_tree(set(refs))if online else {}
    names=set();kinds=Counter();idx=0
    for p in tables:
        q=p['project'];key=p['id']
        need(re.fullmatch('[A-Z][0-9]+',key),key)
        proof=get(root,'upstream/'+key+'/proof-manifest.json')
        data=get(root,'upstream/'+key+'/verification.json')
        a=json.loads(proof);b=json.loads(data)
        need(sha(data)==p['audit_sha256']and sha(proof)==p['manifest_sha256'],key)
        need(b['module_theorems']==a['theorem_counts'] and set(a['modules'])==set(a['theorem_counts']),q)
        need(a['scope']==b['scope']and a['source']==b['source'],q)
        need(b['lean_toolchain']=='leanprover/lean4:v4.34.0',q)
        need(b['audited_declarations']==len(b['declarations'])==int(p['entries']),q)
        need(set(b['axioms'])==set(r['name']for r in b['declarations']),q)
        count=Counter(t['module']for t in b['declarations']if t['kind']=='theorem')
        need(Counter(a['theorem_counts'])==count and sum(count.values())==b['theorems']==int(p['theorems']),q)
        for f,digest in b['source_sha256'].items():
            k=q+'/'+f;need(refs[k]['sha256']==digest,k)
            if online:need(sha(tree[k])==digest and git(tree[k])==refs[k]['git'],k)
        if online:need(tree[q+'/verification/verification.json']==data and tree[q+'/proof-manifest.json']==proof,q)
        for i,t in enumerate(b['declarations'],1):
            r=catalog[idx];idx+=1
            need(r['name']==t['name']and r['kind']==t['kind']and r['source_file']==t['module']and r['package']==key and int(r['position'])==i,t)
            need(r['axioms']==' | '.join(b['axioms'][r['name']]),r['name'])
            need(r['name']not in names and r['source_file']in a['modules'],r['name'])
            names.add(r['name']);kinds[r['kind']]+=1
    need(idx==len(names)==len(catalog)==meta['rows'] and dict(kinds)==meta['kinds'],'Aggregate totals')
    return dict(packages=len(tables),declarations=len(names),kinds=dict(kinds),upstream_files_checked=len(tree))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch',action='store_true',help='Fetch source files from the pinned GitHub revision into memory and verify their hashes.')
    print(json.dumps(verify(Path(__file__).parent,p.parse_args().fetch),indent=2))
