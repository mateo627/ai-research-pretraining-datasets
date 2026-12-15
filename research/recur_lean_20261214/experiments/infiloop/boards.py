"""Build a public, solution-free panel and recheck paired counts."""
from pathlib import Path
import json,csv
def read(f):return json.loads(f.read_text())
base=Path('tmp')
ordered=read(base/'cases.json')
rows=[]
for start in range(0,96,8):
 r=read(base/f'full_{start:02d}.json')
 assert r['batch']==list(range(start,start+8))and r['cycle']>=72
 for idx,v in zip(r['batch'],r['rows']):
  bits=int(v[35][3],16)
  keep=bits
  for a in v[36:72]:keep&=int(a[3],16)
  rows.append(dict(**ordered[idx],exact=''.join(str(a[0])for a in v[:72]),legal=''.join(str(a[1])for a in v[:72]),
         correct36=bits.bit_count(),ever_lost=(bits&~keep).bit_count(),wrong_at_72=(bits&~int(v[71][3],16)).bit_count()))
assert len(rows)==96
with open('boards.csv','w',newline='')as f:
 w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
with open('boards.csv')as f:
 vals=list(csv.DictReader(f))
 assert len(vals)==96
 for k,n in [(18,79),(36,80),(72,86)]:assert sum(int(row['exact'][k-1])for row in vals)==n
 for k,n in [('correct36',4893),('ever_lost',161),('wrong_at_72',38)]:assert sum(int(row[k])for row in vals)==n
 assert all(r['exact'][35]!='1'or '0' not in r['exact'][36:]for r in vals)
 print(len(vals),'board trajectories rechecked')
