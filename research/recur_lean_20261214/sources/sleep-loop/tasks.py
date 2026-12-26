"""No external modules except PyTorch. The same inputs are available to every arm."""
from blocks import *
from pathlib import Path
from functools import lru_cache
SEEDS=(17,29,43,61)
TEXT='86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed'
BATCH=16
@lru_cache
def corpus():
    b=Path(os.environ.get('CORPUS','../work/shakespeare.txt')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==TEXT
    # Alphabet is computed on training material. All held-out characters must be in that alphabet.
    a=len(b)*9//10;v=len(b)*19//20
    alpha=sorted(set(b[:a]))
    assert set(alpha)==set(b)
    data=torch.tensor(list(b.translate(bytes(alpha.index(i) if i in alpha else 0 for i in range(256)))),dtype=torch.long)
    return data[:a],data[a:v],data[v:],len(alpha)
def vocab(task):return 32 if task=='pairs' else corpus()[-1]
def pairs(generator,b,n):
    keys=torch.rand(b,16,generator=generator).argsort(-1)[:,:n]
    val=torch.randint(16,32,(b,n),generator=generator)
    kv=torch.stack([keys,val],-1).reshape(b,2*n)
    perm=torch.rand(b,2,n,generator=generator).argsort(-1).reshape(b,2*n)
    x=torch.cat([kv,keys.gather(1,perm)],1)
    y=val.gather(1,perm)
    return x,y
def chars(g,b):
    tr=corpus()[0]
    ids=torch.randint(len(tr)-64,(b,1),generator=g)
    seq=tr[ids+torch.arange(65)]
    return seq[:,:64],seq[:,1:]
def minibatch(task,g):
    return pairs(g,BATCH,8)if task=='pairs'else chars(g,BATCH)
@lru_cache
def panel(task,part,n=8):
    assert part in ('dev','test')
    if task=='pairs':
        return pairs(torch.Generator().manual_seed(261132802+10000*n+(part=='test')),512 if part=='dev' else 2048,n)
    corpus_part=corpus()[1 if part=='dev' else 2]
    z=corpus_part.unfold(0,65,64)
    return z[:,:64].contiguous(),z[:,1:].contiguous()
def pair_ids(x):
    n=x.shape[-1]//2
    return {bytes(a)for a in x[:,:n].tolist()}
def frozen():
    a,b=(pair_ids(panel('pairs',p)[0]) for p in ('dev','test'))
    assert not(a&b)
    return a|b
def metrics(task,logits,target):
    if task=='pairs':
        logits=logits[:,target.shape[1]:]
    nll=F.cross_entropy(logits.transpose(1,2),target,reduction='none')
    corr=logits.argmax(-1)==target
    return nll,corr
@torch.no_grad()
def evaluate(model,task,part='test',n=8,detail=False,**kwargs):
    model.eval()
    x,y=panel(task,part,n)
    if part=='dev'and task=='chars':x=x[:512];y=y[:512]
    losses=[];acc=[];norms=[];util=[]
    for xx,yy in zip(x.split(64),y.split(64)):
        p,_,a=model(xx,stats=norms,**kwargs)
        if a is not None:util.append(a)
        nll,corr=metrics(task,p,yy)
        losses.append(nll)
        acc.append(corr)
    nll=torch.cat(losses);corr=torch.cat(acc).float()
    assert torch.isfinite(nll).all() and torch.isfinite(torch.stack(norms)).all()
    i=(slice(0,n)if task=='pairs'else slice(32,None))
    nrm=torch.stack(norms)
    row=dict(n=len(nll),loss=nll[:,i].double().mean().item(),acc=corr[:,i].mean().item(),
             full_acc=corr[:,i].amin(1).mean().item(),all_loss=nll.double().mean().item(),
             first_loss=nll[:,:nll.shape[1]//2].double().mean().item(),tail_loss=nll[:,nll.shape[1]//2:].double().mean().item(),
             mean_batch_proposal_rms=nrm[:,0].mean().item(),peak_proposal_rms=nrm[:,1].max().item(),
             mean_batch_state_rms=nrm[:,2].mean().item(),peak_state_rms=nrm[:,3].max().item(),
             loads=torch.stack(util).mean(0).tolist() if util else [])
    if detail:return row,nll,corr
    return row
if __name__=='__main__':
    print(corpus()[-1],len(frozen()),panel('chars','test')[0].shape)
    for name,c in DESIGNS.items():
        net=Tiny(c,32,7)
        x,y=pairs(torch.Generator().manual_seed(17),4,8)
        with torch.no_grad():
            v=net(x)[0]
            for j in [0,3,7,14,15,16,20,30]:
                xp=x.clone()
                xp[:,j+1:]=(xp[:,j+1:]+7)%32
                diff=(net(xp)[0][:,:j+1]-v[:,:j+1]).abs().max()
                assert diff<2e-6,(name,j,diff)
            # A known noncausal operation is detected by the same suffix modification.
            assert (xp.float().mean(-1)!=x.float().mean(-1)).any()
            if c['s']:
                no=net(x,s=0)[0]
                assert torch.equal(v[:,:16],no[:,:16])
                assert not torch.equal(v[:,16:],no[:,16:])
        print(name,'causal',flush=True)
