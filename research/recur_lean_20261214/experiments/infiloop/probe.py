"""Independent CPU checkpoint probe. See PLAN.md. Run with --out in a clean directory."""
from pathlib import Path
import hashlib, csv, time, json, os, sys, argparse, types
from hardware import check

def sha(x):return hashlib.sha256(x).hexdigest()
def dump(p, obj):
    f=p.with_suffix('.tmp')
    f.write_text(json.dumps(obj,separators=(',',':'))+'\n')
    os.replace(f,p)
def got(p):return json.loads(p.read_text())

def select():
    # Only keep the 96 smallest distinct keys. Same key means same board (hash ties use ASCII).
    d={}
    with open('test.csv',encoding='ascii') as f:
        cutoff=None
        for idx,r in enumerate(csv.DictReader(f)):
            q=r['question']
            if len(q)!=81 or set(q)-set('.123456789'):raise ValueError(idx)
            k=(sha(b'RECUR-InfiLoop-2610.11570-v1|'+q.encode()),q)
            if (cutoff is None or k<cutoff) and k not in d:
                d[k]=(idx,q,r['answer'])
                if len(d)>96: del d[max(d)]
                if len(d)==96:cutoff=max(d)
    assert idx+1==422786,(idx+1)
    return [(k[0],*d[k]) for k in sorted(d)]
def valid(p,x):
    # Tokens 2 through 10 represent digits 1 through 9, 1 is a blank.
    if any(i!=1 and j!=i for j,i in zip(p,x)):return False
    digits=set(range(2,11))
    if any(set(p[9*i:9*i+9])!=digits or set(p[i::9])!=digits for i in range(9)):return False
    return all({p[a+b] for b in (0,1,2,9,10,11,18,19,20)}==digits for a in (0,3,6,27,30,33,54,57,60))
def pack(x):return [int(n)+1 for n in x.replace('.','0')]
def save_point(k,p):
    x,y=X[k],Y[k]
    bit=lambda it:sum(1<<i for i,z in enumerate(it) if z)
    mask=bit(i==j and c==1 for i,j,c in zip(y,p,x))
    bad=sum(i!=j and c!=1 for i,j,c in zip(y,p,x))
    exact=(p==y)
    accepted=valid(p,x)
    assert not exact or accepted
    return [int(exact),int(accepted),bad,hex(mask)]
def build(mode):
    net=InfiLoop(Config(**cp['config']),dtype=(torch.float32 if mode=='fp32' else torch.bfloat16))
    net.load_state_dict(cp['model'],strict=True)
    net.eval()
    net.config.h_cycles=1
    net.config.l_cycles=12
    assert net.config.layers==2
    for obj in [net.inner,net.outer]:
        if mode=='last':obj.forward=types.MethodType(lambda self,x,mem:(x,mem),obj)
        if mode=='decay':obj.weight.zero_()
    return net
def precision(mode):
    return torch.autocast('cpu',dtype=torch.bfloat16,enabled=mode!='fp32')
def track(mode,n,steps):
    net=build(mode)
    for start in range(0,n,8):
        dest=out/f'{mode}_{start:02d}.json'
        batch=list(range(start,min(n,start+8)))
        x=torch.tensor([X[k] for k in batch],dtype=torch.long)
        state=None
        points=[[] for _ in batch]
        required=steps if start==0 else 72
        prev=got(dest) if dest.exists() else None
        if prev and len(prev['rows'][0])>=required:continue
        t0=time.process_time()
        with precision(mode):
            for j in range(1,required+1):
                v,state=net(x,state)
                assert torch.isfinite(v).all() and all(torch.isfinite(y).all() for y in state)
                for row,k,p in zip(points,batch,v.argmax(-1).tolist()):row.append(save_point(k,p))
                if j in (1,18,36,72,144,288,480,720,960) or j%96==0:
                    mem=sum(t.numel()*t.element_size() for t in state)//len(batch)
                    cpu=round(time.process_time()-t0,4)
                    if prev and j==len(prev['rows'][0]): assert prev['rows']==points
                    if not prev or j>=len(prev['rows'][0]):
                        dump(dest,dict(rows=points,batch=batch,cycle=j,bytes_per_state=mem,cpu=cpu,mode=mode))
                    print(mode,start,j,'right',sum(row[-1][0] for row in points),'valid',sum(row[-1][1] for row in points),'bytes',mem,'cpu',cpu,flush=True)
def adaptive():
    net=build('adaptive')
    configs=got(Path('src/sudoku/depths.json'))
    assert len(configs)==39
    ids=list(range(8))
    allrows=[]
    for i,d in enumerate(configs):
        if not ids:break
        dest=out/f'adaptive_{i:02d}.json'
        assert set(d)=={'h_cycles','l_cycles','segments'} and all(type(v) is int and v>0 for v in d.values())
        if not dest.exists():
            t0=time.process_time()
            x=torch.tensor([X[k] for k in ids],dtype=torch.long)
            net.config.h_cycles,net.config.l_cycles=d['h_cycles'],d['l_cycles']
            state=None
            with precision('adaptive'):
                for _ in range(d['segments']):v,state=net(x,state)
            assert torch.isfinite(v).all() and all(torch.isfinite(y).all() for y in state)
            rows=[save_point(k,p) for k,p in zip(ids,v.argmax(-1).tolist())]
            dump(dest,dict(rows=rows,batch=ids,depth=d,cpu=round(time.process_time()-t0,4)))
        rec=got(dest)
        assert rec['batch']==ids and rec['depth']==d
        # Filter exclusively by validity, never by comparison with the answer.
        ids=[k for k,r in zip(ids,rec['rows']) if r[1]==0]
        allrows.append(rec)
        print('adaptive',i,'remaining',ids,rec['cpu'],flush=True)
    dump(out/'adaptive.json',allrows)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('modes',nargs='*',default=['full','last','decay','adaptive','long','fp32'])
    ap.add_argument('--out',type=Path,default=Path('/out'))
    args=ap.parse_args()
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    check('model.pt','ebcbffccb44a2dbf907454a5b2b183c12e114cc2dd0ec4aa2c44ab919394286a')
    check('test.csv','a2fd52aea23d331d5b4ee723c856236e838a9fb9a70e66f4e0e0cf26c338c6a8')
    b=Path('src/sudoku/model.py').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='ac95d1f488648991b400fd652096c218124d093b'
    cases=select()
    X=[pack(q) for h,i,q,s in cases]
    Y=[pack(s) for h,i,q,s in cases]
    assert len(cases)==96 and all(len(y)==81 and valid(y,x) for x,y in zip(X,Y))
    dump(out/'cases.json',[dict(rank=k,row=i,key=h,blanks=q.count('.'))for k,(h,i,q,s)in enumerate(cases)])
    import torch
    from src.sudoku.model import Config,InfiLoop
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.manual_seed(261011570)
    torch.use_deterministic_algorithms(True)
    cp=torch.load('model.pt',map_location='cpu',weights_only=True)
    print('cpu',torch.__version__,cp['step'],len(cases),flush=True)
    with torch.no_grad():
        for mode in args.modes:
            if mode=='adaptive':adaptive()
            elif mode=='long':track('full',8,960)
            elif mode in ('full','last','decay','fp32'):track(mode,96 if mode=='full' else 8 if mode=='fp32' else 24,72)
            else:raise ValueError(mode)
    print('complete',args.modes)
