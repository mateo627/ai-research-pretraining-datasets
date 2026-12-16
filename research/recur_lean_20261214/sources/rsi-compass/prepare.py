"""Isolated proof selection on the training portion of a historical alignment."""
from pathlib import Path
import gzip,hashlib,json,re,os,subprocess as sp,tempfile,bisect,collections,sys,time
D=Path(__file__).resolve().parent
ROOT=Path(os.environ['C46']).resolve()
assert '4.36.0,' in sp.check_output([ROOT/'bin/lean','--version']).decode()
A={'propext','Classical.choice','Quot.sound'}
def h(a):return hashlib.sha256(a.encode() if isinstance(a,str) else a).hexdigest()
def js(r):return json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def save(p,r):
    t=p.with_suffix('.pending')
    t.write_text(js(r)+'\n')
    t.replace(p)
head='''import Std
set_option autoImplicit false
set_option linter.all false
namespace RCProbe
local notation "ℕ" => Nat
local notation "ℤ" => Int
'''
tail='end RCProbe\n'
def cmd(folder,args):
    return ['bwrap','--unshare-all','--die-with-parent','--new-session','--clearenv',
            '--ro-bind','/usr','/usr','--ro-bind','/lib','/lib','--ro-bind','/lib64','/lib64',
            '--ro-bind',str(ROOT),'/lean','--proc','/proc','--dev','/dev','--tmpfs','/tmp',
            '--bind',str(folder),'/data','--chdir','/data','--setenv','HOME','/tmp',
            '--setenv','LC_ALL','C.UTF-8','--setenv','PATH','/lean/bin:/usr/bin',
            '--setenv','LEAN_NUM_THREADS','1','--setenv','LEAN_PATH','/data',*args]
def check(blocks,timeout=270):
    t0=time.monotonic()
    parts=[head]; offsets=[]; line=head.count('\n')+1
    for name,block in blocks:
        offsets.append(line)
        part=block.rstrip()+'\n#print axioms RCProbe.'+name+'\n\n'
        line+=part.count('\n')
        parts.append(part)
    s=''.join(parts)+tail
    with tempfile.TemporaryDirectory(dir=D)as d:
        (Path(d)/'Trial.lean').write_text(s)
        args=['/lean/bin/lean','-M1100','-j1','-DautoImplicit=false','-DmaxErrors=10000','-DmaxHeartbeats=40000','Trial.lean']
        try:
            res=sp.run(cmd(d,args),stdin=sp.DEVNULL,stderr=sp.STDOUT,stdout=sp.PIPE,timeout=timeout)
        except sp.TimeoutExpired:
            if len(blocks)>1:
                p=len(blocks)//2
                return sum((check(z,timeout)for z in (blocks[:p],blocks[p:])),[])
            return [dict(name=blocks[0][0],success=False,status='exceeded_wall_budget',seconds=round(time.monotonic()-t0,3),source=h(s))]
    msg=res.stdout.decode(errors='replace')
    if res.returncode not in (0,1):raise RuntimeError((res.returncode,msg[-800:]))
    axioms={name:ax.split(', ') for name,ax in re.findall(r"'RCProbe\.(p[0-9]+)' depends on axioms: \[([^\]]+)\]",msg)}
    for name in re.findall(r"'RCProbe\.(p[0-9]+)' does not depend on any axioms",msg):
        axioms[name]=[]
    diag={}
    for it in re.finditer(r'(?m)^Trial\.lean:(\d+):\d+: (error(?:\([^)]+\))?|warning):\s*(.*)',msg):
        j=bisect.bisect_right(offsets,int(it[1]))-1
        if j<0:raise ValueError(it[0])
        if it[2].startswith('error') or 'sorry' in it[3]:
            diag.setdefault(j,it[2]+' '+it[3][:110])
    seconds=round(time.monotonic()-t0,3)
    return [dict(name=name,success=bool(name in axioms and j not in diag and set(axioms[name])<=A),
                 status=diag.get(j,'ok'if name in axioms else 'unresolved'),source=h(s),output=h(msg),
                 offset=offsets[j],seconds=seconds,exit=res.returncode,axioms=axioms.get(name))
            for j,(name,_)in enumerate(blocks)]
def entries(path):
    allowed=r'\b(Nat|Int|Bool|List|Option|String|Fin|Array|True|False|Prop|Type|Sum|And|Not|Or|Iff|Prod)\b|ℕ|ℤ'
    pairs=[]
    for line in gzip.open(path,'rt'):
        row=json.loads(line)
        if row['skip'] or row['split']!='train':continue
        st=row['v4']['statement']
        if len(st)>=310 or not re.search(allowed,st):continue
        name=re.match(r"([^\s({\[:⦃]+)(?=\s|:|\(|\{|⦃|\[)",st)
        sig=st[name.end():].strip()
        if re.search(r'--|/-|-/|\x60|#|;|:=|\b(?:import|open|set_option|section|command|attribute|syntax|macro|def|notation|unsafe|simp|by|where)\b',sig):continue
        depth=0;cut=None
        for k,c in enumerate(sig):
            if c in '([{⦃⟨':depth+=1
            if c in ')]}⦄⟩':depth-=1
            if c==':' and not depth:
                cut=k;break
        if cut is None:continue
        binders,body=sig[:cut].strip(),sig[cut+1:].strip()
        probe=('∀ '+binders+', ' if binders else '')+body
        pairs.append(dict(id=row['id'],component=row['component'],module=row['v4']['filename'],
                          symbol=row['lean4'],signature=sig,domain=row['domain'],subdomain=row['subdomain'],
                          original=row['v4']['proof'],probe=probe))
    return pairs
def run(inputs):
    d=D/'screen';d.mkdir(exist_ok=True)
    chosen=entries(inputs)
    print('eligible',len(chosen),h(Path(inputs).read_bytes()),h(js(chosen)),flush=True)
    def conduct(pool,stage,n):
        result=[]
        for start in range(0,len(pool),n):
            batch=pool[start:start+n]
            blocks=[]
            for r in batch:
                name='p'+str(r['id'])
                if stage=='signature':
                    b='def '+name+' : Prop := '+r['probe']
                else:
                    b='theorem '+name+' '+r['signature']+' := '+r['original']
                blocks.append((name,b))
            dst=d/f'{stage}{start:05d}.json'
            if not dst.exists():save(dst,dict(input=h(js(blocks)),out=check(blocks)))
            rec=json.loads(dst.read_text())
            assert rec['input']==h(js(blocks))and len(rec['out'])==len(blocks)
            for r,score in zip(batch,rec['out']):
                assert score['name']=='p'+str(r['id'])
                if stage=='signature'and score['success']:result.append(r)
                if stage=='original'and not score['success']and score['status'].startswith('error'):
                    result.append(dict(r,original_error=score['status'],original_check=score['source']))
            if start%(10*n)==0:print(stage,start,len(result),time.strftime('%H:%M:%S'),flush=True)
        print(stage,len(pool),len(result),time.strftime('%H:%M:%S'),flush=True)
        return result
    ok=conduct(chosen,'signature',160)
    failed=conduct(ok,'original',55)
    print('candidates',len(failed),len(set(r['module']for r in failed)),len(set(r['component']for r in failed)),flush=True)
    save(D/'candidates.json',failed)
if __name__=='__main__':run(sys.argv[1])
