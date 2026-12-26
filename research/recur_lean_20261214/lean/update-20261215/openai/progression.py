"""Check the published powerful-pair records and certificates using exact integers.
Call audit(files), where files is a mapping from relative paths inside verification/computations/
to bytes. No supplied script is executed. Directory reads are optional for independent use.
"""
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
from hashlib import sha256
from math import prod,gcd,isqrt
import json,csv,io,sys
if not __debug__:raise RuntimeError('use Python with assertions enabled')
def sha(b):return sha256(b).hexdigest()
def read_hits(lines):
    ct=Counter()
    for line in lines:
        mark,sb,sn=line.split()
        assert mark=='hit'
        ct[(int(sb),int(sn))]+=1
    return ct
def ranges(intervals):
    cur=1
    for x,y in sorted(intervals):
        assert x==cur<=y
        cur=y+1
    return cur-1
def audit(files):
    get=lambda k:files[k].decode().splitlines()
    tab1=list(csv.reader(get('verify/pairs.tsv'),delimiter='\t'))
    p2=json.loads(files['step2/pairs.json'])
    cert1=json.loads(files['verify/primes.json'])
    cert2=p2['primes']
    proofs={}
    for p,(a,v)in cert1.items():proofs[int(p)]=(int(a),Counter(v))
    for p,(a,v)in cert2.items():
        assert len(v)==len(dict(v))
        w=Counter(dict(v))
        if int(p)in proofs:assert proofs[int(p)][1]==w
        proofs[int(p)]=(int(a),w)
    checked=set()
    def by_order(p,base,factors):
        assert p>2 and prod(q**k for q,k in factors.items())==p-1
        assert pow(base,p-1,p)==1
        for q,e in factors.items():
            assert 2<=q<p and e>=1 and pow(base,(p-1)//q,p)!=1
            prime(q)
    def prime(p):
        if p in checked:return
        if p<2:raise ValueError('invalid prime')
        if p in proofs:by_order(p,*proofs[p])
        else:
            assert p<=1000000
            for d in range(2,isqrt(p)+1):assert p%d
        checked.add(p)
    # Also check certificates in case the two publishers use different bases.
    for p,(a,v)in cert1.items():by_order(int(p),int(a),Counter(v))
    for p,(a,v)in cert2.items():by_order(int(p),int(a),Counter(dict(v)))
    def squarefree(k):return k>=1 and all(k%(r*r) for r in range(2,isqrt(k)+1))
    def add(step,n,a,b,c,d,p,mult):
        assert min(n,a,b,c,d,mult)>0 and n>step
        assert squarefree(b) and squarefree(d)
        assert n==a*a*b**3 and n+step==c*c*d**3
        assert (n-step)%p==0 and (n-step)%(p*p)!=0
        prime(p)
        if step==1:assert n%4==0 and n*b**3<=2**114
        else:assert step==2 and n%2==1 and n*b**3<=3*2**126
        assert (b,n)not in used[step] and hit[step][(b,n)]==mult
        used[step].add((b,n))
        pairs.append(dict(step=step,center=str(n),lower=str(n-step),upper=str(n+step),base=str(a),cube_factor=str(b),
                          upper_base=str(c),upper_cube_factor=str(d),prime=str(p),cofactor=str((n-step)//p),hits=mult))
    pairs=[];used={1:set(),2:set()}
    hit={1:read_hits(get('verify/pairs-raw.txt')),2:read_hits(get('step2/hits.txt'))}
    assert (len(hit[1]),sum(hit[1].values()),len(hit[2]),sum(hit[2].values()))==(46,137,15,43)
    for row in tab1[1:]:add(1,*map(int,row))
    for b,n,c,d,p in p2['pairs']:add(2,n,isqrt(n//(b**3)),b,c,d,p,hit[2][b,n])
    for step in (1,2):
        assert used[step]==set(hit[step]) and len(used[step])==len(set(n for b,n in used[step]))
    runs=[]
    for compiler in ('gcc','clang'):
        rows=get('verify/'+compiler+'.log')
        assert rows[0]==sha(files['verify/check.cpp']) and rows[-1]=='total 137'
        blocks={}
        for row in rows[2:-1]:
            a,b,message,n=row.split()
            assert message=='passed'and int(n)>=0 and (int(a),int(b))not in blocks
            blocks[int(a),int(b)]=int(n)
        assert len(blocks)==109 and ranges(blocks)==1000 and sum(blocks.values())==137
        runs.append(blocks)
    assert runs[0]==runs[1]
    portions=defaultdict(list);seen=Counter();parts=[]
    for path,bts in sorted(files.items()):
        if not path.startswith('step2/logs/')or not path.endswith('.txt'):continue
        a,z,b,d,i,u=map(int,Path(path).stem.split('-'))
        assert 1<=a<=z<=3400 and 1<=b<=d<=4194304 and 0<=i<u<=256
        portions[b,d,a,z,u].append(i)
        rows=bts.decode().splitlines()
        assert rows[-1]=='passed '+str(len(rows)-1)
        recorded=read_hits(rows[:-1]);assert all(b<=bb<=d for bb,nn in recorded)
        seen.update(recorded)
        parts.append(dict(path=path,a_min=a,a_max=z,b_min=b,b_max=d,residue=i,classes=u,hits=len(rows)-1))
    assert seen==hit[2] and len(parts)==2198
    bands=defaultdict(list)
    for (b,d,a,z,u),residues in portions.items():
        assert sorted(residues)==list(range(u))
        bands[b,d].append((a,z))
    bmax=ranges(bands)
    assert (1+bmax)**6>3*2**126
    for (b,d),aa in bands.items():assert 3*(1+ranges(aa))**2>8*d
    stats=dict(hits_step_1=sum(hit[1].values()),pairs_1=len(hit[1]),hits_step_2=sum(hit[2].values()),pairs_2=len(hit[2]),
               compiler_blocks_each=len(runs[0]),jobs=len(parts),step_2_bands=len(bands),step_2_last_b=bmax,
               primes_used=len(set(v['prime']for v in pairs)),prime_checks=len(checked),certificates_step_1=len(cert1),certificates_step_2=len(cert2))
    return stats,pairs,parts,proofs
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('python progression.py path/to/verification/computations')
    path=Path(sys.argv[1])
    files={str(f.relative_to(path)):f.read_bytes()for f in path.rglob('*')if f.is_file()}
    stats,pairs,parts,proofs=audit(files)
    print(json.dumps(stats))
    for name,items in [('pairs',pairs),('jobs',parts),('primes',proofs),('counts',stats)]:
        Path('check-'+name+'.json').write_text(json.dumps(items,indent=1)+'\n')
