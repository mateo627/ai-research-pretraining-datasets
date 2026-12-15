"""Verify published maps and all links without network access."""
from collections import Counter,defaultdict
import io,csv,zipfile,json,hashlib,re,argparse,sys
from pathlib import Path
import pyarrow.parquet as pq
from reader import HOME,mappings,load,paired

def check():
    for rec in (HOME/'SHA256SUMS.txt').read_text(encoding='ascii').splitlines():
        h,f=rec.split('  ',1)
        p=(HOME/f).resolve()
        assert p.is_relative_to(HOME)
        with p.open('rb')as b:assert hashlib.file_digest(b,'sha256').hexdigest()==h, f
def source_maps(A,dest):
    for k in load('source-maps.json'):
        subset=[r for r in A if r['kind']==k['kind']and r['release_rank']]
        subset.sort(key=lambda r:r['release_rank'])
        assert len(subset)==k['mappings']
        assert [r['release_rank']for r in subset]==list(range(1,len(subset)+1))
        assert len({r['lean3']for r in subset})==len(subset)
        fmt=lambda v:json.dumps(v,ensure_ascii=False)
        raw=('{'+',\n '.join(fmt(q['lean3'])+': '+fmt(q['lean4'])for q in subset)+'}\n').encode()
        assert len(raw)==k['bytes']
        assert hashlib.sha256(raw).hexdigest()==k['sha256']
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==k['blob']
        print('Reconstructed',k['file'],len(subset),k['sha256'])
        if dest:
            path=dest/Path(k['file']).name
            with path.open('xb')as target:target.write(raw)
def validate(opts):
    if not __debug__:raise RuntimeError("Use Python without -O")
    check()
    A=list(mappings())
    assert [r['id']for r in A]==list(range(1,len(A)+1))
    K=[(r['kind'],r['lean3'],r['lean4'])for r in A]
    assert K==sorted(set(K))
    if opts.restore:opts.restore.mkdir(parents=True,exist_ok=False)
    source_maps(A,opts.restore)
    left=Counter((k,a)for k,a,b in K)
    right=Counter((k,b)for k,a,b in K if b!='[anonymous]')
    official=Counter((r['kind'],r['lean4'])for r in A if r['release_rank']and r['lean4']!='[anonymous]')
    D=pq.read_table(HOME/'source-files.parquet').to_pylist()
    files={(r['edition'],r['file']):r for r in D}
    assert len(files)==len(D)
    covered=Counter();by_file=Counter();keys=set()
    for b in pq.ParquetFile(HOME/'anchors.parquet').iter_batches(batch_size=8192):
        for e in b.to_pylist():
            x=(e['edition'],e['file']);j=e['id']
            assert x in files and 1<=j<=len(A) and e['line']>0
            assert (x,e['line']) not in keys
            keys.add((x,e['line']))
            r=A[j-1]
            if r['kind']=='module':
                assert r['lean4']==files[x]['path'].removesuffix('.lean').replace('/','.')
            if e['historical_commit']:assert re.fullmatch('[a-f0-9]{40}',e['historical_commit'])
            covered[j,e['edition']]+=1;by_file[x]+=1
    assert all(r['events']==by_file[x]for x,r in files.items())
    subset=[];counts=Counter();topics=Counter()
    for r in A:
        j=r['id'];k=r['kind'];a=r['lean3'];b=r['lean4']
        assert k in ('name','module')and a and b and r['domain']and r['subdomain']
        assert r['targets']==left[k,a]and r['sources']==right[k,b]and r['release_sources']==official[k,b]
        assert all(r[t]==covered[j,t]for t in ['eol','release','generated'])
        if r['release_rank']:assert r['role']=='published'
        else:assert r['eol']+r['release']+r['generated']>0
        assert r['candidate']==(r['split']!='other')
        if r['candidate']:
            assert k=='name' and r['link']=='unique' and r['release_sources']==1
            assert r['hf3_matches']==1==r['hf4_matches']and r['eol'] and r['release_rank']
            assert not b.endswith('ₓ')and b!='[anonymous]'
            assert r['component']>0
            for t in ('3','4'):
                assert r['hf'+t+'_row']>0 and r['hf'+t+'_kind']in ('lemma','theorem') and r['hf'+t+'_path']
            subset.append(r);counts[r['split']]+=1
        topics[k,r['domain'],r['subdomain'],r['role'],r['split']]+=1
    with (HOME/'topics.csv').open(encoding='utf-8-sig',newline='')as f:
        raw=list(csv.DictReader(f))
    assert len(topics)==len(raw)
    assert topics=={(u['kind'],u['domain'],u['subdomain'],u['role'],u['split']):int(u['count']) for u in raw}
    for field in ('lean3','lean4','hf3_row','hf4_row','hf3_path','hf4_path','component'):
        bucket=defaultdict(set)
        for r in subset:bucket[r[field]].add(r['split'])
        assert max(map(len,bucket.values()))==1
        if field in ('lean3','lean4','hf3_row','hf4_row'):assert len(bucket)==len(subset)
    assert counts=={'train':62949,'validation':7869,'test':7869}
    print('Rows',len(A),'line references',len(keys),'theorem candidates',len(subset),dict(counts),flush=True)
    from reader import filtered
    flags={}
    total=Counter()
    sums=defaultdict(Counter)
    with (HOME/'candidate-flags.csv').open(encoding='utf-8',newline='')as f:
        for record in csv.DictReader(f):
            ident=int(record.pop('id'));split=record.pop('split')
            assert ident not in flags and set(record.values())<={'0','1'}
            v=Counter({k:int(b)for k,b in record.items()})
            assert v['target_exclusive']==int(v['target_parsed']and not any(v[x+'_other_split']for x in ('goal','proof','statement')))
            assert v['target_fresh']==int(split!='train'and v['target_parsed']and not any(v[x+'_in_train']for x in ('goal','proof','statement')))
            flags[ident]=(split,v)
    assert len(flags)==len(subset)
    for q in subset:
        split,v=flags[q['id']]
        assert split==q['split']
        for name in ('All',q['domain']):
            sums[split,name].update(v);sums[split,name]['rows']+=1
    with (HOME/'copy-split-audit.csv').open(encoding='utf-8',newline='')as f:
        for r in csv.DictReader(f):
            key=(r.pop('split'),r.pop('domain'))
            assert dict(sums.pop(key))=={k:int(n)for k,n in r.items()}
    assert not sums
    assert [len(filtered(s,'exclusive'))for s in ('train','validation','test')]==[52891,6475,6318]
    assert [len(filtered(s,'fresh'))for s in ('validation','test')]==[6502,6342]
    print('Text screens and candidate IDs reconcile.',flush=True)
    if opts.source3:
        ok=0;equal=Counter()
        for item in paired(opts.source3,opts.source4,subset):
            l,r=item['source'],item['target']
            for s in l,r:
                assert s['statement'].strip() and s['proof'].strip()
                assert not re.search(r'\b(?:sorry|admit|sorryAx|axiom)\b',s['statement']+'\n'+s['proof'])
            for k in ('statement','proof'):
                if l[k]==r[k]:equal[k]+=1
            ok+=1
        assert ok==len(subset)
        print('Actual rows checked',ok,'Equal fields',dict(equal))
        import tempfile
        import port_checks
        with tempfile.TemporaryDirectory()as temp:
            result=Path(temp)
            port_checks.run(opts.source3,opts.source4,result)
            for name in ('candidate-flags.csv','copy-split-audit.csv'):
                assert (result/name).read_bytes()==(HOME/name).read_bytes()
        print('Recomputed split screens from both input files.',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--restore',type=Path,help='New directory for the original two JSON maps')
    ap.add_argument('--source3',type=Path)
    ap.add_argument('--source4',type=Path)
    opts=ap.parse_args()
    if bool(opts.source3)!=bool(opts.source4):ap.error('Provide both HF sources')
    validate(opts)
