"""Post-training cache experiments on the two-window toy models. See PLAN-CACHE.md.
No external model code. Runs on one CPU thread with PyTorch. No GPU acceleration claims.
"""
import argparse,random,sys
from tasks import *

MODES=('oracle','dense','final4','residual4','sparse','columns','combined')
ARMS=('sleep','sleep4','sleep_moe')
WIDTH=D//HEADS

def nbytes(*tensors):
    return sum(x.numel()*x.element_size() for x in tensors if x is not None)

def quant(t):
    b,n,_=t.shape
    z=t.reshape(b,n,HEADS,WIDTH)
    scale=(z.abs().amax(-1,keepdim=True)/7).clamp_min(2**-14).half()
    q=(z/scale.float()).round().clamp(-7,7).to(torch.int16)
    u=(q+8).byte()
    packed=(u[...,::2]|(u[...,1::2]<<4)).contiguous()
    return packed,scale

def dequant(rec):
    a,s=rec
    c=torch.stack([a&15,a>>4],dim=-1).flatten(-2)
    return ((c.float()-8)*s.float()).flatten(2)

def rows(t,ids):
    if ids is None:return t
    return t.gather(1,ids[...,None].expand(-1,-1,t.shape[-1]))

def assign(t,ids,new):
    if ids is None:return new
    return t.scatter(1,ids[...,None].expand(-1,-1,t.shape[-1]),new)

class Log:
    def __init__(self):
        self.records=[]
    def sizes(self):
        a=b=c=0
        for ids,pair in self.records:
            a+=sum(nbytes(x[0]) for x in pair)
            b+=sum(nbytes(x[1]) for x in pair)
            c+=nbytes(ids)
        return (a,b,c)
    def append(self,values,prev=None,ids=None):
        diff=values if prev is None else tuple(f-rows(x,ids)for x,f in zip(prev,values))
        entry=(None if ids is None else ids.to(torch.int16),tuple(quant(t)for t in diff))
        self.records.append(entry)
        return self.apply(entry,prev)
    @staticmethod
    def apply(entry,prev):
        ix,pair=entry
        delta=tuple(dequant(x)for x in pair)
        if prev is None:
            assert ix is None
            return delta
        ids=None if ix is None else ix.long()
        return tuple(assign(x,ids,rows(x,ids)+d) for x,d in zip(prev,delta))
    def decode(self):
        y=None
        for item in self.records:y=self.apply(item,y)
        return y

def start(net,ids):
    base=net.emb(ids)
    w=net.score(unit(base)).clamp(-8,8).exp()
    return base,(w*unit(base),w)

def hrows(t,ids):
    if ids is None:return t
    return t.gather(2,ids[:,None,:,None].expand(-1,t.shape[1],-1,t.shape[-1]))

def hrwrite(t,ids,y):
    if ids is None:return y
    return t.scatter(2,ids[:,None,:,None].expand(-1,t.shape[1],-1,t.shape[-1]),y)

def hcols(t,cols):
    return t.gather(2,cols[...,None].expand(-1,-1,-1,t.shape[-1]))

def scores(q,k):
    return (q @ k.transpose(-1,-2))*(1/math.sqrt(q.shape[-1]))

def attention(net,x,ids,w,prev,partial):
    """Full first sweep. Stale entries of inactive tokens are kept thereafter."""
    mod=net.attn
    q,k,v=mod.qkv(x).chunk(3,-1)
    b,n,_=q.shape
    v=unit(v.reshape(b,n,HEADS,WIDTH)).reshape(b,n,D)
    if ids is not None:
        k=assign(prev[0],ids,k)
        v=assign(prev[1],ids,v)
    q,kheads,vheads=map(mod.heads,(q,k,v))
    bias=hrows(mask(w,0,False).expand(b,-1,-1,-1),ids)
    aidx=0
    if partial and ids is not None:
        # Keep the unselected response, not just the probability mass. The mask is
        # computed entirely from the preceding, already-observed prefix sweep.
        old=hrows(prev[2],ids)
        rank=prev[2].sum(2)
        cols=rank.topk((w+1)//2,dim=-1).indices.sort(-1).values
        column=cols[:,:,None,:].expand(-1,-1,n,-1)
        before=old.gather(3,column)
        scaled=scores(q,hcols(kheads,cols))+bias.gather(3,column)
        after=scaled.softmax(-1)*before.sum(-1,keepdim=True)
        old_part=before@hcols(mod.heads(prev[1]),cols)
        new_part=after@hcols(vheads,cols)
        response=hrows(prev[3],ids)-old_part+new_part
        prob=hrwrite(prev[2],ids,old.scatter(3,column,after))
        state_out=hrwrite(prev[3],ids,response)
        cells=n*cols.shape[2]*HEADS
        aidx=nbytes(cols)
    else:
        if partial:
            prob=(scores(q,kheads)+bias).softmax(-1)
            response=prob@vheads
            state_out=response
        else:
            response=F.scaled_dot_product_attention(q,kheads,vheads,attn_mask=bias)
            prob=state_out=None
        cells=n*w*HEADS
    keep=(k.contiguous(),v.contiguous(),prob,state_out)
    y=mod.proj(response.transpose(1,2).reshape(b,n,D))
    return y,keep,cells,aidx

def lazy_step(net,state,base,mem,ids,last,partial):
    c=net.cfg
    x=rows(state,ids)
    h=(x+net.injection(rows(base,ids)))*(2**-0.5)
    y,last,cells,ci=attention(net,net.pre(h),ids,state.shape[1],last,partial)
    h=unit(h+y)
    z=net.ff(net.mid(h))
    if c['experts']:z=z[0]
    h=unit(h+z)
    w=net.score(unit(h)).clamp(-8.,8.).exp()
    beta=net.beta.sigmoid()
    num,den=rows(mem[0],ids),rows(mem[1],ids)
    num=beta*num+w*unit(h)
    den=beta*den+w
    updates=num/den
    mem=(assign(mem[0],ids,num),assign(mem[1],ids,den))
    return assign(state,ids,updates),mem,last,cells,ci

def choose(x,y,ids,w):
    x=rows(x,ids);y=rows(y,ids)
    importance=(y-x).norm(dim=-1)/x.norm(dim=-1).clamp_min(1e-6)
    slot=importance.topk(min((w+1)//2,x.shape[1]),dim=1).indices
    if ids is not None:slot=ids.gather(1,slot)
    return slot.sort(-1).values

@torch.no_grad()
def inference(net,x,mode):
    assert mode in MODES
    cfg=net.cfg
    assert all(cfg[k]for k in ['memory','write','value','inject','sandwich'])and not cfg['distinct']
    b,w=x.shape;assert w%2==0 and 2<=w<32768
    w//=2;a=cfg['a'];s=cfg['s']
    fp32=2*w*D*4
    if mode=='oracle':
        y=net(x)[0]
        return y,dict(values=fp32,scales=0,indices=0,retained_extra=0,sleep_queries=s*w,sleep_scores=s*w*w*HEADS)
    prune=mode in ('sparse','columns','combined')
    partial=mode in ('columns','combined')
    residual=mode in ('residual4','combined')
    log=Log()
    prefix,queries=x.chunk(2,dim=1)
    base,mem=start(net,prefix);state=base
    for j in range(a):
        state,mem=net.step(state,base,None,True,j,mem,[],None)
    old_logits=net.head(net.final(state))
    cache=net.read(net.final(state)).chunk(2,-1)
    if residual:cache=log.append(cache)
    ids=last=None
    queries_run=score_cells=retained=0
    for j in range(s):
        seen=state
        if not prune:
            state,mem=net.step(state,base,None,False,j+a,mem,[],None)
            score_cells+=w*w*HEADS
        else:
            state,mem,last,partial_scores,colbytes=lazy_step(net,state,base,mem,ids,last,partial)
            score_cells+=partial_scores
            retained=max(retained,(nbytes(*last,ids)+colbytes)//b)
        projected=net.read(net.final(rows(state,ids))).chunk(2,-1)
        mix=[]
        for f,old,gate in zip(projected,cache,net.cache_gate):
            before=rows(old,ids)
            mix.append(f+(before-f)*gate(torch.cat((f,before),-1)).sigmoid())
        if residual:cache=log.append(mix,cache,ids)
        else:cache=tuple(assign(old,ids,f)for f,old in zip(mix,cache))
        queries_run+=w if ids is None else ids.shape[1]
        if prune and j+1<s:ids=choose(seen,state,ids,w)
    if mode=='final4':
        cache=log.append(cache)
    if log.records:
        restored=log.decode()
        assert all(torch.equal(t,y)for t,y in zip(restored,cache))
        cache=restored
        assert all(x%b==0 for x in log.sizes())
        values,scales,indices=[x//b for x in log.sizes()]
    else:
        values=nbytes(*cache)//b
        assert values==fp32
        scales=indices=0
    base,mem=start(net,queries);state=base
    for j in range(a):
        state,mem=net.step(state,base,cache,True,j,mem,[],None)
    y=torch.cat((old_logits,net.head(net.final(state))),1)
    return y,dict(values=values,scales=scales,indices=indices,retained_extra=retained,
                  sleep_queries=queries_run,sleep_scores=score_cells)

def sanity():
    torch.manual_seed(270)
    z=torch.cat([torch.randn(3,2,D),torch.zeros(3,1,D)],1)
    q,s=quant(z);re=dequant((q,s))
    assert nbytes(q)*2==z.numel() and nbytes(s)==3*3*HEADS*2
    assert ((re-z).abs().view(3,3,HEADS,WIDTH)<=s.float()*0.501+1e-6).all()
    assert re[:,2].abs().sum()==0
    for name in ARMS:
        m=Tiny(DESIGNS[name],32,7).eval()
        x=torch.randint(32,(6,32));y0=m(x)[0]
        for mode in MODES:
            y,d=inference(m,x,mode)
            assert torch.equal(y[:,:16],y0[:,:16])
            if mode in ('oracle','dense'):assert torch.equal(y,y0)
            assert torch.isfinite(y).all()
            if mode in ('sparse','columns','combined'):
                assert d['sleep_queries']==16+8*(m.cfg['s']-1)
            for cut in (6,15,16,22,30):
                changed=x.clone();changed[:,cut+1:]=(changed[:,cut+1:]+7)%32
                yy,_=inference(m,changed,mode)
                assert torch.equal(y[:,:cut+1],yy[:,:cut+1]),(mode,cut)
    print('OK 3 architectures, 7 modes, 5 causal cuts, exact dense agreement and physical int4 packing',flush=True)

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

@torch.no_grad()
def evaluate_one(dir_,task,name,seed,n):
    run=dir_/f'{task}-{seed}-{name}.json'
    if not run.is_file():return
    weights=dir_/'weights'/(run.stem+'.pt')
    stamp=digest(weights)
    assert stamp==json.loads(run.read_text())['checkpoint']
    dest=dir_/'cache'/(run.stem+f'-{n}.json')
    context=dict(seed=seed,task=task,name=name,pairs=n if task=='pairs'else None,
          code=digest(Path(__file__)),weights=stamp,results=digest(run),framework=str(torch.__version__))
    if dest.is_file():
        assert json.loads(dest.read_text())['context']==context
        return
    m=Tiny(DESIGNS[name],vocab(task),seed)
    m.load_state_dict(torch.load(weights,weights_only=True,map_location='cpu'),strict=True);m.eval()
    x,y=panel(task,'test',n)
    assert n in (8,12)
    order=list(MODES)
    stats={k:dict(loss=0.,hits=0,all=0,changed=0,total=0,cpu=0.0,max_abs=0.)for k in order}
    by_batch={k:[]for k in order}
    checks={}
    rng=random.Random(4900+seed+n)
    w=x.shape[1]//2
    for mode in MODES:inference(m,x[:16],mode)
    for xx,yy in zip(x.split(32),y.split(32)):
        rng.shuffle(order)
        preds={}
        for mode in order:
            start=time.process_time_ns()
            scores0,counts=inference(m,xx,mode)
            dt=(time.process_time_ns()-start)*1e-9
            by_batch[mode].append(dt)
            assert torch.isfinite(scores0).all()
            assert checks.setdefault(mode,counts)==counts
            preds[mode]=scores0
        assert torch.equal(preds['dense'],preds['oracle'])
        for mode,z in preds.items():
            assert torch.equal(z[:,:w],preds['oracle'][:,:w])
            losses,correct=metrics(task,z,yy)
            a=slice(w,None) if task=='chars'else slice(0,n)
            subset=slice(w,None) if task=='chars'else slice(w,w+n)
            out=stats[mode];cnt=correct[:,a]
            out['loss']+=losses[:,a].double().sum().item()
            out['hits']+=cnt.sum().item()
            out['total']+=cnt.numel()
            out['all']+=cnt.all(1).sum().item()
            zz=z[:,subset];ref=preds['oracle'][:,subset]
            out['changed']+=(zz.argmax(-1)!=ref.argmax(-1)).sum().item()
            out['max_abs']=max(out['max_abs'],(zz-ref).abs().max().item())
            out['cpu']+=by_batch[mode][-1]
    for mode,s in stats.items():
        assert s['total']==len(x)*(w if task=='chars'else n)
        assert s['hits']<=s['total']and s['cpu']>0
        desc=checks[mode]
        s.update(nll=s['loss']/s['total'],acc=s['hits']/s['total'],exact=s['all']/len(x),change=s['changed']/s['total'],
                 bytes=sum(desc[k]for k in ['values','indices','scales']),**desc)
        s.update(time_vs_oracle=s['cpu']/stats['oracle']['cpu'],nll_change=s['nll']-stats['oracle']['nll'],
                 paired_time_median=statistics.median(a/b for a,b in zip(by_batch[mode],by_batch['oracle'])))
    result=dict(context=context,sequences=len(x),metrics=stats,cpu_batches=by_batch)
    dest.parent.mkdir(exist_ok=True)
    tmp=dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,sort_keys=True)+'\n')
    tmp.replace(dest)
    print('OK',run.stem,n,round(stats['oracle']['nll'],5),round(stats['combined']['nll'],5),
          'cached',stats['combined']['bytes'],'vs',stats['oracle']['bytes'],flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--test-only',action='store_true')
    ap.add_argument('--dir',type=Path,default=Path('out'))
    a=ap.parse_args()
    with torch.no_grad():sanity()
    if not a.test_only:
        for seed in SEEDS:
            for arm in ARMS:
                for task,k in [('chars',8),('pairs',8),('pairs',12)]:
                    evaluate_one(a.dir,task,arm,seed,k)
