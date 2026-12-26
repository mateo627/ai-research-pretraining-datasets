"""Read one historic compiler test. No Lean program or output file is executed."""
import argparse,json,hashlib,re,os,subprocess,sys
from pathlib import Path
def rows(tag):
    with Path(tag+'.jsonl').open(encoding='utf-8')as f:
        for line in f:yield json.loads(line)
def sha(b):return hashlib.sha256(b).hexdigest()
def retrieve(h,details,gitdirs):
    obj=details[h]
    if obj['member']:
        b=Path(obj['member']).read_bytes()
    else:
        oid=obj['git_blob']
        assert re.fullmatch('[a-f0-9]{40}',oid)
        for root in gitdirs:
            sub=subprocess.run(['git','--no-replace-objects','-c','core.hooksPath=/dev/null','-c','protocol.allow=never','cat-file','blob',oid],
             stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},timeout=15)
            if not sub.returncode:b=sub.stdout;break
        else:return None
    assert sha(b)==h and len(b)==obj['bytes']
    return b
def gather(case,details,dirs):
    return {k:retrieve(case[k+'_sha256'],details,dirs)for k in ('input','expected','arguments')if case[k+'_sha256']}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('id',help='Use case ID or --all with an output file',nargs='?')
    parser.add_argument('--repo',action='append',default=[],help='Trusted full local checkout or bare repository. Repeat for both histories.')
    parser.add_argument('--all',action='store_true',help='Read all cases')
    parser.add_argument('--out',type=Path,help='New file, JSON Lines with base64 text bytes')
    a=parser.parse_args()
    if a.all and (a.id or not a.out):parser.error('Use --all --out FILE or a single case ID')
    if not a.all and not a.id:parser.error('Supply a case ID')
    if a.out and a.out.exists():parser.error('Choose a new output file')
    objects={t['sha256']:t for t in rows('objects')};index=[c for c in rows('cases')if a.all or c['id']==a.id]
    if not index:parser.error('Unknown case')
    cache={};count=0;seen=set()
    for t in index:
        for k in ['input_sha256','expected_sha256','arguments_sha256']:
            h=t[k]
            if not h or h in seen:continue
            seen.add(h);cache[h]=retrieve(h,objects,a.repo)
            if cache[h]is None:
                count+=1
                if count<=6:print('Missing',h,'at',objects[h]['source'],file=sys.stderr)
    if count:raise SystemExit(f'{count} referenced objects missing. No output created.')
    if a.out:
        import base64
        with a.out.open('x',encoding='utf-8')as f:
            for t in index:
                by={k:base64.b64encode(cache[t[k+'_sha256']]).decode()for k in ('input','expected','arguments')if t[k+'_sha256']}
                f.write(json.dumps(dict(case=t,base64=by),ensure_ascii=False)+'\n')
        print(len(index),'pairs exported')
    else:
        for k in ('input','expected','arguments'):
            h=index[0][k+'_sha256']
            if h:print(k,repr(cache[h].decode('utf-8','replace')))
if __name__=='__main__':main()
