from pathlib import Path
import json,collections,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return [json.loads(s)for s in Path(p+'.jsonl').read_text(encoding='utf-8').splitlines()]
def main():
    for l in Path('SHA256SUMS.txt').read_text().splitlines():
        d,p=l.split('  ',1);assert sha(Path(p).read_bytes())==d
    results=read('results');links=read('links')
    keys={(s['source'],s['result']['key']):s['result']for s in results}
    modules={(s['source'],s['path']):s for s in read('modules')}
    assert len(keys)==len(results)
    expected={(t,k,j):n for (t,k),r in keys.items() for j,n in enumerate([r['declaration']]+r.get('related_declarations',[]))}
    assert {(a['source'],a['result'],a['ordinal']):a['name']for a in links}==expected and len(links)==len(expected)
    cache={};c=collections.Counter()
    for s in modules.values():
        if s['member']:
            b=Path(s['member']).read_bytes()
            assert sha(b)==s['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==s['git_blob']
            cache[s['member']]=b.decode('utf-8-sig').split('\n')
    for q in links:
        result=keys[q['source'],q['result']]
        if len(q['candidates'])!=1:c['unresolved']+=1;continue
        a=q['candidates'][0];v=modules[q['source'],a['path']]
        if 'file'in result:assert result['file']==a['path']
        assert q['name'].split('.')[-1]==a['spelling'].split('.')[-1]
        if v['member']:
            line=cache[v['member']][a['line']-1]
            assert sha(line.encode())==a['line_sha256'] and line.startswith(a['spelling'],a['column']-1)
            c['offline anchors']+=1
        else:c['source references']+=1
    print(len(results),'results',len(links),'links',len(cache),'included files',dict(c))
if __name__=='__main__':main()
