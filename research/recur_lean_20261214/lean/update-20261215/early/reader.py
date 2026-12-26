"""Read a Lean name task, a signature change or the path list at a recorded commit."""
from pathlib import Path
from urllib.parse import quote
import argparse
import csv
import hashlib
import json
import zipfile

HERE=Path(__file__).resolve().parent

def rows(name):
    with (HERE/name).open(encoding='utf-8')as f:
        yield from map(json.loads,f)

def csv_rows(name):
    with (HERE/name).open(encoding='utf-8-sig',newline='')as f:
        yield from csv.DictReader(f)

def identity(text):
    return hashlib.sha256(''.join(text.split()).encode()).hexdigest()

def commits():
    return {(int(v['lineage']),int(v['index'])):v for v in csv_rows('commits.csv')}

def source(commit,path,line=0):
    suffix='#L'+str(line)if line else ''
    return 'https://github.com/'+commit['repo']+'/blob/'+commit['commit']+'/'+quote(path)+suffix

def history_at(k,index):
    revision=commits().get((k,index))
    if revision is None:raise ValueError('Check generation and index in commits.csv')
    for r in rows('intervals.jsonl'):
        if r['lineage']==k and r['first']<=index<=r['last']:
            yield dict(**r,commit=revision['commit'],build=revision['build'],url=source(revision,r['path']))

def file_archive(path):
    info=json.loads((HERE/'archive.json').read_text(encoding='utf-8'))
    with path.open('rb')as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=info['sha256']:
            raise ValueError('Expected '+info['name'])
    return zipfile.ZipFile(path)

def restored(path,spans):
    lookup={v['blob']:v for v in rows('files.jsonl')}
    last=None
    with file_archive(path)as z:
        for r in spans:
            h=r['blob']
            if last!=h:
                info=lookup[h];blob=z.read(info['member'])
                if hashlib.sha256(blob).hexdigest()!=info['sha256']:raise ValueError(h)
                text=blob.decode('utf8','replace')
                last=h
            signature=' '.join(text[r['name_end']:r['end']].split())
            if identity(signature)!=r['id']:raise ValueError('Signature check failed')
            yield r['id'],'theorem __NAME__ '+signature

def previous(path,kind):
    expected,=[x for x in json.loads((HERE/'reference.json').read_text())if x['reference']==kind]
    with path.open('rb')as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=expected['sha256']:
            raise ValueError('Expected '+expected['name'])
    with zipfile.ZipFile(path)as z:
        if kind=='naming':
            for d in map(json.loads,z.open('samples.jsonl')):
                assert d['id']==identity(d['prompt'].split('__NAME__ ',1)[-1])
                yield d['id'],d['prompt']
        else:
            part,=[k for k in z.namelist()if k.endswith('.jsonl')]
            for d in map(json.loads,z.open(part)):
                yield identity(d['goal']),'theorem __NAME__ '+d['goal']

def show(a):
    if a.task=='snapshot':
        for d in history_at(a.generation,a.at):
            if a.domain and d['domain']!=a.domain:continue
            if a.subdomain and d['subdomain']!=a.subdomain:continue
            yield d
        return
    versions=commits()
    spans=list(rows('positions.jsonl'))
    locations=list(rows('intervals.jsonl'))
    previous_text={}
    for archive,kind in [(a.names,'naming'),(a.era,'headers')]:
        if archive:
            for k,v in previous(archive,kind):previous_text.setdefault(k,v)
    if a.source:
        for k,v in restored(a.source,spans):previous_text.setdefault(k,v)
    def eligible(d):
        return ((not a.separate or not d['earlier_family'])
                and (a.generation is None or d['owner']==a.generation)
                and (not a.domain or d['domain']==a.domain)
                and (not a.subdomain or d['subdomain']==a.subdomain)
                and (a.split=='all'or d['partition']==a.split))
    def pointer(occ,pos,index=None):
        r=locations[occ-1];p=spans[pos-1]
        assert r['blob']==p['blob']
        doc=versions[r['lineage'],r['first']if index is None else index]
        return source(doc,r['path'],p['first'])
    if a.task=='name':
        for d in rows('signatures.jsonl'):
            if eligible(d):
                if 'prompt'not in d:d['prompt']=previous_text.get(d['id'])
                yield dict(**d,url=pointer(d['interval'],d['first_position']))
        return
    texts={d['id']:d.get('prompt',previous_text.get(d['id']))for d in rows('signatures.jsonl')}
    events=list(rows('events.jsonl'))
    for q in rows('changes.jsonl'):
        if not eligible(q):continue
        e=events[q['source_event']-1]
        assert e['pair']==q['id']
        step=locations[e['previous']-1]['last']
        yield dict(**q,name=spans[e['before_position']-1]['name'],
                   before_url=pointer(e['previous'],e['before_position'],step),
                   after_url=pointer(e['next'],e['after_position'],step+1),
                   before_prompt=texts[q['before']],after_prompt=texts[q['after']])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=('name','change','snapshot'))
    p.add_argument('--generation',type=int,choices=(1,2))
    p.add_argument('--split',choices=('train','validation','test','reference','review','all'),default='train')
    p.add_argument('--at',type=int)
    p.add_argument('--domain')
    p.add_argument('--subdomain')
    p.add_argument('--limit',type=int)
    p.add_argument('--separate',action='store_true',help='Omit groups linked to earlier name prompts')
    p.add_argument('--source',type=Path,help='Optional unmodified Lean source archive 81 to recover reference prompts')
    p.add_argument('--names',type=Path,help='Optional unmodified naming archive 08')
    p.add_argument('--era',type=Path,help='Optional unmodified 0.1 header archive 99-ERA')
    a=p.parse_args()
    if a.limit is not None and a.limit<1:p.error('Use a positive limit')
    if a.task=='snapshot'and(a.generation is None or a.at is None):p.error('Specify --generation and --at')
    if a.separate and a.task=='snapshot':p.error('Use --separate only for naming or changes')
    if a.at is not None and a.task!='snapshot':p.error('--at applies to snapshot only')
    for i,r in enumerate(show(a),1):
        print(json.dumps(r,ensure_ascii=False,separators=(',',':')))
        if i==a.limit:break
