"""Controlled two-window models. This is independent research code, not a reproduction of any released architecture."""
import os,math,hashlib,json,time,statistics,functools,copy
import torch
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
D=48
HEADS=4
def unit(x):
    return x*torch.rsqrt(x.square().mean(-1,keepdim=True)+1e-6)
def rms(x):return x.square().mean(-1).sqrt()
def default(**options):
    return dict(dict(a=2,s=0,memory=True,write=True,value=True,inject=True,sandwich=True,experts=False,distinct=False,wide=False),**options)
def chain(j):
    return default(memory=j>=1,write=j>=2,value=j>=3,inject=j>=4,sandwich=j>=5)
DESIGNS={**{k:chain(i)for i,k in enumerate(['last','mix','write','value','inject','full'])},
         'no_inject':default(inject=False),'moe':default(experts=True),'untied':default(experts=True,distinct=True),
         'wide':default(wide=True),'sleep_moe':default(experts=True,s=2),'sleep':default(s=2),
         'depth3':default(a=3),'sleep4':default(a=1,s=4),'once':default(a=1)}
def linear(a,b):return nn.Linear(a,b,bias=False)
def mlp(width):return nn.Sequential(linear(D,width),nn.GELU(),linear(width,D))
class Experts(nn.Module):
    def __init__(self):
        super().__init__()
        self.router=linear(D,4)
        self.units=nn.ModuleList(mlp(D) for _ in range(4))
    def forward(self,x):
        shape=x.shape;x=x.reshape(-1,D)
        logits=self.router(x)
        vals,ix=logits.topk(2,-1)
        weights=vals.softmax(-1)
        y=torch.zeros_like(x)
        # Only the selected experts run. Use unique token indices per expert.
        for k,expert in enumerate(self.units):
            row,col=torch.where(ix==k)
            y.index_add_(0,row,expert(x.index_select(0,row))*weights[row,col,None])
        frac=torch.bincount(ix.flatten(),minlength=4)/(2*x.shape[0])
        aux=4*(logits.softmax(-1).mean(0)*frac).sum()
        return y.reshape(shape),aux,frac.detach()
@functools.lru_cache(64)
def mask(n,prefix,causal):
    # A complete window may be used bidirectionally only when all its predictions are fixed.
    q=torch.arange(n)
    keys=torch.arange(-prefix,n)
    age=q[:,None]-keys[None,:]
    dist=age.abs()
    bias=-dist[None,:,:]*torch.tensor([1.,1/4,1/16,1/64])[:,None,None]
    return (bias.masked_fill(age<0,-torch.inf) if causal else bias).unsqueeze(0)
class Attention(nn.Module):
    def __init__(self):
        super().__init__()
        self.qkv=linear(D,3*D)
        self.proj=linear(D,D)
    @staticmethod
    def heads(x):
        return x.reshape(*x.shape[:-1],HEADS,D//HEADS).transpose(1,2)
    def forward(self,x,cache,causal,normalize):
        b,w,_=x.shape
        q,k,v=self.qkv(x).chunk(3,-1)
        if normalize:v=unit(v.reshape(b,w,HEADS,-1)).reshape(b,w,D)
        prev=cache[0].shape[1] if cache else 0
        if cache:k,v=torch.cat((cache[0],k),1),torch.cat((cache[1],v),1)
        y=F.scaled_dot_product_attention(self.heads(q),self.heads(k),self.heads(v),attn_mask=mask(w,prev,causal))
        return self.proj(y.transpose(1,2).reshape(b,w,D))
class Tiny(nn.Module):
    def __init__(self,cfg,vocab,seed):
        super().__init__()
        self.cfg=cfg
        torch.manual_seed(seed)
        self.emb=nn.Embedding(vocab,D)
        self.attn=Attention()
        self.head=linear(D,vocab)
        self.read=linear(D,D*2)
        self.pre=nn.RMSNorm(D,eps=1e-6)
        self.mid=nn.RMSNorm(D,eps=1e-6)
        self.final=nn.RMSNorm(D,eps=1e-6)
        self.cache_gate=nn.ModuleList(nn.Linear(2*D,D)for i in range(2))
        self.ff=mlp(D*2)
        if cfg['wide']:self.ff=mlp(D*4)
        if cfg['experts']:self.ff=Experts()
        if cfg['distinct']:
            assert cfg['a']==2 and cfg['s']==0
            # The matrices start equal to the shared core to isolate trainable untying.
            self.other=copy.deepcopy(self.attn)
        if cfg['inject']:
            self.injection=linear(D,D)
            nn.init.eye_(self.injection.weight)
        if cfg['memory']:
            self.score=linear(D,1)
            nn.init.zeros_(self.score.weight)
            self.beta=nn.Parameter(torch.tensor(0.0))
    def step(self,x,base,cache,causal,j,mem,metrics,stats):
        c=self.cfg
        h=x
        if j>0 and c['inject']:h=(x+self.injection(base))*(2**-0.5)
        mod=self.other if c['distinct'] and j==1 else self.attn
        h=h+mod(self.pre(h),cache,causal,c['value'])
        if c['sandwich']:h=unit(h)
        if c['experts']:
            y,aux,frac=self.ff(self.mid(h))
            metrics.append((aux,frac))
        else:y=self.ff(self.mid(h))
        proposal=h+y
        h=unit(proposal)if c['sandwich']else proposal
        if c['memory']:
            num,den=mem
            w=self.score(unit(h)).clamp(-8.,8.).exp()
            beta=self.beta.sigmoid()
            num=beta*num+w*(unit(h)if c['write']else h)
            den=beta*den+w
            out=num/den
            mem=(num,den)
        else:out=h
        if stats is not None:
            with torch.no_grad():
                stats.append(torch.stack((rms(proposal).mean(),rms(proposal).amax(),rms(out).mean(),rms(out).amax())))
        return out,mem
    def forward(self,x,a=None,s=None,stats=None,observer=None,use_sleep_mask=False):
        a=self.cfg['a'] if a is None else a
        s=self.cfg['s'] if s is None else s
        assert a>=1 and s>=0 and (not self.cfg['distinct']or(a==2 and s==0))
        metrics=[];pred=[];cache=None
        for prefix,ids in zip([True,False],x.chunk(2,dim=1)):
            state=base=self.emb(ids)
            mem=None
            if self.cfg['memory']:
                w=self.score(unit(base)).clamp(-8,8).exp()
                mem=(w*(unit(base) if self.cfg['write'] else base),w)
            for j in range(a):
                state,mem=self.step(state,base,cache,True,j,mem,metrics,stats)
            pred.append(self.head(self.final(state)))
            if not prefix:break
            # Shared outgoing cache is projected once per saved state. No data from the query window.
            cache=self.read(self.final(state)).chunk(2,-1)
            if observer is not None:cache=observer(0,cache,None,state,None)
            for j in range(s):
                old=state
                state,mem=self.step(state,base,None,use_sleep_mask,j+a,mem,metrics,stats)
                fresh=self.read(self.final(state)).chunk(2,-1)
                blended=tuple(f+(prev-f)*g(torch.cat((f,prev),-1)).sigmoid() for f,prev,g in zip(fresh,cache,self.cache_gate))
                cache=observer(j+1,blended,cache,state,old)if observer is not None else blended
        aux=sum(p[0]for p in metrics)/max(1,len(metrics))
        loads=torch.stack([p[1]for p in metrics]).mean(0) if metrics else None
        return torch.cat(pred,1),aux,loads
    def account(self):
        n=lambda m:sum(p.numel() for p in m.parameters())
        c=self.cfg
        return dict(parameters=n(self),one_attention=n(self.attn),all_feedforward=n(self.ff),
                    active_feedforward=n(self.ff)-(2*n(self.ff.units[0])if c['experts']else 0),
                    extra_attention=n(self.other)if c['distinct']else 0,
                    inactive_cache_gates=n(self.cache_gate) if c['s']==0 else 0,
                    applications=2*c['a']+c['s'])
if __name__=='__main__':
    for name,c in DESIGNS.items():
        m=Tiny(c,32,17)
        z=torch.randint(32,(16,32));t=time.process_time()
        for _ in range(4):
            m.zero_grad(set_to_none=True)
            pred,aux,loads=m(z);(pred.mean()+0.01*aux).backward()
        print(name,m.account()['parameters'],round((time.process_time()-t)/4,5),flush=True)
