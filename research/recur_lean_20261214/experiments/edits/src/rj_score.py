"""Evaluate frozen policies and fit paired controls with fixed updates."""
from pathlib import Path
from collections import defaultdict
from time import process_time,monotonic
import numpy as np
import csv,json,sys,hashlib,itertools
from src.rjedit import VARIANTS
from src.rj_arrays import array_digest
from recur_jepa.rj02b import views as z,model as m
SEEDS=(17,29,43,61,79,101,127,149)
STEPS=48
def arrays(folder):
    checks=json.loads((folder/'array_hashes.json').read_text())
    with np.load(folder/'arrays.npz',allow_pickle=False)as ds:a={k:ds[k]for k in ds.files}
    assert {k:array_digest(v)for k,v in a.items()}==checks
    return a
def save_json(file,obj):
    tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(obj,allow_nan=False,separators=(',',':'),ensure_ascii=False)+'\n');tmp.replace(file)
def fit(xs,ys,act,seed):
    """Single view or an equal rotation of six. Same optimizer as RJ-02B."""
    assert xs.shape[1:]==(768,z.WIDTH)and len(xs)in (1,6)
    assert ys.shape==(len(xs),768,2*z.HALF)
    joined=xs.reshape(-1,z.WIDTH)
    mean=joined.mean(axis=0)
    scale=np.sqrt(np.mean((joined-mean)**2))
    assert np.isfinite(scale)and scale>0
    x=(xs-mean)/scale
    rng=np.random.default_rng(seed);w=m.initialize(rng)
    mm={k:np.zeros_like(a)for k,a in w.items()};vv={k:np.zeros_like(a)for k,a in w.items()}
    step=0;hist=hashlib.sha256()
    for epoch in range(STEPS):
        j=epoch%len(xs)
        for ix in rng.permutation(xs.shape[1]).reshape(-1,m.BATCH):
            hist.update(ix.tobytes());step+=1
            gs=m.gradients(w,x[j,ix],act[ix],ys[j,ix])
            for k,g in gs.items():
                mm[k]=0.9*mm[k]+0.1*g
                vv[k]=0.999*vv[k]+0.001*g**2
                corrected=mm[k]/(1-0.9**step)
                w[k]-=m.LR*corrected/(np.sqrt(vv[k]/(1-0.999**step))+1e-8)
    assert step==576 and all(np.isfinite(a).all()for a in w.values())
    return dict(w,mean=mean,scale=scale),hist.hexdigest()
def weight_hash(w):
    return hashlib.sha256(json.dumps({k:array_digest(v)for k,v in sorted(w.items())},sort_keys=True).encode()).hexdigest()
def one(a,base,view,arm,seed,policy):
    start=process_time();tr=a['tr'];ac=a['actions'];trainac=ac[tr].ravel()
    if policy=='frozen':
        with np.load(base/'models'/f'{view}-{arm}-{seed}.npz',allow_pickle=False)as file:w=dict(file)
        stream=''
    else:
        conditions=VARIANTS[:6]if policy=='augmented'else VARIANTS[:1]
        source='canon_'+view if policy=='canonical'else view
        xs=np.stack([a[f'{v}_{source}'][tr].repeat(2,axis=0)for v in conditions])
        ys=np.stack([a[f'{v}_{arm}'][tr].reshape(768,-1)for v in conditions])
        w,stream=fit(xs,ys,trainac,seed)
        if policy=='ordinary'and arm=='direct'and seed in SEEDS[:3]:
            with np.load(base/'models'/f'{view}-direct-{seed}.npz',allow_pickle=False)as file:
                assert all(np.array_equal(file[k],w[k])for k in w),(view,seed)
    elapsed=process_time()-start
    selected='canon_'+view if policy=='canonical'else view
    scores=[]
    for v in VARIANTS:
        pred=m.predict(w,a[v+'_'+selected][~tr].repeat(2,axis=0),ac[~tr].ravel()).reshape(sum(~tr),2,-1)
        scores.append(m.score(pred,arm))
    sc=np.stack(scores)
    assert np.isfinite(sc).all()
    if policy=='canonical':
        for i in [1,2,3,4,6]:assert np.array_equal(sc[0],sc[i])
    return dict(view=view,arm=arm,policy=policy,seed=seed,stream=stream,fit_cpu=elapsed,weight_hash=weight_hash(w),scores=sc.tolist())
def inverse(a,view,method,seed):
    start=process_time();tr=a['tr']
    use='_inverse_'+view+'_'+method
    source=a['original'+use][tr].reshape(768,z.WIDTH)
    ys=m.direct_target(np.tile([False,True],384))
    w,stream=fit(source[None],ys[None],np.zeros(768,dtype=np.int64),seed)
    elapsed=process_time()-start
    sc=[]
    for v in VARIANTS:
        xt=a[v+use][~tr].reshape(256,z.WIDTH)
        preds=m.predict(w,xt,np.zeros(256,dtype=np.int64))
        sc.append(m.score(preds,'direct').reshape(128,2))
    assert np.isfinite(sc).all()
    return dict(view=view,arm='inverse',policy=method,seed=seed,stream=stream,fit_cpu=elapsed,weight_hash=weight_hash(w),scores=np.stack(sc).tolist())
def jobs():
    for policy in ('frozen','ordinary','augmented','canonical'):
        for view,arm,seed in itertools.product(z.VIEWS,m.ARMS,SEEDS[:3]if policy=='frozen'else SEEDS):
            yield policy,view,arm,seed
    for method,view,seed in itertools.product(('after','both'),('tokens','ast'),SEEDS):
        yield method,view,'inverse',seed
def fid(job):return '-'.join(map(str,job))
def run(folder,base):
    a=arrays(folder);start=monotonic()
    scored=folder/'models';scored.mkdir(exist_ok=True)
    with (base/'decisions.csv').open()as fp:
        old={(u['view'],u['arm'],int(u['seed']),u['key']):u for u in csv.DictReader(fp)}
    assert len(old)==3072
    ordering=defaultdict(set);hits=0;weights=set()
    for j,job in enumerate(jobs(),1):
        policy,view,arm,seed=job
        file=scored/(fid(job)+'.json')
        if not file.exists():
            result=inverse(a,view,policy,seed)if arm=='inverse'else one(a,base,view,arm,seed,policy)
            save_json(file,result)
        rec=json.loads(file.read_text());assert (rec['policy'],rec['view'],rec['arm'],rec['seed'])==job
        sc=np.array(rec['scores'])
        assert sc.shape==(8,128,2)and np.isfinite(sc).all()
        if policy=='frozen':
            for key,ss in zip(a['base'][~a['tr']],sc[0],strict=True):
                earlier=old[view,arm,seed,key]
                assert int(earlier['choice'])==ss.argmax()
                assert np.array_equal(ss,[float(earlier['score0']),float(earlier['score1'])])
                hits+=1
        else:ordering[seed].add(rec['stream'])
        weights.add(rec['weight_hash'])
        if j%16==0 or j==24:print('validated',j,fid(job),'elapsed',round(monotonic()-start,2),flush=True)
    assert hits==3072 and set(ordering)==set(SEEDS)and all(len(a)==1 for a in ordering.values())
    print('finished',j,'evaluations,',len(weights),'distinct weights, frozen comparisons',hits,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
