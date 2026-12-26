"""Export all generated decision scores and metadata as portable text."""
import csv,hashlib,json,sys,shutil,struct
from pathlib import Path
root=Path(__file__).resolve().parents[1]
work=root/'work';r=work/'edit_results';score=work/'edit_analysis'/'models'
pub=work/'export'
(pub/'results').mkdir(exist_ok=True,parents=True)
for p in r.iterdir():
    if p.suffix in {'.json','.csv'}:shutil.copyfile(p,pub/'results'/p.name)
def load(p):return json.loads(p.read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
table=list(csv.DictReader((r/'runs.csv').open()))
names=load(r/'summary.json')['conditions']
def scoreid(row):return '-'.join(row[k]for k in ['policy','view','arm','seed'])
dest=pub/'results'/'scores.csv'
with dest.open('w',encoding='ascii',newline='')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['run','variant']+[f's{i:03d}_a{j}'for i in range(128)for j in (0,1)])
    for row in table:
        k=scoreid(row)
        q=load(score/(k+'.json'))
        raw=b''
        for v,a in zip(names,q['scores'],strict=True):
            vals=[z for pair in a for z in pair];assert len(vals)==256
            raw+=struct.pack('<256d',*vals)
            w.writerow([k,v]+vals)
        assert sha(raw)==row['scores_sha256'],k
print('Output size',dest.stat().st_size,'digest',sha(dest.read_bytes()))
checks=[]
for name in names:
    folder=work/'edits'/name
    c=load(folder/'checks.json')
    assert c['condition']==name
    for fname,h in c['hashes'].items():assert sha((folder/fname).read_bytes())==h
    checks.append(c)
(pub/'results'/'lean-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
shutil.copyfile(work/'edit_analysis'/'array_hashes.json',pub/'results'/'array_hashes.json')
print(len(table),'fits',len(names),'conditions')
print('files',sorted(p.name for p in (pub/'results').iterdir()))
