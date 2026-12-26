"""Rebuild the Ukrainian tax reference data and Lean export, without executing Lean."""
from pathlib import Path
import collections,hashlib,json,argparse
ROOT=Path(__file__).resolve().parent
def line(q):
    body='true'if q['anchorKind']=='body'else 'false'
    return ('  { line := %(line)d, source := %(from)d, kind := .%(kind)s, named := %(named)d, state := .%(state)s, anchorAt := %(anchorAt)d, anchorBody := '+body+', partNamed := %(partNamed)d, partAt := %(partAt)d, counted := true },\n')%q
def rebuild(root=ROOT):
    props=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
    doc=json.loads((root/'metadata.json').read_text(encoding='utf-8'))
    z=[json.loads(s)for s in (root/'references.jsonl').read_bytes().splitlines()]
    seq=json.loads((root/'original-order.json').read_bytes())
    if len(z)!=len(set(json.dumps(v,sort_keys=True)for v in z))or set(seq)!=set(range(1,len(z)+1)):raise ValueError('Reference index')
    allrows=[z[n-1]for n in seq];doc['references']=allrows
    if dict(collections.Counter(v['kind']for v in allrows))!=doc['tallies']['byKind']:raise ValueError('Kind count')
    marked=[[x['line'],x['named']]for x in allrows if x['kind'] in ('article','bareArticle')and x['state']!='inForce']
    if marked!=doc['tallies']['notInForce']:raise ValueError('Article state')
    data=(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode()
    text=(root/'header.txt').read_bytes()+''.join(map(line,allrows)).encode()+(root/'tail.txt').read_bytes()
    out={'data/references.json':data,'TaxReferences/Generated.lean':text}
    for p in ('TaxReferences/Basic.lean','TaxReferences.lean','lean-toolchain'):out[p]=(root/'source'/p).read_bytes()
    for p,b in out.items():
        if hashlib.sha256(b).hexdigest()!=props['files'][p]['sha256']:raise ValueError('Hash mismatch '+p)
    return out
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path)
    args=parser.parse_args();outputs=rebuild()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=False)
        for p,b in outputs.items():
            f=args.out/p;f.parent.mkdir(parents=True,exist_ok=True)
            with f.open('xb')as h:h.write(b)
    print('Verified',len(outputs),'original files')
if __name__=='__main__':main()
