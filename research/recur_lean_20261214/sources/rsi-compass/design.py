"""Deterministic partition without consulting candidate tactic results. Python 3.10+."""
from pathlib import Path
import re,json,hashlib,collections,sys
MENU=['simp_all','rfl','omega','grind','decide','first | assumption | contradiction','constructor <;> simp_all','intros <;> simp_all <;> omega']
def digest(b):return hashlib.sha256(b.encode('utf8')).hexdigest()
def stable(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def classify(t):
    for rx,label in [(r'\b(List|Array|String)\b','sequences'),(r'\b(Nat|Int|Fin)\b|ℕ|ℤ','arithmetic'),(r'\b(Prop|True|False)\b|∨|∧|¬|↔','logic')]:
        if re.search(rx,t):return label
    return 'other'
def assign(rows):
    rows=sorted(rows,key=lambda r:r['id'])
    parents={r['id']:r['id']for r in rows}
    def find(x):
        while parents[x]!=x:
            parents[x]=parents[parents[x]]
            x=parents[x]
        return x
    buckets={};identical={};excluded={}
    for r in rows:
        q=r['id'];sig=digest(re.sub(r'\s+','',r['signature']))
        for item in [('component',r['component']),('module',r['module']),('signature',sig)]:
            p=buckets.setdefault(item,q);parents[find(q)]=find(p)
        if sig in identical:excluded[str(q)]=identical[sig]
        else:identical[sig]=q
    g=collections.defaultdict(list)
    for r in rows:
        if str(r['id'])not in excluded:g[find(r['id'])].append(r)
    def tag(a):return digest(stable([r['id'] for r in a]))
    sizes={'D1':0,'D2':0,'E':0}
    out=[]
    for group in sorted(g.values(),key=lambda a:(-len(a),tag(a))):
        phase=min(sizes,key=sizes.get)
        sizes[phase]+=len(group)
        for v in group:
            out.append(dict(id=v['id'],component=v['component'],file=v['module'],symbol=v['symbol'],
                            class_id=classify(v['signature']),signature_sha256=digest(v['signature']),
                            phase=phase,group=tag(group),original_batch=v['original_check']))
    for item in ['component','file','signature_sha256','group']:
        sets=[{v[item]for v in out if v['phase']==k}for k in sizes]
        assert len(set.union(*sets))==sum(map(len,sets))
    return dict(rows=out,excluded=excluded,n=len(rows),sizes=sizes,groups=len(g),sha256=digest(stable(out)),actions=MENU)
if __name__=='__main__':
    rows=json.loads(Path(sys.argv[1]).read_text())
    data=assign(rows);print({k:v for k,v in data.items() if k not in ('rows','actions')})
    dst=Path(sys.argv[2])
    blob=stable(data)+'\n'
    assert not dst.exists()or dst.read_text()==blob
    dst.write_text(blob)
