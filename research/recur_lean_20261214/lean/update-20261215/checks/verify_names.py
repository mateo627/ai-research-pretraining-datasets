"""Check all naming examples. Optionally validate offsets against local Git source trees."""
import argparse,collections,hashlib,json
from pathlib import Path
def sha(x):return hashlib.sha256(x).hexdigest()
def rows(file):
    with file.open('rb')as f:
        for line in f:yield json.loads(line)
def check(root,lookup=None):
    counts=collections.Counter();names=collections.defaultdict(set);generations=collections.defaultdict(set)
    statements={}
    for r in rows(root/'samples.jsonl'):
        key=r['id']
        if key in statements:raise ValueError('Repeated key')
        s=r['prompt'].removeprefix('theorem __NAME__ ')
        if s==r['prompt'] or sha(''.join(s.split()).encode())!=key:raise ValueError('Statement key')
        val=int(key[:12],16)%10
        role='review' if len(r['names'])!=1 else 'test' if val==0 else 'validation' if val==1 else 'train'
        if r['split']!=role:raise ValueError('Split differs')
        statements[key]=r
    files={q['file_id']:q for q in rows(root/'files.jsonl')}
    text=None;active='';verified=0
    for x in rows(root/'positions.jsonl'):
        i=x['id'];tag=x['file'];meta=files[tag]
        if lookup is not None:
            if active!=tag:
                raw=lookup(meta)
                if sha(raw)!=meta['sha256']:raise ValueError('Digest '+tag)
                text=raw.decode('utf-8');active=tag
            a,b,c,d=x['start'],x['name_start'],x['name_end'],x['end']
            if not (0<=a<b<c<d<=len(text)-2):raise ValueError('Offsets')
            if not text.startswith(x['kind'],a) or text[b:c]!=x['name']or text[d:d+2]!=':=':raise ValueError('Name or delimiters')
            if sha(''.join(text[c:d].split()).encode())!=i:raise ValueError('Signature')
            if text.count('\n',0,a)+1!=x['first']or text.count('\n',0,d)+1!=x['last']:raise ValueError('Source lines')
            verified+=1
        counts[i]+=1;names[i].add(x['name']);generations[i].add(meta['major'])
    if counts.keys()!=statements.keys():raise ValueError('Origin coverage')
    for k,r in statements.items():
        if r['names']!=sorted(names[k])or r['sources']!=counts[k]or r['major']!=sorted(generations[k]):raise ValueError('Aggregate mismatch')
    print(len(statements),'unique signatures,',sum(counts.values()),'references,',verified,'source spans checked')
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--source-trees',type=Path)
    args=parser.parse_args()
    def read_source(meta):
        base=args.source_trees.resolve()
        f=(base/meta['rev']/meta['path']).resolve()
        if not f.is_relative_to(base):raise ValueError('Invalid path')
        return f.read_bytes()
    check(Path(__file__).resolve().parent,read_source if args.source_trees else None)
if __name__=='__main__':main()
