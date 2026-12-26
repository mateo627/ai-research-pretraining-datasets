"""Read the fixed split, run each action without labels from other phases and audit the results."""
from prepare import *
from design import MENU,assign
C=json.loads((D/'candidates.json').read_text())
P=json.loads((D/'partition.json').read_text())
assert assign(C)==P and P['sha256']=='fc16f3a8ffa36e9dc2817e657497bb1b71c1eb53b665a8f06fe71d7127d3d8fb'
B={r['id']:r for r in C}
def compile_text(i,name,a):
    r=B[i]
    assert re.fullmatch('p[0-9]+',name)
    stmt='theorem '+name+' '+r['signature']+' := '
    return stmt+(r['original'] if a<0 else 'by '+MENU[a])
def run():
    d=D/'runs'; d.mkdir(exist_ok=True)
    def measure(group,ids,a):
        k=d/(group+'_'+str(a)+'.json')
        items=[('p'+str(i),compile_text(i,'p'+str(i),a)) for i in ids]
        key=h(js(items))
        if not k.exists():save(k,dict(key=key,rows=check(items)))
        r=json.loads(k.read_text())
        assert r['key']==key and len(r['rows'])==len(ids)
        for i,x in zip(ids,r['rows']):
            assert x['name']=='p'+str(i)
            if x['status']=='exceeded_wall_budget': raise RuntimeError((group,a,'interruption'))
        return r['rows']
    out={}
    for phase in ('D1','D2','E'):
        ids=[r['id'] for r in P['rows'] if r['phase']==phase]
        for a in range(len(MENU)):
            q=measure(phase,ids,a)
            for i,x in zip(ids,q):out[i,a]=x
            print(phase,a,len(ids),sum(int(x['success']) for x in q),time.strftime('%H:%M:%S'),flush=True)
        save(d/(phase+'.locked.json'),[dict(id=i,action=a,**out[i,a])for i in ids for a in range(len(MENU))])
    print('validating',len(out),flush=True)
    # No table value will be trusted solely because of a successful batch.
    corrections=[]
    for i in sorted(B):
        orig=measure('original_'+str(i),[i],-1)[0]
        assert not orig['success'] and orig['status'].startswith('error'),(i,orig)
        for a in range(len(MENU)):
            prev=out[i,a]
            if not prev['success']:continue
            single=measure('single_'+str(i),[i],a)[0]
            if not single['success'] or single['exit']!=0:
                corrections.append(dict(id=i,action=a,before=prev,isolated=single))
                prev['success']=False
        if i%4==0:print('checked',i,time.strftime('%H:%M:%S'),flush=True)
    winners=[(i,a)for (i,a),r in sorted(out.items())if r['success']]
    text=head
    matches={}
    for i,a in winners:
        name='p'+str(100*i+a)
        block=compile_text(i,name,a)
        assert block=='theorem '+name+' '+B[i]['signature']+' := by '+MENU[a]
        matches[name]=[i,a]
        text+=block+'\n#print axioms RCProbe.'+name+'\n\n'
    text+=tail
    lean=D/'Independents.lean'
    lean.write_text(text)
    with tempfile.TemporaryDirectory(dir=D)as tmp:
        t=Path(tmp)
        (t/lean.name).write_text(text)
        notes=[]
        for args in (['/lean/bin/lean','-j1','-M1100','-DmaxHeartbeats=40000','-o','Independents.olean',lean.name],['/lean/bin/leanchecker','-v','--fresh','Independents']):
            z=sp.run(cmd(t,args),stdin=sp.DEVNULL,stderr=sp.STDOUT,stdout=sp.PIPE,timeout=900)
            log=z.stdout.decode()
            kind=Path(args[0]).name
            (d/(kind+'.log')).write_text(log)
            assert z.returncode==0 and 'error:'not in log and 'sorry'not in log,log[-210:]
            if kind=='lean':
                ax={k:v.split(', ')for k,v in re.findall(r"'RCProbe\.(p[0-9]+)' depends on axioms: \[([^\]]+)\]",log)}
                for k in re.findall(r"'RCProbe\.(p[0-9]+)' does not depend on any axioms",log):ax[k]=[]
                assert set(matches)==set(ax) and all(set(v)<=A for v in ax.values())
            else:assert 'replaying Independents'in log
            notes.append(dict(tool=kind,command=args,log=h(log),exit=z.returncode))
        verification=dict(corrections=corrections,accepted=matches,axioms=ax,tests=notes,code=h(text),olean=h((t/'Independents.olean').read_bytes()),frozen=P['sha256'])
        save(D/'verification.json',verification)
    save(D/'matrix.json',[dict(**r,y=[int(out[r['id'],a]['success']) for a in range(8)])for r in P['rows']])
    print('complete',len(out),len(matches),len(corrections),time.strftime('%H:%M:%S'),flush=True)
if __name__=='__main__':run()
