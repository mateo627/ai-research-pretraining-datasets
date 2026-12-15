"""Prepare matched original, altered and structural views of the Lean-replayed states."""
import sys,json,hashlib,os,time
from pathlib import Path
from collections import Counter
import numpy as np
from recur_jepa.rj02b import views as z,model as m,panel as p
from src.rjedit import data,canonical,asform,mapped,symbolic,recover,VARIANTS
def array_digest(arr):
    return hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()
def inverse_features(view,before,after,method):
    """Encode Lean state text or tree. Strip source tags identifying tactic names."""
    assert view in ('tokens','ast')
    def clear(state):
        # Pretty goal output may include the tactic-generated case tag.
        # Rebuild its two-sided text from observed declarations only.
        ps=[];ctx=[]
        for name,term in state['hypotheses']:
            if term==['sort','Prop']:ps.append(name)
            else:ctx.append(name+' : '+p.render(asform(term)))
        text='\n'.join([' '.join(ps)+' : Prop',*ctx,'⊢ '+p.render(asform(state['goal']))])
        return dict(state,text=text)
    streams=[('after/',clear(after))]
    if method=='both':streams.append(('before/',clear(before)))
    x=[0]*z.WIDTH
    for prefix,st in streams:
        for key in z.items(view,'',st):
            h=hashlib.blake2b((prefix+key).encode(),digest_size=8).digest()
            x[int.from_bytes(h[:4],"little")%z.WIDTH]+=1 if h[4]&1 else -1
    return x
def prep(path,work):
    work=Path(work);work.mkdir(parents=True,exist_ok=True)
    originals=p.generate(8);tr=np.asarray([c.split=='train'for c in originals])
    assert tr.sum()==384 and len(tr)==512
    act=np.array([[m.ACTIONS.index(a)for a in c.actions]for c in originals])
    expected=np.asarray([c.winner for c in originals]);pair=[c.pair for c in originals]
    vals={'tr':tr,'actions':act,'original_y':expected,'pairs':np.asarray(pair),'family':np.asarray([c.family for c in originals]),'edit':np.asarray([c.edit for c in originals]),'base':np.asarray([c.key for c in originals])}
    extra={};allkeys={}
    for ix,(v,cases,rows)in enumerate(data(path)):
        assert v==VARIANTS[ix]
        before=[rows[2*i]['before']for i in range(len(cases))]
        labels=np.asarray([c.winner for c in cases])
        closed=np.asarray([r['closed']for r in rows]).reshape(-1,2)
        assert np.all(closed.sum(axis=1)==1) and np.array_equal(closed.argmax(axis=1),labels)
        assert all((k==c.winner)for c,k in zip(cases,map(symbolic,before),strict=True))
        assert all(recover(r['before'],r['after'])==i%2 for i,r in enumerate(rows))
        assert all(np.ptp(np.unique(labels[tr==t],return_counts=True)[1])==0 for t in [True,False])
        vals[v+'_y']=labels
        can=[];targets=[]
        for i,st in enumerate(before):
            c,assign=canonical(st);can.append(c)
            assert c.winner==labels[i]
            for j in (0,1):
                a=rows[2*i+j]['after']
                assert c.options[j]==mapped(asform(a['goal']),assign)
                actual=p.expr(mapped(asform(a['goal']),assign))
                fact=p.expr(mapped(asform(next(term for n,term in a['hypotheses']if n in ['h','evidence','observed'])),assign))
                assert fact==p.expr(c.fact)
                targets.append(z.coordinates(actual)+z.coordinates(fact))
        vals[v+'_predict']=m.encode_target(targets).reshape(len(tr),2,-1)
        vals[v+'_direct']=m.direct_target(closed.ravel()).reshape(len(tr),2,-1)
        extra[v]={'labels':int(labels[~tr].sum()),'symbolic':len(cases),'inverse_symbolic':len(rows)}
        for name,ss in [('text',[c.statement for c in cases]),('canonical_text',[c.statement for c in can])]:
            allkeys[v,name]=list(map(p.digest,ss))
        for view in z.VIEWS:
            x=np.asarray([z.features(view,c.statement,b)for c,b in zip(cases,before,strict=True)],dtype=np.float32)
            canon=np.asarray([z.features(view,c.statement,c.expected())for c in can],dtype=np.float32)
            for key,mat in [(view,x),('canon_'+view,canon)]:
                vals[v+'_'+key]=mat;allkeys[v,key]=[array_digest(q)for q in mat]
            if view in ('tokens','ast'):
                for method in ('both','after'):
                    vals[v+'_inverse_'+view+'_'+method]=np.asarray([inverse_features(view,r['before'],r['after'],method)for r in rows],dtype=np.float32).reshape(-1,2,z.WIDTH)
        if v=='format':
            for view in z.VIEWS[1:]:assert np.array_equal(vals[v+'_'+view],vals['original_'+view])
        if v not in ['reverse','joint_reverse']:
            for view in z.VIEWS:assert np.array_equal(vals[v+'_canon_'+view],vals['original_canon_'+view]),v
        print(v,'checked',flush=True)
    for key in ('text','canonical_text',*z.VIEWS,*['canon_'+v for v in z.VIEWS]):
        trhash={u for v in VARIANTS[:6]for i,u in enumerate(allkeys[v,key])if tr[i]}
        for v in VARIANTS:
            aa=allkeys[v,key]
            te=[u for i,u in enumerate(aa)if not tr[i]]
            train=[u for i,u in enumerate(aa)if tr[i]]
            extra[v][key]=dict(train_distinct=len(set(train)),test_distinct=len(set(te)),cross_split_states=sum(k in trhash for k in te),original_input_equal=sum(t==u and not f for t,u,f in zip(aa,allkeys['original',key],tr,strict=True)))
            assert not set(te)&trhash,(key,v)
    (work/'overlap.json').write_text(json.dumps(extra,indent=2)+'\n')
    (work/'array_hashes.json').write_text(json.dumps({key:array_digest(a)for key,a in vals.items()},indent=2,sort_keys=True)+'\n')
    np.savez_compressed(work/'arrays.npz',**vals)
    print('inputs',extra['original']['text'],extra['original']['canonical_text'],flush=True)
if __name__=='__main__':prep(*sys.argv[1:])
