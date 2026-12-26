"""Reconcile the three Lean-related trajectories with the published episode labels."""
import json,math,tarfile,io,hashlib,csv,argparse,urllib.request
from pathlib import Path
from collections import Counter,defaultdict
ROOT='https://huggingface.co/datasets/callensxavier/autoevolve-bao-cosmology-reproductions/resolve/5984da7f494d7076136ee4bbb0f9f117ad72a1ac/'
def need(cond,msg):
    if not cond:raise ValueError(str(msg))
def sha(b):return hashlib.sha256(b).hexdigest()
def validate(root,remote=False):
    root=Path(root).resolve()
    for row in (root/'SHA256SUMS.txt').read_text().splitlines():
        digest,p=row.split('  ',1);t=(root/p).resolve();need(t.is_relative_to(root)and sha(t.read_bytes())==digest,p)
    meta=json.loads((root/'release.json').read_bytes())
    table=list(csv.DictReader((root/'episode-index.csv').open(encoding='utf-8-sig')))
    rows=[]
    for tag in ('lean','context'):
        with (root/(tag+'.jsonl')).open('rb')as f:rows.append(list(f))
    states=set();ids=set();lean=Counter();check=hashlib.sha256();good=0
    for i,t in enumerate(table,1):
        lean_row=t['group']=='lean'
        b=rows[0 if lean_row else 1][int(t['part_line'])-1];q=json.loads(b)
        check.update(b)
        need(sha(b)==t['line_sha256'] and int(t['source_line'])==i and q['task']==t['task'],i)
        need(q['task'].endswith('.lean')==lean_row,i)
        sig=(q['task'],q['iteration']);need(sig not in ids,sig);ids.add(sig)
        vec=tuple(q['hidden_state']);need(len(vec)==1024 and all(math.isfinite(p)for p in vec),i)
        states.add(vec)
        need(q['metadata']['tests_total']==1 and q['converged']==bool(q['metadata']['tests_passed']) and q['energy']==1-int(q['converged']),i)
        good+=q['converged']
        if lean_row:lean[q['converged']]+=1
    need(len(table)==len(states)==206 and lean[True]==14 and lean[False]==2 and good==173,'totals')
    need(check.hexdigest()==meta['sha256']['episodes'],'source bytes')
    checked=0
    if remote:
        for f,k in [('%6A%65%70%61_episodes/cosmo3_2026-09-27.jsonl','episodes'),('autoevolve_bao_cosmology_2026-09.tar.gz','archive')]:
            with urllib.request.urlopen(ROOT+f,timeout=120)as q:b=q.read(40000000)
            need(sha(b)==meta['sha256'][k],f)
        with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz')as z:
            paths={x.name:x for x in z if x.isfile()}
            def extract(n):
                need(n in paths and paths[n].size<8000000,n)
                with z.extractfile(paths[n])as src:return src.read()
            for path,digest in meta['module_hashes'].items():
                need(sha(extract(path))==digest,path)
            for e in meta['ledger']:
                row=extract(e['path']);need(sha(row)==Path(e['path']).stem,e['path'])
                obj=json.loads(row);need(obj['source_sha256']==meta['module_hashes'][e['module']]and obj['lean_toolchain']==meta['toolchain'],e['module'])
                checked+=1
            for t in table:
                if t['evidence_sha256']:need(sha(extract(t['evidence']))==t['evidence_sha256'],t['source_line'])
    return dict(episodes=len(table),lean=len(rows[0]),context=len(rows[1]),pass_labels=good,lean_pass=lean[True],lean_fail=lean[False],source_sha256=check.hexdigest(),ledger_checked=checked)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--fetch',action='store_true')
    print(json.dumps(validate(Path(__file__).parent,parser.parse_args().fetch),indent=2))
