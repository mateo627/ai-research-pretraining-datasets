"""Check the historical direct-output selection and look up an individual pair with standard Python."""
import csv,hashlib,json,sys,collections
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def casehash(h):
    return sha('|'.join([h['input_sha256'],h['expected_sha256'],h['arguments_sha256'],'','']).encode())
def jsonrows(p):return [json.loads(i)for i in Path(p+'.jsonl').read_text(encoding='utf-8').splitlines()]
def csvrows(p):
    with Path(p+'.csv').open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def main(which=None):
    for line in Path('SHA256SUMS.txt').read_text().splitlines():
        digest,name=line.split('  ',1);assert sha(Path(name).read_bytes())==digest
    cases=jsonrows('cases');refs=jsonrows('locations')
    obj={v['sha256']:v for v in jsonrows('objects')}
    commits={(r['key'],int(r['step'])):r for r in csvrows('commits')}
    counts=collections.Counter(p['id']for p in refs);ids={r['id']for r in cases}
    assert ids==set(counts)and len(ids)==len(cases)==len({casehash(r)for r in cases})
    data={};urls={}
    for h,row in obj.items():
        if row['member']:
            b=Path(row['member']).read_bytes()
            assert h==sha(b) and len(b)==row['bytes']
            assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob']
            data[h]=b
    interval=collections.Counter()
    for ref in refs:
        assert ref['path'].endswith(('.lean','.hlean'))
        start=commits[ref['key'],ref['first']];end=commits[ref['key'],ref['last']]
        assert ref['first']<=ref['last'] and start['commit']==ref['revision']
        assert start['build_version']==end['build_version']==ref['build_version']
        urls.setdefault(ref['id'],ref['source'])
        interval[ref['id']]+=ref['last']-ref['first']+1
    if which and which not in ids:raise SystemExit('Unknown case')
    for r in cases:
        assert r['intervals']==counts[r['id']] and r['occurrences']==interval[r['id']]
        assert r['id']=='RGT-'+casehash(r)[:20] and r['pair_sha256']==casehash(r)
        for k,post in [('input',''),('expected','.expected.out'),('arguments','.args')]:
            h=r[k+'_sha256']
            if not h:assert k=='arguments';continue
            assert h in obj
            if r['id']==which:
                print(k,h,urls[r['id']]+post)
                if h in data:print(repr(data[h].decode('utf-8','replace')[:3000]))
                else:print('Referenced via an earlier fingerprint. Use the pinned source.')
    print(len(cases),'pairs',len(refs),'path intervals',len(data),'distinct stored files')
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else None)
