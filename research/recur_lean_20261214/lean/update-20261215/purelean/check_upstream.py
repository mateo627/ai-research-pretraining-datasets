"""Verify the archived proof keys assigned to one original, pinned Hugging Face file."""
import argparse,csv,hashlib,json
from pathlib import Path
import pyarrow.parquet as pq
import pure_key,proof_key2
HERE=Path(__file__).resolve().parent

def render_one(n,r):
    if n.startswith('phanerozoic/'):
        if r['type'] in ('lemma','theorem') and r['statement'] and r['proof']:
            return 'declaration',r['type']+' '+r['statement']+' := '+r['proof']
    elif n.startswith('deepseek-ai/'):
        a=r['formal_statement'];b=r['formal_proof']
        if b and a:return 'formal_statement + formal_proof',a+' '+b
    elif n.startswith('Goedel-LM/'):
        return 'full_proof',r['full_proof']
    elif n.startswith('project-numina/'):
        if r['formal_ground_truth']:return 'formal_ground_truth',r['formal_ground_truth']
        if r['formal_statement']and r['formal_proof']:return 'statement + proof',r['formal_statement']+' '+r['formal_proof']
    elif n.startswith('kfdong/'):
        s,b=r['prompt'],r['target']
        if not s or not b:return
        if ('theorem'in b or 'lemma'in b) and pure_key.DECL.search(b):
            return 'target declaration',b
        if 'theorem'not in s and 'lemma'not in s:return
        if '\x60\x60\x60lean4'not in s:return
        return 'final Lean 4 fence + target',s.rsplit('\x60\x60\x60lean4',1)[-1].lstrip()+' '+b
    elif n.startswith('internlm/'):
        a=r['tactic']or''
        if 'theorem'in a or 'lemma'in a:return 'tactic with declaration',a
    else:raise ValueError(n)


def iter_rows(path,fmt):
    if fmt.endswith('.jsonl'):
        with path.open(encoding='utf-8')as z:
            for line in z:
                if line.strip():yield json.loads(line)
    elif fmt.endswith('.parquet'):
        for b in pq.ParquetFile(path).iter_batches(batch_size=4096,use_threads=False):
            yield from b.to_pylist()
    else:raise ValueError(fmt)

def check(src,f):
    assert __debug__,'Run without -O'
    with (HERE/'upstream.csv').open(encoding='utf-8-sig',newline='')as h:
        file=next(j for j in csv.DictReader(h)if int(j['source'])==src)
    assert f.stat().st_size==int(file['bytes']),file['path']
    with f.open('rb')as h:
        assert hashlib.file_digest(h,'sha256').hexdigest()==file['sha256'],file['path']
    links={}
    for b in pq.ParquetFile(HERE/'linked-proofs.parquet').iter_batches(batch_size=8192,use_threads=False):
        for j in b.to_pylist():
            if j['source']==src:
                assert j['source_row']not in links
                links[j['source_row']]=j
    assert len(links)==int(file['assigned'])
    expected=len(links);rows=0
    for i,r in enumerate(iter_rows(f,file['path']),1):
        rows+=1
        if i not in links:continue
        d=links.pop(i)
        method,s=render_one(file['repository'],r)
        assert method==d['method']and proof_key2.digest(s)==d['proof_key'],(src,i,d['row'])
    assert not links and rows==int(file['rows'])
    print(f"Verified {expected:,} assigned links in {rows:,} rows from {file['repository']} at {file['revision']}.")
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('source',type=int,help='File number in upstream.csv')
    a.add_argument('path',type=Path,help='Local copy of that original data file')
    args=a.parse_args();check(args.source,args.path)
