"""Reconstruct the post-hoc evaluation examples. No network required."""
from pathlib import Path
import json,hashlib,sys
root=Path(__file__).resolve().parent
def read(f):return json.loads((root/f).read_text())
def sha(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def generate():
 source=(root/'RecurRepair.lean').read_text()
 rows=read('mapping.json')
 axioms=read('axioms.json')
 helpers=source[:source.index('theorem repair51794')]
 proofs=[]
 for r in rows:
  uid=r['id']
  prompt='theorem repair'+str(uid)+' '+r['signature']+' := by\n'
  assert source.count(prompt)==1
  sol=source.split(prompt,1)[1].split('\n\n',1)[0]
  assert sha(sol)==r['sha256_proof']
  record=dict(id=uid,split='evaluation_only',provenance='posthoc_alternative',lean='4.36.0',mathlib='fc4f59e577feb1a4956671bc04ac18aaaf8cd842',
      module=r['module'],domain=r['domain'],subdomain=r['subdomain'],reference=r['source'],target=r['target'],signature=r['signature'],
      context='RecurRepair.lean before theorem repair51794',context_sha256=sha(helpers),prompt=prompt,completion=sol,proof_sha256=sha(sol),
      end_context='\nend RecurRepair\n',checked=True,axioms=axioms[r['target']],type_equal=True,depends_on_own_reference=False,
      reference_environment='RecurHistory.C052' if uid==147579 else 'Mathlib',audit='verification.json')
  proofs.append(json.dumps(record,ensure_ascii=False)+'\n')
 blob=''.join(proofs).encode()
 assert len(proofs)==42 and sha(blob)==read('verification.json')['export_sha256']
 return blob
if __name__=='__main__':
 data=generate()
 target=Path(sys.argv[1])if len(sys.argv)>1 else Path('alternatives.jsonl')
 if target.exists():
  assert target.read_bytes()==data
 else:
  with target.open('xb')as h:h.write(data)
 print(len(data.splitlines()),sha(data))
