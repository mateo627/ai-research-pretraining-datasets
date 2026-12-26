"""Check the history, split assignments and optionally the original source bytes."""
from collections import Counter,defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import zipfile
from reader import HERE,rows,csv_rows,commits,identity,previous,file_archive
from topics import label,role


def digest(x):
    return hashlib.sha256(x).hexdigest()

def check_index():
    for line in (HERE/'SHA256SUMS.txt').read_text(encoding='ascii').splitlines():
        h,k=line.split('  ',1)
        p=(HERE/k).resolve()
        assert p.is_relative_to(HERE)
        with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,k

def replay(files,locs):
    """Invert all intervals and compare the path-to-blob manifests of every snapshot."""
    history=commits()
    starts=defaultdict(list)
    ends=defaultdict(list)
    usage=Counter()
    for j,t in enumerate(locs,1):
        k=t['lineage'];a=t['first'];b=t['last'];p=t['path']
        assert (k,a)in history and (k,b)in history and b>=a
        assert t['positions']==b-a+1 and t['blob']in files
        assert label(p)==(t['domain'],t['subdomain'])and role(p)==t['role']
        starts[k,a].append(t)
        ends[k,b].append(t)
        usage[t['blob']]+=b-a+1
    assert set(usage)==set(files) and all(usage[h]==v['positions']for h,v in files.items())
    for k in (1,2):
        state={}
        seen=set()
        n=0
        for (g,i),item in sorted(history.items()):
            if g!=k:continue
            assert item['build']in (['0.1']if k==1 else['0.2','0.2.0'])
            for t in starts[k,i]:
                assert t['path']not in state
                state[t['path']]=t['blob']
                seen.add(t['blob'])
            assert len(state)==int(item['paths'])
            assert digest(b''.join(p.encode()+b'\0'+state[p].encode()+b'\n'for p in sorted(state)))==item['manifest']
            n+=len(state)
            for t in ends[k,i]:assert state.pop(t['path'])==t['blob']
        assert not state and len(seen)==(1707 if k==1 else 12682)
        assert n==(225288 if k==1 else 4758589)
    print(f'Checked {len(history):,} build manifests and {sum(usage.values()):,} path appearances.',flush=True)


def validate(source,naming,headers):
    assert __debug__,'Run without Python optimization'
    check_index()
    files={r['blob']:r for r in rows('files.jsonl')}
    assert len(files)==len({v['sha256']for v in files.values()})==14079
    locs=list(rows('intervals.jsonl'))
    assert len(locs)==14700
    replay(files,locs)
    signatures=list(rows('signatures.jsonl'))
    changes=list(rows('changes.jsonl'))
    items={d['id']:d for d in signatures}
    edits={d['id']:d for d in changes}
    assert len(items)==len(signatures)==12436
    assert len(edits)==len(changes)==3233
    collected={}
    for name,ref in [('naming',naming),('headers',headers)]:
        if ref:
            check={k for k,_ in previous(ref,name)}
            assert check&items.keys()=={k for k,v in items.items()if name in v['reference'].split('+')}
            collected[name]=len(check)
    if collected:print('Matched earlier prompt indexes',collected,flush=True)
    unique=Counter()
    old=set()
    parts={}
    topics=Counter()
    allowed={'train','validation','test'}
    for task,values in [('name',signatures),('change',changes)]:
        for r in values:
            k=r['owner'];p=r['partition'];i=r['family']
            assert p in allowed|{'review','reference'}
            if p in allowed:assert parts.setdefault(i,p)==p
            if task=='name':
                if p=='reference':
                    assert 'prompt'not in r and r['reference']
                    old.add(i)
                else:
                    assert not r['reference']and r['prompt'].startswith('theorem __NAME__ ')
                    assert identity(r['prompt'].split('__NAME__ ',1)[1])==r['id']
                    assert (p=='review')==(r['tests_only']or not r['marker_free']or len(r['names'])!=1)
            else:
                a=items[r['before']];b=items[r['after']]
                assert a['id']!=b['id']and r['id']==digest(bytes.fromhex(a['id']+b['id']))
                assert i==a['family']==b['family']
                assert (p=='reference')==bool(a['reference']or b['reference'])
                if p in allowed:assert p==a['partition']==b['partition']
            unique[task,k,p]+=1
            topics[task,k,r['domain'],r['subdomain'],p]+=1
    assert all(d['earlier_family']==int(d['family']in old)for d in signatures+changes)
    plan=list(csv_rows('task-counts.csv'))
    assert len(plan)==4
    for r in plan:
        task=r['task'];k=int(r['lineage'])
        for p in allowed|{'review','reference'}:assert int(r[p])==unique[task,k,p]
        assert int(r['added'])+int(r['reference'])==int(r['distinct'])
    assert sum(int(r['added'])for r in plan if r['task']=='name')==3974
    for r in csv_rows('task-topics.csv'):
        assert topics.pop((r['task'],int(r['lineage']),r['domain'],r['subdomain'],r['partition']))==int(r['count'])
    assert not topics
    positions=list(rows('positions.jsonl'))
    byfile=defaultdict(list)
    labels=defaultdict(set)
    histories=defaultdict(set)
    bypath={}
    seen=set()
    for t in locs:histories[t['blob']].add(t['path'])
    for r in positions:
        h=r['blob'];key=r['id'];name=r['name']
        assert h in files and key in items
        assert (h,r['start'])not in seen
        seen.add((h,r['start']))
        labels[key].add(name)
        byfile[h].append(r)
        for path in histories[h]:
            family=items[key]['family']
            assert bypath.setdefault((path,name),family)==family
    assert len(positions)==240431
    for q in signatures:
        t=locs[q['interval']-1];r=positions[q['first_position']-1]
        assert t['blob']==r['blob']and r['id']==q['id']
        assert sorted(labels[r['id']])==q['names']
        assert (q['owner'],q['domain'],q['subdomain'])==(t['lineage'],t['domain'],t['subdomain'])
    count=Counter()
    for i,v in enumerate(rows('events.jsonl'),1):
        e=edits[v['pair']];a,b=locs[v['previous']-1],locs[v['next']-1]
        x,y=positions[v['before_position']-1],positions[v['after_position']-1]
        assert x['name']==y['name']and x['id']==e['before']and y['id']==e['after']
        assert a['lineage']==b['lineage']and a['path']==b['path']and a['last']+1==b['first']
        assert x['blob']==a['blob']and y['blob']==b['blob']
        if e['source_event']==i:assert e['owner']==a['lineage']
        count[v['pair']]+=1
    assert sum(count.values())==3302 and all(count[k]==r['events']for k,r in edits.items())
    print('The name and change tables reconcile. No active family crosses partitions.',flush=True)
    if source:
        with file_archive(source)as z:
            for h,v in files.items():
                b=z.read(v['member'])
                assert digest(b)==v['sha256']and len(b)==v['bytes']
                assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h
                if h not in byfile:continue
                text=b.decode('utf8','replace')
                for t in byfile[h]:
                    assert text[t['start']:t['start']+len(t['kind'])]==t['kind']
                    assert text[t['name_start']:t['name_end']]==t['name']
                    assert text[t['end']:t['end']+2]==':='
                    assert text.count('\n',0,t['start'])+1==t['first']
                    assert identity(text[t['name_end']:t['end']])==t['id']
            print(f'Confirmed {len(files):,} historical file hashes and {len(positions):,} source positions.',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for opt in ('source','names','era'):p.add_argument('--'+opt,type=Path)
    a=p.parse_args()
    validate(a.source,a.names,a.era)
