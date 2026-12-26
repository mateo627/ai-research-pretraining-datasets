"""Offline audit of release mappings and proposed group splits."""
from pathlib import Path
import hashlib,collections,json,csv
def sha(b):return hashlib.sha256(b).hexdigest()
def jr(p):return list(map(json.loads,Path(p+'.jsonl').read_text(encoding='utf-8').splitlines()))
def cr(p):
    with Path(p+'.csv').open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
def main():
    for l in Path('SHA256SUMS.txt').read_text().splitlines():
        d,p=l.split('  ',1);assert sha(Path(p).read_bytes())==d
    obj={r['sha256']:r for r in jr('objects')}
    for h,q in obj.items():
        if q['member']:
            b=Path(q['member']).read_bytes()
            assert h==sha(b) and len(b)==q['bytes']
            assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob']
    cs=jr('cases');refs=jr('locations');rels=cr('releases')
    assert len(cs)==len({a['id']for a in cs})==2257
    assert len(rels)==len({r['tag']for r in rels})==len({r['revision']for r in rels})==131
    assert {r['tag']:r['build_version']for r in rels if r['tag'][1:]!=r['build_version']}=={'v4.9.1':'4.9.0','v4.20.1':'4.20.0'}
    assert sum(int(r['direct_locations'])for r in rels)==83800
    assert sum(int(r['first_in_update'])for r in rels)==len(cs)
    groups=cr('combined_groups')
    hp={};ids={};gp={}
    for r in groups:
        assert hp.setdefault(r['input_sha256'],r['group'])==r['group']
        assert gp.setdefault(r['group'],r['suggested_split'])==r['suggested_split']
        assert r['case_id']not in ids
        ids[r['case_id']]=r
    assert len(ids)==8335
    for q in cr('group_paths'):
        assert q['group']in gp
    paths={};pairs=set();counts=collections.Counter();locations=collections.Counter()
    for v in refs:
        uid=v['id']
        assert ids[uid]['archive']=='29'
        assert paths.setdefault(v['path'],ids[uid]['group'])==ids[uid]['group']
        assert v['from_tag']==rels[v['first']]['tag']and v['to_tag']==rels[v['last']]['tag']
        assert v['expected']==v['source']+v['suffix'] and v['suffix']in ('.out.expected','.expected.out')
        counts[uid]+=1
        for i in range(v['first'],v['last']+1):
            assert rels[i]['key']==v['key']
            assert (i,v['path'])not in pairs;pairs.add((i,v['path']))
            locations[uid]+=1
    assert len(pairs)==12829
    for s in cs:
        uid=s['id']
        assert s['group']==ids[uid]['group']and s['input_sha256']==ids[uid]['input_sha256']
        assert s['occurrences']==locations[uid] and s['intervals']==counts[uid]
        hs=[s[k+'_sha256']for k in ('input','expected','arguments')]
        assert all(h in obj for h in hs if h)
        assert s['pair_sha256']==sha('|'.join(hs+['','']).encode())and uid=='RGT-'+s['pair_sha256'][:20]
    print('Verified',len(cs),'distinct pairs,',len(pairs),'release locations,',len(ids),'IDs in',len(gp),'groups')
if __name__=='__main__':main()
