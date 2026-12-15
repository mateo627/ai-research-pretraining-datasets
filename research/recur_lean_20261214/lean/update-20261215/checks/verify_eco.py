"""Verify EcoLib files, publisher totals, positional anchors and the benchmark crosswalk."""
import argparse,collections,csv,hashlib,io,json,re,tarfile,urllib.request
from pathlib import Path,PurePosixPath
from verify_sources import sha,need,verify,get
GH='eb12a59aad283a813c39bc58658819ca623f1501'
HF='9de5080fdb67c803303b3a30d825a3a24ad01d35'
def source_tree():
    url='https://codeload.github.com/jdhart81/ecolib/tar.gz/'+GH
    result={};n=0
    with urllib.request.urlopen(url,timeout=90)as inp,tarfile.open(mode='r|gz',fileobj=inp)as z:
        for f in z:
            if not f.isfile():continue
            p=PurePosixPath(f.name);key='/'.join(p.parts[1:])
            if not key.endswith('.lean'):continue
            n+=f.size
            need('..'not in p.parts and n<110000000 and f.size<8000000 and key not in result,key)
            with z.extractfile(f)as h:result[key]=h.read()
    return result
def audit(root,fetch=False,tree=None):
    root=Path(root).resolve();verify(root)
    def jsonl(p):return [json.loads(x)for x in get(root,p).splitlines()]
    def csvs(p):return list(csv.DictReader(io.StringIO(get(root,p).decode('utf-8-sig'))))
    info=json.loads(get(root,'ecology.json'));md=json.loads(get(root,'upstream/modules.json'));t=jsonl('upstream/theorems.jsonl')
    need(info['revision']==GH and info['benchmark_commit']==HF,'commits')
    mods={m['module']:m for m in md['modules']}
    headers={v['name']:v for v in t}
    need(len(mods)==len(md['modules'])==159 and len(headers)==len(t)==2624,'publisher names')
    files={m['path']:m for m in jsonl('modules.jsonl')}
    bymod=collections.Counter(m['module']for m in t if m['stated'])
    if fetch:tree=source_tree()
    available={}
    for k,m in mods.items():
        p=k.replace('.','/')+'.lean';q=files[p];v=q['member']
        need(q['sha256']==m['sha256']and bymod[k]==m['theorems'],k)
        if tree is not None:
            b=tree[p];need(sha(b)==m['sha256'],p)
            if v:need(b==get(root,v),p)
            available[k]=b.decode().splitlines()
        elif v:available[k]=get(root,v).decode().splitlines()
    locs=jsonl('anchor-map.jsonl');need(len(locs)==len(t),'anchors')
    seen=set();stated=0;anchored=0;risks=set()
    for a in locs:
        k=a['name'];need(k in headers and k not in seen,k);seen.add(k)
        r=headers[k];need(a['module']==r['module']and a['stated']==r['stated'],k)
        if a['benchmark_rows']:risks.add(k)
        if r['stated']:
            stated+=1
            need(a['line']>0 and a['column']>0 and re.fullmatch(r'[a-f0-9]{64}',a['type_sha256']),k)
            if a['module'] in available:
                s=available[a['module']][a['line']-1];anchored+=1
                need(s[a['column']-1:].startswith(a['local_name']),a['local_name'])
                need(a['local_name'].split('.')[-1]==k.split('.')[-1],k)
        else:need(a['line'] is None,k)
    need(stated==sum(bymod.values())==2009,'stated count')
    comp=jsonl('benchmark-crosswalk.jsonl');need(len(comp)==len(set(q['name']for q in comp))==449,'target count')
    cov=collections.Counter(v['match']for v in comp);need(dict(cov)==info['overlap'],'matches')
    need(len({q['task']for q in comp})==79,'tasks')
    idx={q['name']:q for q in locs}
    found=set()
    for row in comp:
        need(row['split']=='test'and row['exclude'] is True,row['name'])
        for k in row['signature_names']:
            need(idx[k]['type_sha256']==row['type_sha256'] and row['name']in idx[k]['benchmark_rows'],k);found.add(k)
        if row['direct_module']:
            k=row['target'];need(idx[k]['module']==row['direct_module'] and row['name']in idx[k]['benchmark_rows'],k);found.add(k)
    need(found==risks and len(risks)==info['linked_names'],'excluded names')
    need(sum(int(r['stated'])for r in csvs('ecology-topics.csv'))==2009,'topics')
    if fetch:
        for p,val in info['benchmark_sha256'].items():
            need(p in ('data/theorems.jsonl','data/theorems_extracted.jsonl'),p)
            url='https://huggingface.co/datasets/viridis-research/eco-lean-bench/resolve/'+HF+'/'+p
            with urllib.request.urlopen(url,timeout=90)as f:raw=f.read(4000000)
            need(sha(raw)==val,p)
            originals=[json.loads(x)for x in raw.splitlines()]
            for row in comp:
                if row['file']==p:
                    src=originals[row['line']-1]
                    need(src['name']==row['name'] and src['target']==row['target'] and src['task_id']==row['task'] and src['split']==row['split'],row['name'])
    return dict(modules=len(mods),publisher_stated=stated,source_modules_checked=len(available),source_headers_checked=anchored,targets=len(comp),matches=dict(cov),excluded_names=len(risks))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch',action='store_true',help='Check public GitHub modules and original HF benchmark coordinates.')
    print(json.dumps(audit(Path(__file__).parent,p.parse_args().fetch),indent=2))
