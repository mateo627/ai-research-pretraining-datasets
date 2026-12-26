"""Analysis of anonymized, per-board, frozen-model trajectories. Python 3.11+. No label-based early stopping."""
from pathlib import Path
import json,math,hashlib,sys,gzip,random,statistics,itertools,collections
folder=Path(sys.argv[1])if len(sys.argv)>1 else Path('tmp')
B=20000
SEED=261011570
def get(name):
 return json.loads((folder/(name+'.json')).read_text())
def out(name,body):
 Path(name).write_text(json.dumps(body,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
def pct(x):return round(x,8)
def rate(k,n):
 assert 0<=k<=n
 if n==0:return {'n':0,'k':0,'mean':None,'wilson95':None}
 z=1.959963984540054;d=1+z*z/n;p=k/n
 mid=(p+z*z/(2*n))/d;r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return dict(n=n,k=k,mean=pct(p),wilson95=[pct(max(0,mid-r)),pct(min(1,mid+r))])
def resample(t):
 # Pairs stay together. For binary differences, resample the {-1,0,1} mass.
 n=len(t);pos=t.count(1);neg=t.count(-1)
 if not(pos+neg):return [0,0]
 rng=random.Random(SEED)
 samples=[]
 for _ in range(B):
  s=0
  for j in rng.choices(t,k=n):s+=j
  samples.append(s/n)
 samples.sort()
 return [pct(samples[499]),pct(samples[-500])]
def diff(x,y):
 assert len(x)==len(y)
 n=len(x)
 d=[j-i for i,j in zip(x,y)]
 return dict(n=n,gained=d.count(1),lost=d.count(-1),both=sum(i*j for i,j in zip(x,y)),neither=sum((1-i)*(1-j)for i,j in zip(x,y)),
             change=pct(sum(d)/n),paired_board_bootstrap95=resample(d))
def sample(d,n,depth):
 return [v[depth-1][0] for v in d[:n]]
def traces(d,cases):
 n=len(d)
 assert all(len(r)==72 for r in d)
 for i,v in enumerate(d):
  for ok,valid,errors,bits in v:
   assert ok in (0,1)and valid in(0,1) and ok<=valid and errors>=0
   assert int(bits,16).bit_length()<=81 and int(bits,16).bit_count()<=cases[i]['blanks']
   assert bool(ok)==(errors==0 and int(bits,16).bit_count()==cases[i]['blanks'])
 steps={}
 for k in [1,18,36,72]:
  end=[r[k-1]for r in d]
  steps[str(k)]=dict(layers=k*26,exact=rate(sum(r[0]for r in end),n),legal=rate(sum(r[1]for r in end),n),
      clue_errors=sum(r[2]for r in end),correct_blanks=sum(int(r[3],16).bit_count()for r in end))
 a=sample(d,n,36);b=sample(d,n,72)
 denom=lost=final_lost=0;first=[];bad_boards=0;firsttime=[];destabilized=[];firstbad=[]
 for i,row in enumerate(d):
  z=next((j for j,x in enumerate(row)if x[0]),None)
  if z is not None:
   firsttime.append(z+1)
   if z+36<len(row):
    stable=all(row[t][0]for t in range(z+1,z+37))
    first.append(stable)
    if not stable:firstbad.append(i)
  mask=int(row[35][3],16)
  denom+=mask.bit_count()
  p=mask
  for point in row[36:]:p&=int(point[3],16)
  bad=(mask&~p).bit_count()
  bad_boards+=int(bad>0)
  lost+=bad
  final_lost+=(mask&~int(row[71][3],16)).bit_count()
  if row[35][0]and any(not pt[0]for pt in row[36:]):destabilized.append(i)
 milestones=dict(steps=steps,change36to72=diff(a,b),
    fixed_endpoint_retention=rate(sum(i*j for i,j in zip(a,b)),sum(a)),
    stayed_solved_all_steps=rate(sum(a)-len(destabilized),sum(a)),
    stayed_solved_36_after_first=rate(sum(first),len(first)),
    any_blank_regression_per_board=rate(bad_boards,n),
    correct_blank_regressions=dict(ever_lost=lost,wrong_at_end=final_lost,initially_correct=denom,fraction=pct(lost/denom) if denom else None),
    repeated_error_ranks=destabilized,first_then_lost=firstbad,ever_solved=rate(len(firsttime),n),
    first_solved_median=statistics.median(firsttime) if firsttime else None,
    accuracy_curve=[sum(v[step][0]for v in d)for step in range(72)])
 return milestones
def load(mode,n):
 hashes={};states=set();cpu=0;index={};raw=[]
 for j in range(0,n,8):
  p=folder/(mode+'_%02d.json'%j)
  if not p.exists():return None
  o=json.loads(p.read_text())
  assert o['mode']==mode and o['batch']==list(range(j,min(n,j+8)))
  if o['cycle']<72:return None
  assert len(o['rows'])==len(o['batch'])and all(len(v)==o['cycle']for v in o['rows'])
  raw.extend(o['rows'])
  hashes[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
  states.add(o['bytes_per_state']);cpu+=o['cpu']
 assert len(states)==1 and len(raw)==n
 return raw,dict(checksums=hashes,carried_state_bytes_per_board=next(iter(states)),cpu_seconds_for_entire_files=round(cpu,4))
def main():
 cases=get('cases')
 assert len(cases)==len({r['key']for r in cases})==96 and sorted(r['key']for r in cases)==[r['key']for r in cases]
 report=dict(seed=SEED,replicates=B,independent_unit='board',sample_hash=hashlib.sha256((folder/'cases.json').read_bytes()).hexdigest(),modes={},comparisons={},extended=None,restarts=None)
 ready={}
 for mode,n in [('full',96),('last',24),('decay',24),('fp32',8)]:
  data=load(mode,n)
  if data is None:continue
  raw,details=data;d=[v[:72]for v in raw];ready[mode]=d
  summary=traces(d,cases)
  report['modes'][mode]=dict(**details,**summary)
  print(mode,[summary['steps'][str(k)]['exact']['k']for k in(18,36,72)],summary['change36to72'],summary['correct_blank_regressions'],summary['stayed_solved_36_after_first'])
  if mode=='full':
   limit=min(len(v)for v in raw[:8])
   if limit>=144:
    report['extended']=dict(last_complete=limit,observations={str(k):rate(sum(sample(raw,8,k)),8)for k in [18,36,72,144,288,480,720,960]if k<=limit},transitions={str(k):diff(sample(raw,8,72),sample(raw,8,k))for k in [144,288,960]if k<=limit},
        ever_unsolved_after72=sum(r[71][0]and any(not t[0]for t in r[72:])for r in raw[:8]))
  else:
   report['comparisons'][mode]={str(k):diff(sample(ready['full'],n,k),sample(d,n,k))for k in [18,36,72]}
   report['comparisons'][mode]['reference']=traces(ready['full'][:n],cases)
 if (folder/'adaptive.json').is_file():
  rec=get('adaptive');survive=list(range(8))
  goals=[False]*8;spent=[0]*8;trials=[0]*8;cpu=0
  for step in rec:
   d=step['depth'];layers=2*d['h_cycles']*(d['l_cycles']+1)*d['segments']
   assert step['batch']==survive and len(survive)==len(step['rows'])
   cpu+=step['cpu']
   for i,r in zip(survive,step['rows']):
    spent[i]+=layers;goals[i]=r[0];trials[i]+=1
   survive=[i for i,r in zip(survive,step['rows'])if not r[1]]
  assert not survive or len(rec)==39
  report['restarts']=dict(active_settings=len(rec),accepted=rate(8-len(survive),8),exact=rate(sum(goals),8),
       attempts=trials,layers=spent,mean_layers=sum(spent)/8,total_layers=sum(spent),cpu_seconds=round(cpu,4),unresolved=survive)
 out('observed.json',report)
if __name__=='__main__':main()
