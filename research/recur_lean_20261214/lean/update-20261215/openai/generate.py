"""Produce Lean terms for the finite table rows. All statements are checked again by Lean."""
import json,sys,math,collections
from pathlib import Path
def factors(m):
    d=2;out=collections.Counter()
    while d*d<=m:
        while m%d==0:out[d]+=1;m//=d
        d+=1
    if m>1:out[m]+=1
    return dict(out)
def bits(k):return '['+','.join(bin(k)[2:][::-1])+']'
def generate(data):
    entries=json.loads((data/'check-pairs.json').read_text())
    certs={int(p):(a,{int(q):int(k)for q,k in fac.items()})for p,(a,fac)in json.loads((data/'check-primes.json').read_text()).items()}
    ready={2:'Nat.prime_two',3:'Nat.prime_three'}
    lines=['import Witness','','namespace ProgressionAudit','','set_option maxRecDepth 6000','set_option maxHeartbeats 4000000','']
    def prove(p):
        if p in ready:return ready[p]
        if p not in certs:
            assert p<1000000
            fac=factors(p-1)
            a=next(t for t in range(2,p)if pow(t,p-1,p)==1 and all(pow(t,(p-1)//q,p)!=1 for q in fac))
        else:a,fac=certs[p]
        term=f'(endCover {p} {a})'
        m=1
        for q,k in sorted(fac.items()):
            h=prove(q)
            v=f'(fail {p} {a} {q} {bits((p-1)//q)} (by decide) (by decide))'
            term=f'(extend {p} {a} {q} {k} {m} {h}\n      {v}\n      {term})'
            m*=q**k
        assert m==p-1
        name=f'prime_{p}'
        lines.extend([f'theorem {name} : Nat.Prime {p} :=',f'  lucas {p} {a}',f'    (pass {p} {a} {bits(p-1)} (by decide) (by decide))',f'    {term}',''])
        ready[p]=name
        return name
    ordered=sorted(set(int(r['prime'])for r in entries))
    for p in ordered:prove(p)
    allpairs=[]
    for i,v in enumerate(entries,1):
        n,d,p=map(int,[v['center'],v['step'],v['prime']])
        name='excluded_'+str(i).zfill(2)
        lines.extend([f'theorem {name} : ¬ Triple {n} {d} :=',
            f'  exclude {n} {d} {p} {ready[p]} (by decide) (by decide)',''])
        allpairs.append((name,n,d))
    # The conjunction makes one final axiom check cover every row and all its prime dependencies.
    lines.append('theorem allRecordedCenters :')
    lines.append('    '+' ∧\n    '.join(f'(¬ Triple {n} {d})'for _,n,d in allpairs)+' :=')
    lines.extend(['  ⟨'+', '.join(k for k,_,_ in allpairs)+'⟩','','#print axioms allRecordedCenters','','end ProgressionAudit',''])
    return '\n'.join(lines),len(ready),len(allpairs)
if __name__=='__main__':
    source,n,m=generate(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(source)
    print('primes',n,'cases',m)
