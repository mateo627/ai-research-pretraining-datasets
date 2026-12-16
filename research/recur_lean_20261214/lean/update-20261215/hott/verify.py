"""Verify the historical HoTT edition. Standard Python, local files only."""
from reader import rows,HOME,payload,examples
from topics import topic
from partition import split
from collections import Counter,defaultdict
from hashlib import sha1,sha256
from urllib.parse import quote
import json,re

def blob(data):
    return sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def check():
    assert __debug__,'Use Python without -O'
    for line in (HOME/'SHA256SUMS.txt').read_text().splitlines():
        h,f=line.split('  ',1)
        p=(HOME/f).resolve()
        assert p.is_relative_to(HOME)and sha256(p.read_bytes()).hexdigest()==h,f
    repos={int(v['project']):v for v in rows('sources.csv')}
    commits={(int(v['project']),int(v['index'])):v for v in rows('revisions.csv')}
    inventory=list(rows('inventory.csv'))
    assert len(inventory)==len({v['sha256']for v in inventory})==1410
    files={v['blob']:v for v in inventory}
    assert len(files)==len(inventory)
    for j,r in repos.items():
        assert commits[j,int(r['commits'])]['commit']==r['head']
        if r['role']=='primary':
            assert blob((HOME/'attribution'/str(j)/'README.md').read_bytes())==r['readme_blob']
    active={};partition={};regions=Counter();observed=Counter();assigned=set()
    contents=defaultdict(set);where=defaultdict(set);components=defaultdict(set)
    locs=list(map(json.loads,(HOME/'intervals.jsonl').read_text(encoding='utf-8').splitlines()))
    assert len(locs)==3681
    known=set()
    for q in locs:
        j,i,k,h,p=q['project'],q['first'],q['last'],q['blob'],q['path']
        r=files[h];c=r['component'];g=repos[j]['collection']
        if r['reason']in ('earlier','earlier_format'):known.add(c)
        assert i<=k and p.endswith('.hlean') and r['reason']!='blank'
        assert topic(p,g)==(q['domain'],q['subdomain'])
        assert partition.setdefault(c,r['partition'])==r['partition']
        for key in [('path',p),('format',r['format_sha256'])]:
            assert active.setdefault(key,c)==c
        for n in range(i,k+1):
            assert (j,n)in commits and p not in where[j,n]
            where[j,n].add(p);contents[j].add(h);observed[h]+=1
    assert sum(observed.values())==50616 and len(partition)==158
    for v in inventory:components[int(v['component'])].add(v['blob'])
    labels=split({k:[files[h]for h in v]for k,v in components.items()})
    assert all(labels.get(int(c),'reference')==v for c,v in partition.items())
    for j,r in repos.items():assert len(contents[j])==int(r['distinct'])
    for key,v in commits.items():assert len(where[key])==int(v['hlean'])
    license=blob((HOME/'LICENSE.txt').read_bytes())
    for r in inventory:
        j,i,h=int(r['project']),int(r['index']),r['blob']
        q=locs[int(r['interval'])-1]
        assert q['project']==j and q['first']<=i<=q['last']
        assert h==q['blob']and r['path']==q['path']and r['commit']==commits[j,i]['commit']
        assert observed[h]==int(r['appearances'])
        assert r['source']=='https://github.com/'+repos[j]['repository']+'/blob/'+r['commit']+'/'+quote(r['path'])
        assert int(r['related_to_earlier'])==int(r['component']in known)
        if r['reason']=='format_variant':
            original=files[r['target']]
            assert original['reason']=='include'and original['format_sha256']==r['format_sha256']
        if r['reason']!='include':
            assert not r['member']
            continue
        b=payload(r)
        assert blob(b)==h and b.decode('utf-8').strip()
        assert r['format_sha256']==sha256(b' '.join(b.split())).hexdigest()
        assert r['format_sha256'] not in assigned
        assigned.add(r['format_sha256'])
        assert topic(r['path'],r['group'])==(r['domain'],r['subdomain'])
        if r['license_evidence']=='project LICENSE':
            assert license==commits[j,i]['license']
        else:assert r['license_evidence']=='file header'and b'apache'in b[:1100].lower()
        assert int(r['proof_marker'])==int(bool(re.search(rb'\b(?:sorry|admit|axiom|constant|unsafe)\b',b)))
        regions[r['group'],r['domain'],r['subdomain'],r['partition']]+=1
    assert len(assigned)==1088
    assert {str(p.relative_to(HOME))for p in (HOME/'source').rglob('*.hlean')}=={r['member']for r in inventory if r['member']}
    for q in rows('topics.csv'):
        k=(q['collection'],q['domain'],q['subdomain'],q['partition'])
        assert regions.pop(k)==int(q['count'])
    assert not regions
    for q in rows('overview.csv'):
        data=[r for r in inventory if r['group']==q['collection']]
        assert len(data)==int(q['objects'])
        for k in ('earlier','include','format_variant','earlier_format','blank','license_review'):
            assert sum(r['reason']==k for r in data)==int(q[k])
        for part in ('train','validation','test'):
            assert len(list(examples(group=q['collection'],split=part,metadata=True)))==int(q[part])
    print('Verified all 1,088 source files, 1,410 distinct content records, 50,616 path appearances and 158 groups.')
    print('No file path or folded content key crosses active splits.')
if __name__=='__main__':check()
