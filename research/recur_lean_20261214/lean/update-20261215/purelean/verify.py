"""Check an extracted PureLean index against all of its original payload ZIPs."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,zipfile
from collections import Counter
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
import pure_key,proof_key2

HERE=Path(__file__).resolve().parent
def read(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))
def csvrows(name):
    with (HERE/name).open(encoding="utf-8-sig",newline="")as fp:
        return list(csv.DictReader(fp))
def digest(buf):
    return hashlib.sha256(buf).digest()
def checksum(path):
    with path.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def check_index():
    sums=(HERE/'SHA256SUMS.txt').read_text(encoding='ascii')
    n=0
    for line in sums.splitlines():
        h,k=line.split('  ',1)
        assert len(h)==64 and (HERE/k).resolve().is_relative_to(HERE)
        assert checksum(HERE/k)==h, k
        n+=1
    print(f'Confirmed {n} index files.',flush=True)
def check_map():
    src=read('sources.json')
    data=pq.read_table(HERE/'occurrences.parquet',use_threads=False).combine_chunks()
    pos={k:data[k].to_numpy()for k in data.column_names if k!='sha256'}
    N=len(data)
    assert sum(s['input_rows']for s in src)==N
    assert not data['sha256'].null_count
    assert data['sha256'].type.byte_width==32
    whole=data['sha256'].chunk(0)
    raw=np.frombuffer(whole.buffers()[-1],dtype='V32',count=N,offset=whole.offset*32)
    first=pos['first_match'];kept=pos['included_row'];why=pos['reason']
    legend=['included','earlier_archive','exact_copy','format_variant','validation_content','name_variant','upstream_proof','proof_variant']
    assert np.array_equal(pos['row'],np.arange(1,N+1))
    assert np.all(why<len(legend)) and np.all(first<=pos['row']) and np.all(kept<=pos['row'])
    start=0
    for k,s in enumerate(src):
        end=start+s['input_rows']
        assert k==s['source']and start+1==s['first_id']
        assert np.all(pos['source'][start:end]==k)
        assert np.array_equal(pos['source_row'][start:end],np.arange(1,end-start+1))
        assert all(s[label]==np.count_nonzero(why[start:end]==j)for j,label in enumerate(legend))
        assert np.count_nonzero(kept[start:end]==0)==s['unavailable_representative']
        start=end
    assert start==N
    assert np.array_equal(why==0,kept==pos['row'])
    assert np.array_equal(np.isin(why,[1,6]),first==0)
    assert np.all(kept[why==4]==0)
    assert np.array_equal(kept[first[first>0]-1],kept[first>0])
    assert np.all(why[kept[kept>0]-1]==0)
    for k in [2,3,5,7]:assert np.all(first[why==k]<pos['row'][why==k])
    exact=why==2
    assert np.all(why[first[exact]-1]!=2)
    assert np.array_equal(raw[first[exact]-1],raw[exact])
    assert np.unique(raw[~exact]).size==np.count_nonzero(~exact)
    old=csvrows('earlier-links.csv')
    assert {int(r['row'])for r in old if r['action']=='omit'}==set(np.flatnonzero(why==1)+1)
    assert all((int(r['row'])<=3120)==bool(int(r['reserved'])) and r['action']=='omit'for r in old)
    ref={r['reference']for r in csvrows('overlap-references.csv')}
    seen=set()
    for r in csvrows('overlap-links.csv'):
        j=int(r['row'])-1
        assert r['reference'] in ref and (why[j]==0)==bool(int(r['included']))
        if r['method']=='validation_record':
            assert why[j]==4
            seen.add(j)
    assert seen==set(np.flatnonzero(why==4))
    print(f'Confirmed {N:,} source mappings and {len(seen):,} full validation exclusions.',flush=True)
    return pos,raw,{bytes.fromhex(x['single_proof_sha256'])for x in old}
def check_history(folder,why):
    spec=read('history.json')
    fn=folder/spec['archive']
    assert fn.stat().st_size==spec['bytes']and checksum(fn)==spec['sha256']
    positions=np.flatnonzero(why==6)+1
    assert len(positions)==spec['rows']
    index=csvrows('upstream.csv')
    n=len(index)
    assert [int(t['source'])for t in index]==list(range(1,n+1))
    assert len({(d['repository'],d['path'])for d in index})==n
    for t in index:
        assert len(t['sha256'])==64 and len(t['revision'])==40
        m=[int(t[k])for k in ['rows','rendered','isolated','hits','distinct','assigned']]
        assert m==sorted(m,reverse=True)
    assert sum(int(t['assigned'])for t in index)==len(positions)
    found=set();count=Counter();used=set();pos=0
    with zipfile.ZipFile(fn)as z:
        assert len(z.namelist())==len(set(z.namelist()))and z.testzip()is None
        sums=dict(line.split('  ',1)[::-1]for line in z.read('SHA256SUMS.txt').decode().splitlines())
        assert set(sums)==set(z.namelist())-{'SHA256SUMS.txt'}
        for f,h in sums.items():
            assert digest(z.read(f)).hex()==h
        for k in ['upstream.csv','pure_key.py','proof_key2.py']:
            assert z.read(k)==(HERE/k).read_bytes()
        q=pq.ParquetFile(io.BytesIO(z.read('linked-proofs.parquet')))
        assert q.metadata.num_rows==len(positions)
        for b in q.iter_batches(batch_size=8192,use_threads=False):
            assert np.array_equal(b.column('row').to_numpy(),positions[pos:pos+len(b)])
            pos+=len(b)
            for j in b.to_pylist():
                k=j['source'];r=j['source_row'];h=j['proof_key']
                assert 1<=k<=n and 1<=r<=int(index[k-1]['rows'])
                assert 1<=j['matching_files']<=1+n-k and j['method']
                assert h not in found and len(h)==32
                key=(k<<32)+r
                assert key not in used
                used.add(key);found.add(h);count[k]+=1
    assert pos==len(positions)
    assert all(count[i]==int(t['assigned'])for i,t in enumerate(index,1))
    print(f'Confirmed {pos:,} distinct upstream links across {n} screened files.',flush=True)
    return found

def validate(folder):
    assert __debug__,'Run without -O'
    check_index()
    pos,raw,earlier=check_map()
    why=pos['reason']
    upstream=check_history(folder,why); strict=set()
    expected=np.flatnonzero(why==0)
    files=read('files.json');parts=csvrows('volumes.csv')
    assert len({a['file'] for a in files})==len(files)
    assert set(v['archive']for v in parts)==set(a['archive']for a in files)
    idx=0;counts=Counter();distinct=set();single=set();reserved=set();unresolved=0
    for v in parts:
        fn=folder/v['archive']
        assert fn.stat().st_size==int(v['bytes']) and checksum(fn)==v['sha256'],v['archive']
        entries=[f for f in files if f['archive']==v['archive']]
        assert len(entries)==int(v['files'])and sum(f['count']for f in entries)==int(v['rows'])
        with zipfile.ZipFile(fn)as z:
            assert len(z.namelist())==len(set(z.namelist())) and z.testzip()is None
            sums=dict(line.split('  ',1)[::-1]for line in z.read('SHA256SUMS.txt').decode().splitlines())
            assert set(sums)==set(z.namelist())-{'SHA256SUMS.txt'}
            assert {i for i in sums if i.endswith('.parquet')}=={d['file']for d in entries}
            for f,h in sums.items():
                if not f.endswith('.parquet'):assert digest(z.read(f)).hex()==h
            for d in entries:
                payload=z.read(d['file'])
                assert len(payload)==d['bytes']and digest(payload).hex()==d['sha256']==sums[d['file']]
                pqf=pq.ParquetFile(io.BytesIO(payload))
                assert pqf.metadata.num_rows==d['count']
                uses=Counter();review=Counter();topics=Counter()
                for b in pqf.iter_batches(batch_size=2048,use_threads=False):
                    ids=b.column('row').to_numpy()-1
                    assert np.array_equal(ids,expected[idx:idx+len(b)])
                    assert np.array_equal(pos['source'][ids],b.column('source').to_numpy())
                    assert np.array_equal(pos['source_row'][ids],b.column('source_row').to_numpy())
                    idx+=len(b)
                    for r in b.to_pylist():
                        i=r['row']-1
                        assert r['source']==d['source']and r['subset']==d['subset']
                        if r['text'] is None:
                            assert isinstance(r['statement'],str)and isinstance(r['proof'],str)
                            s=r['statement']+r['proof']
                        else:
                            assert r['statement']is None and r['proof']is None
                            s=r['text']
                        assert digest(s.encode())==bytes(raw[i])
                        vkey=pure_key.key(s)
                        if vkey is not None:
                            assert vkey not in single
                            assert vkey not in earlier
                            single.add(vkey)
                        ukey=proof_key2.digest(s)
                        if ukey is not None:
                            assert ukey not in upstream and ukey not in strict
                            strict.add(ukey)
                        g=r['goal_group'];p=r['use'];t=r['review']
                        if r['subset'].startswith('validation'):
                            assert i<3120 and p=='validation'and 'validation'in t.split('|')
                            if g is not None:reserved.add(g)
                        elif p=='review':
                            assert t!='unflagged'
                            if g is not None and ('overlap'in t or 'benchmark'in t or 'earlier_goal'in t or 'validation'in t):reserved.add(g)
                        else:
                            assert t=='unflagged'
                            if g is None:assert p=='context'
                            elif g in distinct:assert p=='alternative'
                            else:
                                assert p=='first_goal'
                                distinct.add(g)
                        assert r['domain'] and r['subdomain']
                        unresolved+=int(r['subdomain']=='Unresolved topic')
                        uses[p]+=1;review[t]+=1;topics[r['domain'],r['subdomain']]+=1
                assert uses==d['use'] and review==d['review']
                assert topics=={(j['domain'],j['subdomain']):j['count']for j in d['topics']}
                counts.update(uses)
        print(fn.name,idx,flush=True)
    assert idx==len(expected)and counts==read('use.json')
    assert not (reserved&distinct)
    print(json.dumps(dict(rows=idx,uses=dict(counts),unresolved=unresolved,single_keys=len(single),reconstructed_keys=len(strict),upstream_links=len(upstream),first_goal_groups=len(distinct),reserved_overlap=0),indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip_folder',type=Path,help='Folder of the unmodified data volume ZIP files')
    validate(parser.parse_args().zip_folder)
