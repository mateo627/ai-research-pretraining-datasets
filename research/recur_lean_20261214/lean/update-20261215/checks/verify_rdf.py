"""Check archive contents and recompute case identifiers. No XML parser or upstream code is invoked."""
import hashlib,json,collections
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identify(t):
    return sha(json.dumps({k:t[k]for k in ('task','regime','role_hashes','options','expected')},sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
def check():
    for l in Path("SHA256SUMS.txt").read_text().splitlines():
        d,p=l.split('  ',1);assert sha(Path(p).read_bytes())==d,p
    def rows(p):return list(map(json.loads,Path(p+'.jsonl').read_text(encoding='utf-8').splitlines()))
    paths={p['path']:p for p in rows('paths')}
    store={}
    for p,v in paths.items():
        if v['member']:
            data=Path(v['member']).read_bytes()
            assert sha(data)==v['sha256'] and len(data)==v['bytes']
            assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==v['git_blob']
            assert store.setdefault(v['sha256'],v['member'])==v['member']
    ids=set();c=collections.Counter()
    for t in rows("cases"):
        assert t["id"]==identify(t) and t["id"]not in ids
        ids.add(t["id"]);assert t["lean_entry"] in paths and t["catalog"] in paths
        assert {k:paths[p]['sha256'] if p else None for k,p in t["roles"].items()}==t["role_hashes"]
        f=paths[t['catalog']]['member']
        if f:assert sha(Path(f).read_bytes().splitlines()[t["line"]-1])==t['line_sha256']
        if t['task']=='RDF/XML':
            for p in t['roles'].values():assert paths[p]['w3c_blob_match']
        if t['state']=='revised':assert t.get('earlier_id') and t['earlier_id']!=t['id']
        c[t['task'],t['state']]+=1
    print("Dataset integrity verified",len(store),"stored blobs",len(ids),"unique cases",dict(c))
if __name__=="__main__":check()
