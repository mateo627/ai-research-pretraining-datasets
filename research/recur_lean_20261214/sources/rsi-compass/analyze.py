"""Score frozen policies in the local Lean study. Stdlib only, no calls to a model or service."""
from collections import Counter
from fractions import Fraction as F
import json,random,statistics,hashlib,sys
from pathlib import Path
D=Path(__file__).resolve().parent
from design import MENU,digest,stable
def calc(M,verify):
    assert len(M)==65
    assert verify['frozen']==digest(stable([{k:v for k,v in r.items() if k!='y'}for r in M]))
    assert all(set(x)<={'propext','Classical.choice','Quot.sound'} for x in verify['axioms'].values())
    assert all(r['exit']==0 for r in verify['tests'])
    assert sorted(verify['accepted'].values())==sorted([[r['id'],i]for r in M for i,v in enumerate(r['y'])if v])
    S={k:[r for r in M if r['phase']==k]for k in ('D1','D2','E')}
    actions=list(range(len(MENU)))
    labels=['sequences','arithmetic','logic','other']
    counts=lambda T:[sum(r['y'][a]for r in T) for a in actions]
    assert [len(S[k])for k in S]==[22,22,21]
    def train(train):
        u=[r for r in M if r['phase'] in train]
        assert all(r['phase']!='E'for r in u)
        n=len(u)
        allcounts=counts(u)
        per={}
        for c in labels:
            local=[r for r in u if r['class_id']==c]
            k=counts(local)
            scores=[(F(k[a])+4*F(allcounts[a],n))/(len(local)+4)for a in actions]
            best=max(actions,key=scores.__getitem__)
            per[c]=dict(n=len(local),counts=k,scores=[str(x)for x in scores],best=best)
        return dict(fit=train,n=n,counts=allcounts,by_class=per,global_best=max(actions,key=allcounts.__getitem__))
    policies={k:train(t) for k,t in [('R1',['D1']),('R2C',['D2']),('R2T',['D1','D2'])]}
    E=S['E']; X=[]
    for r in E:
        picks={'R0':0,'global_D1':policies['R1']['global_best']}
        picks.update({k:v['by_class'][r['class_id']]['best'] for k,v in policies.items()})
        y={k:r['y'][v] for k,v in picks.items()}
        ctrl=y['R2C']-y['R0']; trt=y['R2T']-y['R1']
        X.append(dict(id=r['id'],group=r['group'],picks=picks,**y,oracle=max(r['y']),delta_control=ctrl,delta_treatment=trt,interaction=trt-ctrl))
    groups=sorted(set(x['group']for x in X));tot=lambda k:sum(x[k]for x in X)
    scores={k:tot(k)for k in ['R0','global_D1','R1','R2C','R2T','oracle','delta_control','delta_treatment','interaction']}
    desc={k:dict(n=len(t),groups=len(set(r['group']for r in t)),table=counts(t),classes=dict(Counter(r['class_id'] for r in t)),oracle=sum(any(r['y']) for r in t))for k,t in S.items()}
    def measure(keys):
        z=[x['interaction'] for g in keys for x in X if x['group']==g]
        return sum(z)/len(z)
    rng=random.Random(261218769)
    boot=sorted(measure(rng.choices(groups,k=len(groups))) for _ in range(10000))
    sens={g:measure([z for z in groups if z!=g]) for g in groups}
    return dict(menu=MENU,actions_zero_indexed=True,split=desc,policy=policies,results_eval=scores,
                eval_details=X,leave_one_group_out=sens,interval=[boot[249],boot[9749]],mean_interaction=measure(groups),groups=len(groups))
if __name__=='__main__':
    x=calc(*(json.loads((D/(k+'.json')).read_text())for k in ('matrix','verification')))
    (D/'scores.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
    print(x['split'],x['results_eval'],x['interval'],[min(x['leave_one_group_out'].values()),max(x['leave_one_group_out'].values())])
    print({k:[c['best']for c in v['by_class'].values()]for k,v in x['policy'].items()})
