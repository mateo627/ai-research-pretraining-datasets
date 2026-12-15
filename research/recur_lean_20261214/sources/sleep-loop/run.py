from tasks import *
import argparse,json,random,sys,platform,tempfile
STEPS={'pairs':1536,'chars':1024}
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def dump(f,obj):
    f=f if type(f)!=str else Path(f)
    t=f.with_suffix('.partial')
    t.write_text(json.dumps(obj,allow_nan=False,indent=1)+'\n')
    os.replace(t,f)
def schedule(i,n):
    mx=0.002
    return mx*min(1.,(i+1)/70.)*(0.15+0.85*(1.+math.cos(math.pi*i/n))/2.)
def run(task,name,seed,root):
    cfg=DESIGNS[name]
    ident=dict(task=task,design=name,config=cfg,seed=seed,steps=STEPS[task],b=BATCH,d=D,
             files={p:digest(p)for p in ['tasks.py','blocks.py','run.py']},
             version=str(torch.__version__),python=platform.python_version())
    fname=root/f'{task}-{seed}-{name}.json'
    store=root/'weights'/(fname.stem+'.pt')
    partial=store.with_suffix('.partial')
    if fname.exists():
        run=json.loads(fname.read_text())
        assert run['design']==ident and (not store.exists()or digest(store)==run.get('checkpoint'))
        return
    net=Tiny(cfg,vocab(task),seed)
    opt=torch.optim.AdamW(net.parameters(),lr=0.002,betas=(.9,.98),weight_decay=.01,foreach=True)
    gen=torch.Generator().manual_seed(seed+700001)
    n=STEPS[task];start=0;total=0.;wall=0.
    trace=[];top_grad=0.;clipped=0;total_grad=0.;batches=hashlib.sha256()
    old=frozen() if task=='pairs' else set()
    if partial.exists():
        state=torch.load(partial,weights_only=True,map_location='cpu')
        assert state['design']==ident
        opt.load_state_dict(state['opt']);net.load_state_dict(state['model'])
        start,total,wall,trace,top_grad,clipped,total_grad=state['record']
        for _ in range(start):
            x,y=minibatch(task,gen)
            batches.update(x.numpy().tobytes());batches.update(y.numpy().tobytes())
        assert state['stream']==batches.hexdigest()
    t=time.process_time();w=time.monotonic()
    for i in range(start,n):
        x,y=minibatch(task,gen)
        if old:assert not (pair_ids(x)&old)
        batches.update(x.numpy().tobytes());batches.update(y.numpy().tobytes())
        opt.zero_grad(set_to_none=True)
        pred,balance,load=net(x)
        nll,corr=metrics(task,pred,y)
        loss=nll.mean()+0.01*balance
        loss.backward()
        grad=nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True).item()
        top_grad=max(grad,top_grad);clipped+=int(grad>1.);total_grad+=grad
        opt.param_groups[0]['lr']=schedule(i,n)
        opt.step()
        if (i+1)%128==0 or i==0:
            trace.append(dict(i=i+1,nll=nll.mean().item(),acc=corr.float().mean().item(),grad=grad))
        if (i+1)%256==0 and i+1<n:
            temp=partial.with_suffix('.writing')
            torch.save(dict(model=net.state_dict(),opt=opt.state_dict(),design=ident,stream=batches.hexdigest(),
                      record=[i+1,total+time.process_time()-t,wall+time.monotonic()-w,trace,top_grad,clipped,total_grad]),temp)
            os.replace(temp,partial)
    total+=time.process_time()-t;wall+=time.monotonic()-w
    net.eval()
    test=evaluate(net,task)
    dev=evaluate(net,task,'dev')
    lengths={str(k):evaluate(net,task,n=k)for k in (4,12)} if task=='pairs' else {}
    tail={}
    if not cfg['distinct'] and name in ('last','mix','full','moe','sleep','sleep_moe','sleep4','depth3'):
        for dep in (4,8):
            tail[str(dep)]=evaluate(net,task,a=dep)
    tmp=store.with_suffix('.working')
    torch.save(net.state_dict(),tmp);os.replace(tmp,store)
    row=dict(design=ident,train_cpu=total,train_wall=wall,grad_peak=top_grad,grad_mean=total_grad/n,clipped=clipped,
             account=net.account(),train_stream=batches.hexdigest(),trace=trace,test=test,dev=dev,
             extra_lengths=lengths,extra_depths=tail,checkpoint=digest(store))
    dump(fname,row)
    assert json.loads(fname.read_text())['train_stream']==batches.hexdigest()
    partial.unlink(missing_ok=True)
    print(task,seed,name,'cpu',round(total,1),'wall',round(wall,1),'acc',round(test['acc'],4),'nll',round(test['loss'],4),time.strftime('%H:%M:%S'),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--dir',type=Path,default=Path('out'))
    ap.add_argument('--seeds',type=int,nargs='+',default=list(SEEDS))
    ap.add_argument('--arms',nargs='+',default=list(DESIGNS))
    ap.add_argument('--tasks',nargs='+',default=['pairs','chars'])
    a=ap.parse_args()
    (a.dir/'weights').mkdir(parents=True,exist_ok=True)
    for seed in a.seeds:
        for task in a.tasks:
            keys=list(a.arms)
            random.Random(808+seed).shuffle(keys)
            for name in keys:run(task,name,seed,a.dir)
