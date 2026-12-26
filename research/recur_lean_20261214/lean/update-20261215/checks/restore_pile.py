"""Verify the compact Lean 3 corpus and optionally reconstruct publisher records from six pinned GitHub source trees."""
from pathlib import Path,PurePosixPath
from collections import Counter
import argparse,csv,hashlib,json,re,tarfile,urllib.request,io
ROOT=Path(__file__).resolve().parent
PINNED={
 'mathlib':('mathlib3','63138639ca195344ae96aa77f3a02b90a3ac5c68'),
 'liquid':('lean-liquid','9701fc4a29514852b599e9732c2409f34153ce2a'),
 'sphere-eversion':('sphere-eversion','cb378966c3c02d9e4ee83040d20c51782fa351ae'),
 'lftcm':('lftcm2020','8b9f7c47b546227b7b6c877315e45eaccc2a0d70'),
 'perfectoid':('lean-perfectoid-spaces','95a6520ce578b30a80b4c36e36ab2d559a842690'),
 'mathzoo':('mathzoo','87e9b492daeb929838706942aaa2437621b34a0e')}
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def canonical(d):return json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def from_release(k):
    """Read src/*.lean only into memory. Never extract an archive or run its contents."""
    name,rev=PINNED[k]
    url=f'https://codeload.github.com/leanprover-community/{name}/tar.gz/{rev}'
    d={};n=0
    with urllib.request.urlopen(url,timeout=120)as s,tarfile.open(fileobj=s,mode='r|gz')as z:
        for item in z:
            if not item.isfile()or not item.name.endswith('.lean'):continue
            p=PurePosixPath(item.name)
            if len(p.parts)<3 or p.parts[1]!='src' or '..' in p.parts:continue
            key='/'.join(p.parts[1:])
            n+=item.size
            need(0<=item.size<=16000000 and n<=90000000 and key not in d,'archive bounds')
            with z.extractfile(item)as f:d[key]=f.read()
    return d
def check(root=ROOT,source=None,output=None):
    manifest=json.loads((root/'manifest.json').read_bytes())
    with (root/'rows.jsonl').open('rb')as f:rows=[json.loads(s)for s in f]
    need(len(rows)==manifest['lean_records'],'record count')
    seen=set();where=set();files=set();by_project=Counter();by_split=Counter();embeds={};matched=0
    for k,(repo,rev)in PINNED.items():
        m=manifest['libraries'][k];need(m['repo']=='leanprover-community/'+repo and m['commit']==rev,k)
        paths=[r for r in rows if r['project']==k]
        tree=source(k)if source else None
        for r in paths:
            file=r['path'];anchor=(r['shard'],r['line']);digest=r['sha256']
            pp=PurePosixPath(file)
            need(not pp.is_absolute()and pp.parts[0]=='src' and '..'not in pp.parts and file.endswith('.lean'),file)
            need(anchor not in where and (k,file)not in files,'duplicate row or path')
            where.add(anchor);files.add((k,file))
            need(1<=r['line']<=manifest['shards'][r['shard']]['input_records'],anchor)
            need(r['shard'].split('/')[0]==r['split'],'split')
            by_project[k]+=1;by_split[r['split']]+=1
            if r['embedded']:
                need(re.fullmatch('[a-f0-9]{64}',digest)and digest not in embeds,'stored hash')
                blob=(root/'modules'/(digest+'.lean')).read_bytes()
                embeds[digest]=blob
            else:blob=None
            if tree is not None:
                original=tree[file]
                if blob is not None:need(blob==original,file)
                blob=original
            if blob is not None:
                need(sha(blob)==digest and oid(blob)==r['git_blob'] and len(blob)==r['bytes'],file)
                need(r['transform']in ('identity','universal newlines'),'transform')
                val=blob if r['transform']=='identity'else blob.replace(b'\r\n',b'\n').replace(b'\r',b'\n')
                need(sha(val)==r['payload_sha256'],file)
                row=dict(text=val.decode('utf-8'),meta={'subset_name':'curated','file':'formal/lean/'+k+'/'+file[4:]})
                need(sha(canonical(row))==r['row_sha256'],file)
                if output is not None:r['data']=row
                matched+=1
    need(len(files)==len(rows)and dict(by_project)==manifest['by_project']and dict(by_split)==manifest['by_split'],'project or split totals')
    need(len(embeds)==manifest['embedded'] and len(embeds)==len(list((root/'modules').glob('*.lean'))),'payload count')
    if output is not None:
        need(matched==len(rows),'Supply --fetch or --trees to restore every row')
        output.mkdir(parents=True,exist_ok=False)
        for part in sorted(by_split):
            need(part in ('train','test','dev','validation'),part)
            with (output/(part+'.jsonl')).open('xb')as f:
                for r in rows:
                    if r['split']==part:f.write(canonical(r['data'])+b'\n')
    return dict(rows=len(rows),verified_records=matched,embedded=len(embeds),by_split=dict(by_split))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument('--fetch',action='store_true',help='Read six fixed public GitHub source archives over HTTPS.')
    source.add_argument('--trees',type=Path,help='Path containing mathlib/src, liquid/src and the four other project source trees in the manifest.')
    parser.add_argument('--out',type=Path,help='Write one JSONL file per publisher split to a new directory.')
    args=parser.parse_args()
    def local(k):
        d=args.trees/k
        return {p.relative_to(d).as_posix():p.read_bytes()for p in (d/'src').rglob('*.lean')if p.is_file()and p.resolve().is_relative_to(d.resolve())}
    print(json.dumps(check(source=from_release if args.fetch else local if args.trees else None,output=args.out),indent=2))
if __name__=='__main__':main()
