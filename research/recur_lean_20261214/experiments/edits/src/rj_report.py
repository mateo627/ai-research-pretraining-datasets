"""Aggregate paired decision scores. Keep transitions, states, pairs, families and seeds distinct."""
import csv,json,itertools,hashlib,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from src.rj_score import SEEDS,jobs,arrays,fid,VARIANTS,save_json
def write(path,rows):
    assert rows
    with path.open('w',newline='',encoding='utf-8')as fp:
        w=csv.DictWriter(fp,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def describe(s):
    a=float(np.mean(s))
    assert np.isfinite(a)
    return a
def uncertainty(diff):
    assert diff.shape==(8,)
    rng=np.random.default_rng(160007)
    ix=rng.integers(0,8,size=(20000,8));means=diff[ix].mean(1)
    lo,hi=np.quantile(means,[.025,.975])
    return dict(mean=describe(diff),low=float(lo),high=float(hi))
def decisions(scores,y):
    choice=scores.argmax(-1);hit=choice==y
    delta=scores[...,1]-scores[...,0]
    prob=1/(1+np.exp(-np.clip(delta,-700,700)))
    brier=(prob-y)**2
    nll=np.logaddexp(0.,np.where(y==1,-delta,delta))
    return dict(choice=choice,hit=hit,brier=brier,nll=nll,confidence=np.maximum(prob,1-prob),near_tie=(np.abs(delta)<1e-5))
def compare(c1,c0,pairs,mask,reverse):
    flags=c1['hit'][mask];old=c0['hit'][mask]
    both=c1['hit'][pairs].all(1);prev=c0['hit'][pairs].all(1)
    change=(c1['choice'][mask]^int(reverse))!=c0['choice'][mask]
    assert np.array_equal(change,flags!=old)
    return dict(states=int(mask.sum()),correct=int(flags.sum()),accuracy=describe(flags),pairs=len(both),both=describe(both),pair_gain=describe(both&~prev),pair_loss=describe(~both&prev),flips=int(change.sum()),flip_rate=describe(change),gains=int((flags&~old).sum()),losses=int((~flags&old).sum()),wrong_both=int((~flags&~old).sum()),brier=describe(c1['brier'][mask]),nll=describe(c1['nll'][mask]),confidence=describe(c1['confidence'][mask]),near_ties=int(c1['near_tie'][mask].sum()))
def aggregate(rows,group_by,metrics):
    grouped=defaultdict(list)
    for r in rows:grouped[tuple(r[t]for t in group_by)].append(r)
    return [dict(**dict(zip(group_by,k,strict=True)),seeds=len(rr),**{m:describe([q[m]for q in rr])for m in metrics})for k,rr in sorted(grouped.items())]
def report(work,dest):
    dest.mkdir(parents=True,exist_ok=True)
    a=arrays(work);held=~a['tr'];fam=a['family'][held];ed=a['edit'][held];pair=a['pairs'][held]
    families=sorted(set(fam));assert len(families)==8
    pairmap=np.stack([np.flatnonzero(pair==u) for u in sorted(set(pair))]);assert pairmap.shape==(64,2)
    splits={'all':np.ones(len(ed),bool),'hypothesis':ed=='hypothesis','order':ed=='order'}
    split_info={k:(pairmap[mask[pairmap].all(1)],mask)for k,mask in splits.items()}
    rows=[];inv=[];hashes=[];family_rows=[];rel={};seed_diff=[];sc={};usage=0;streams={}
    for j in jobs():
        policy,view,arm,seed=j;id=fid(j)
        rec=json.loads((work/'models'/(id+'.json')).read_bytes())
        assert (rec['policy'],rec['view'],rec['arm'],rec['seed'])==j
        scores=np.asarray(rec['scores'],dtype=np.float64)
        assert scores.shape==(8,128,2)and np.isfinite(scores).all()
        sc[id]=scores
        if rec['stream']:assert streams.setdefault(seed,rec['stream'])==rec['stream']
        hashes.append(dict(policy=policy,view=view,arm=arm,seed=seed,fit_cpu_s=rec['fit_cpu'],parameters_sha256=rec['weight_hash'],batch_order_sha256=rec['stream'],scores_sha256=hashlib.sha256(scores.tobytes()).hexdigest()))
        usage+=rec['fit_cpu']
        for i,v in enumerate(VARIANTS):
            labels=a[v+'_y'][held];rev=v in ('reverse','joint_reverse')
            assert np.array_equal(labels,a['original_y'][held]^int(rev))
            assert (labels[pairmap].sum(1)==1).all()
            meta=dict(policy=policy,view=view,arm=arm,variant=v,seed=seed)
            if arm=='inverse':
                correct=(scores[i]>0)==np.array([False,True])
                for name,mask in splits.items():
                    inv.append(dict(**meta,edit=name,accuracy=describe(correct[mask]),both=describe(correct[mask].all(1)),transitions=int(mask.sum())*2))
                continue
            u=decisions(scores[i],labels)
            if not i:original=u
            assert u['hit'].shape==(128,)
            for name,(pairs,mask)in split_info.items():
                r=compare(u,original,pairs,mask,rev);rows.append(dict(**meta,edit=name,**r))
            for family in families:
                mask=fam==family;assert mask.sum()==16
                family_rows.append(dict(**meta,family=family,accuracy=describe(u['hit'][mask]),gains=int((u['hit'][mask]&~original['hit'][mask]).sum()),losses=int((~u['hit'][mask]&original['hit'][mask]).sum())))
            rel[policy,view,arm,seed,v]=np.array([describe(u['hit'][fam==f])for f in families])
    metrics=('accuracy','both','flips','flip_rate','gains','losses','wrong_both','confidence','brier','nll','near_ties','pair_gain','pair_loss')
    cols=('policy','view','arm','variant','edit')
    tab=aggregate(rows,cols,metrics);itab=aggregate(inv,cols,('accuracy','both'))
    write(dest/'policies.csv',tab);write(dest/'by_seed.csv',rows);write(dest/'by_family.csv',family_rows)
    write(dest/'inverse.csv',itab);write(dest/'inverse_by_seed.csv',inv);write(dest/'runs.csv',hashes)
    # One compact array per run. Rows of state metadata supply the join order.
    np.savez_compressed(work/'test_scores.npz',**sc)
    write(dest/'states.csv',[dict(index=i,case=a['base'][held][i],pair=pair[i],family=fam[i],edit=ed[i],winner=int(a['original_y'][held][i]))for i in range(128)])
    save_json(dest/'overlap.json',json.loads((work/'overlap.json').read_text()))
    comparisons=[];effects=[]
    for view,arm in itertools.product(('raw','tokens','ast','graph'),('predict','direct')):
        for q,p1,v1,p0,v0 in [('joint minus original','frozen','joint','frozen','original'),('augmented minus ordinary','augmented','joint','ordinary','joint'),('canonical minus ordinary','canonical','joint','ordinary','joint'),('canonical minus augmented','canonical','joint','augmented','joint')]:
            seeds=SEEDS[:3]if p1=='frozen'else SEEDS
            c1=np.stack([rel[p1,view,arm,seed,v1]for seed in seeds]);c0=np.stack([rel[p0,view,arm,seed,v0]for seed in seeds])
            delta=(c1-c0).mean(0);meta=dict(view=view,arm=arm,contrast=q)
            stats=uncertainty(delta)
            comparisons.append(dict(**meta,seeds=len(seeds),start=describe(c0),end=describe(c1),**stats))
            for f,x,y,z in zip(families,c0.mean(0),c1.mean(0),delta,strict=True):effects.append(dict(**meta,family=f,start=x,end=y,delta=z))
            for seed,x,y in zip(seeds,c0.mean(1),c1.mean(1),strict=True):seed_diff.append(dict(**meta,seed=seed,start=x,end=y,delta=y-x))
            if view=='raw'and arm=='predict'and p1=='frozen':
                signs=np.array(list(itertools.product([-1,1],repeat=8)))
                observed=abs(delta.mean())
                pval=describe(np.abs((signs*delta).mean(1))>=observed-1e-12)
                groups={op:describe([eff for eff,t in zip(delta,families)if set(t.split('-')[:2])==set(op.split('-'))])for op in ('And-Or','Iff-Imp')}
                primary=dict(**stats,start=describe(c0),end=describe(c1),family_sign_sensitivity=pval,operator_pair_changes=groups,family_deltas=dict(zip(families,delta.tolist())),seed_changes=(c1-c0).mean(1).tolist())
    write(dest/'contrasts.csv',comparisons);write(dest/'contrast_families.csv',effects);write(dest/'contrast_seeds.csv',seed_diff)
    summary=dict(primary=primary,seed_count=len(SEEDS),fits=len(hashes)-24,frozen_models=24,fit_cpu_seconds=usage,conditions=list(VARIANTS),families=families,score_shape=[8,128,2])
    save_json(dest/'summary.json',summary)
    print('primary',primary,flush=True)
    for r in tab:
        if r['edit']=='all'and (r['policy']=='frozen'or (r['view']=='raw'and r['arm']=='predict'))and r['variant']in ['joint','original']:
            print(r['policy'],r['view'],r['arm'],r['variant'],*(round(r[k],3)for k in ('accuracy','both','flip_rate','gains','losses')))
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
