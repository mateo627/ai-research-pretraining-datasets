"""Offline checks of the stored declaration and certificate links."""
from pathlib import Path
from fractions import Fraction
import re,json,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return ' '.join(t.split())
def rational_at(v,ks):
    for k in ks:v=v[k]
    return Fraction(str(v))
def quantity(s):
    def value(x):
        parts=x.split('^')
        assert len(parts)in [1,2]and all(re.fullmatch('[0-9]{1,2200}',a.strip())for a in parts)
        if len(parts)==1:return int(parts[0])
        assert int(parts[1])<=4096 and len(parts[0])<=16
        return pow(int(parts[0]),int(parts[1]))
    fields=s.split('/');assert len(fields)in [1,2]
    return Fraction(value(fields[0]),value(fields[1]) if len(fields)==2 else 1)
def main():
    for l in Path('SHA256SUMS.txt').read_text().splitlines():
        d,p=l.split('  ',1);assert sha(Path(p).read_bytes())==d,p
    def read(p):return list(map(json.loads,Path(p+'.jsonl').read_text(encoding='utf-8').splitlines()))
    files={k['path']:k for k in read('paths')}
    cache={};lookup={}
    for p,f in files.items():
        if not f['member']:continue
        b=Path(f['member']).read_bytes()
        assert sha(b)==f['sha256']and len(b)==f['bytes'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==f['git_blob']
        assert lookup.setdefault(sha(b),f['member'])==f['member']
        cache[p]=b
    claims=read('claims');names=set();keys=0;anchors=0
    assert len(claims)==len({t['claim_id']for t in claims})==71
    for row in claims:
        lines=cache[row['lean_path']].decode().split('\n');body=[]
        for u in row['declarations']:
            name=(row['lean_path'],u['name'])
            assert name not in names;names.add(name)
            l=lines[u['line']-1];assert l.startswith(u['name'],u['column']-1)and sha(l.encode())==u['line_sha256']
            chunk='\n'.join(lines[u['line']-1:u['end_line']])
            assert sha(chunk.encode())==u['body_sha256'];body.append(chunk)
        for q in row['citations']:
            assert q['path']in files and q['first']<=q['last'] and q['anchor_sha256'];anchors+=1
        for q in row['certificates']:
            val=rational_at(json.loads(cache[q['path']]),q['keys'])
            assert val==quantity(q['literal']) and norm(q['literal'])in norm(' '.join(body))
            assert val==Fraction(int(q['numerator']),int(q['denominator']));keys+=1
    assert (len(names),anchors,keys)==(134,171,70)
    print('Offline verification passed',len(claims),'claims',len(names),'declarations',keys,'exact values',anchors,'external source references')
if __name__=='__main__':main()
