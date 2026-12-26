"""Independent source and index audit of the FormalGen proof-reuse release. Python 3.11+.
Run from a copy of the pinned repository or pass the repository root as argument.
All archives are streamed. This script never imports the upstream Python or runs Lean.
"""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import re,sys,tarfile,json,os
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
base=ROOT/'benchmark'/'results'/'proof_reuse'
def jread(name):return json.loads((base/(name+'.json')).read_text())
def hashed(p):
 import hashlib
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
zips={}
def iterate(stem):
 p=base/(stem+'.tar.xz')
 info=zips[stem]=dict(sha256=hashed(p),members=0,lean_files=0,lean_bytes=0,lean_theorem_lines=0,other_members=[])
 paths={};info['identical_repeat_members']=0;info['dirs']=0
 with tarfile.open(p,'r|xz')as t:
  for f in t:
   assert not f.name.startswith('/') and '..' not in f.name and f.size<190000000,(f.name,f.size)
   if f.isdir():
    info['dirs']+=1
    continue
   assert f.isfile(),(f.name,f.type)
   info['members']+=1
   s=t.extractfile(f).read()
   assert len(s)==f.size
   key=sha256(s).hexdigest()
   if f.name in paths:
    assert paths[f.name]==key,(f.name,f.size,key,paths[f.name])
    info['identical_repeat_members']+=1
    continue
   paths[f.name]=key
   if f.name.endswith('.lean'):
    info['lean_files']+=1
    info['lean_bytes']+=len(s)
    info['lean_theorem_lines']+=s.count(b'\ntheorem ')+s.startswith(b'theorem ')
   else:info['other_members'].append(f.name)
   yield f.name,s.decode()
def parts(f):return Path(f).stem
def termcode(s):
 # This checks how the release defines a nontrivial final condition.
 # It cannot prove the logical content of a predicate or its empirical interpretation.
 conclusion=s.split(' := ',1)[0]
 m=list(re.finditer(r'(\w+)\.LeanStaticComposition\.(ValidO\d+) p(?:B|\d+)\b',conclusion))
 assert m,conclusion[:74]
 last=m[-1]
 return last[1],last[2]
def asdict(tab):return {str(k):v for k,v in sorted(tab.items())}
def main():
 cross=jread('cross');deep=jread('deep');ki=jread('deep_kernel_index');ks=jread('deep_kernel')
 mech=jread('within_certificate')
 assert len(mech)==2054
 edges={};starts={};pairs=set();crosslines=defaultdict(dict);types={};unindexed={}
 for entry in cross['chains']:
  key=entry['file'];ln=entry['line'];assert ln not in crosslines[key]
  crosslines[key][ln]=entry
  tip=int(entry['name'].split('_')[1])
  assert edges.setdefault(tip,entry['edge'])==entry['edge']
  span=entry['name'].split('_')[2]
  pos=-1 if span=='n' else int(span)
  source=entry['donor']+':'+entry['source']
  starts.setdefault((tip,source),set()).add(pos)
  pairs.add((entry['donor'],entry['recipient']))
 assert len(edges)==len(set(edges.values()))==220
 # Depth counts come from position-level occurrences and the public state records.
 counts={n:Counter() for n in (2,3,4)}
 depthstates={n:Counter()for n in counts}
 for f,s in iterate('two_mechanisms'):
  name=parts(f)
  if f.startswith('modules/'):
   for m in re.finditer(r'(?m)^def (ValidO\d+) [^\n]*?: Prop := (.*)$',s):
    assert (name,m[1])not in types
    types[name,m[1]]=m[2].strip()!='True'
   continue
  if name not in crosslines:
   assert name.split('__')[0]==name.split('__')[1]
   unindexed[name]=s.count('\ntheorem ')
   continue
  entries=crosslines.pop(name)
  src=s.splitlines()
  assert sum(l.startswith('theorem ')for l in src)==len(entries)
  for ln,r in entries.items():
   l=src[ln-1];assert l.startswith('theorem '+r['name']+' ')and ' := 'in l
   cond=types[termcode(l)]
   assert cond==r['conditioned'],(name,ln,r['conditioned'],termcode(l),cond)
   counts[2]['indexed']+=1
   counts[2]['conditioned']+=int(cond)
   counts[2]['witnessed']+=int(cond and r['witnessed'])
   if cond and r['witnessed']:depthstates[2][r['edge']]+=1
 assert not crosslines and len(unindexed)==6
 print('two',counts[2],len(types),flush=True)
 # Read positional references from the deep index. No row is accepted on coordinates alone.
 states=jread('deep_states')
 lines=defaultdict(dict)
 for f,s in iterate('three_and_four_mechanisms'):
  if f=='deep_index.json':
   index=json.loads(s)
   for ix,row in enumerate(index['chains']):
    pos,ln,edge_ids,upstream,_,_=row
    fn=index['files'][pos]
    assert ln not in lines[fn]
    key='>'.join(edges[i]for i in edge_ids)
    assert key in states
    n=len(edge_ids)+1
    assert fn.startswith('d'+str(n)+'_')
    # A supplied state for a later object cannot validate an earlier starting path.
    # A missing upstream path means the chain starts at the first transfer itself.
    witness=states[key]
    allowed=False
    if witness is not None:
     anchor,=starts[edge_ids[0],witness['start']]
     allowed=upstream is None or (anchor>=0 and upstream[0]>=anchor)
    lines[fn][ln]=(n,key,allowed)
   assert len(lines)==len(index['files'])==715
   print('deep index',len(index['chains']),len(lines),flush=True)
   del index
   continue
  if not f.endswith('.lean'):continue
  if len(lines)%120==0:print('remaining',len(lines),flush=True)
  name=parts(f)
  refs=lines.pop(name)
  src=s.splitlines()
  assert len(refs)==sum(l.startswith('theorem ')for l in src)
  names=set()
  for ln,(n,key,allowed)in refs.items():
   l=src[ln-1];head=l.split(' ',2)[:2]
   assert head[0]=='theorem' and head[1]not in names and ' := 'in l,(name,ln,head)
   names.add(head[1])
   cond=types[termcode(l)]
   counts[n]['indexed']+=1
   counts[n]['conditioned']+=int(cond)
   if cond and states[key]is not None and not allowed:counts[n]['state_does_not_cover_start']+=1
   ok=cond and allowed
   counts[n]['witnessed']+=int(ok)
   if ok:depthstates[n][key]+=1
 assert not lines
 print('deep',counts[3],counts[4],flush=True)
 bystate=Counter();refs=defaultdict(dict)
 for fn,ln,sym,ix in ki['theorems']:
  assert ln not in refs[fn]and 0<=ix<len(ki['states'])
  refs[fn][ln]=sym;bystate[ix]+=1
 extras=[]
 for f,s in iterate('state_checks'):
  src=s.splitlines();name=parts(f)
  if name=='deep_kernel_extra':x={}
  else:x=refs.pop(name)
  for ln,sym in x.items():assert src[ln-1].startswith('theorem '+sym+' '),(name,ln,sym)
  for i,l in enumerate(src,1):
   if l.startswith('theorem ')and i not in x:extras.append([name,i,l.split()[1]])
 assert not refs and len(bystate)==len(ki['states'])
 for f,s in iterate('within_certificate'):pass
 print('state checks',len(bystate),len(ki['theorems']),len(extras),extras[:3],flush=True)
 grouped={n:Counter()for n in counts}
 seen=set()
 for k,n,items in ki['states']:
  assert k not in seen and k not in ki['left_out'];seen.add(k)
  grouped[n][k.removesuffix(' head')]+=items
  counts[n]['checked_states']+=1;counts[n]['witness_chains_in_lean']+=items
 for k,(n,_,items)in ki['left_out'].items():
  grouped[n][k.removesuffix(' head')]+=items
  counts[n]['external_states']+=1;counts[n]['witness_chains_external']+=items
 print('by depth',counts,flush=True)
 for n,c in counts.items():
  assert c['witnessed']==c['witness_chains_in_lean']+c['witness_chains_external'],(n,c)
  assert grouped[n]==depthstates[n],(n,list((grouped[n]-depthstates[n]).values())[:10])
  cx=cross['summary']if n==2 else deep['summary'][str(n)]
  assert c['indexed']==cx['chains']==cx['accepted']
  assert c['conditioned']==(cx['counted']['chains']if n==2 else cx['counted'])
  assert c['witnessed']==(cx['counted']['witnessed']if n==2 else cx['with_state'])
  assert c['witness_chains_in_lean']==ks['summary'][str(n)]['chains_on_proved']
  assert c['witness_chains_external']==ks['summary'][str(n)]['chains_on_left_out']
 total=sum(counts.values(),Counter())
 assert total['witnessed']==59653 and total['witness_chains_in_lean']==46180
 report=dict(upstream='https://github.com/lamm-mit/FormalGen/tree/270a09927bb91dbad93856980f4d0db177644c81',
     method='Static checks of the upstream index, final predicates, witness coverage and archived source coordinates. No kernel execution in this audit.',
     conditioning='A final predicate whose definition is not the literal True. This test is syntactic.',
     counts=asdict(counts),totals=total,archives=zips,indexed_state_goals=len(ki['theorems']),additional_theorems=extras,
     unindexed_same_module_files=unindexed,ambiguous_unused_anchor_pairs=sum(len(h)>1 for h in starts.values()),positions=len(edges),module_count=len({x[0]for x in types}),ordered_pairs=len(pairs),condition_definitions=len(types),
     cross_summary_fields={k:cross['summary'][k]for k in ['mechanisms','part_proofs','part_proofs_used','within_chains']},
     data_files={p.name:hashed(p)for p in sorted(base.glob('*.json'))})
 Path('audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('audited',total,flush=True)
if __name__=='__main__':main()
