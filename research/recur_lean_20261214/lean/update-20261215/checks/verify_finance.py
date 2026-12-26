"""Audit for the 2026-12-14 finance snapshot. Only numeric inputs enter generated Lean statements."""
from pathlib import Path
import csv,io,collections,hashlib,json,math,argparse
from decimal import Decimal
ROOT=Path(__file__).resolve().parent
CO='co-cdt-mx-cat/audit_table.csv'
UK='uk-mtd-nl-box3/audit_table.csv'
SA='sa-vat-gstc/sample_60_summary.json'
MX='co-cdt-mx-cat/cetesdirecto.json'
def values(d):
    p,days,g,w,n=(int(d[k])for k in ('principal_cop','days','lean_gross_365','lean_ret_365','lean_net_365'))
    bp=Decimal(d['rate_ea_pct'])*100
    if bp!=int(bp):raise ValueError('Fractional basis point')
    c=math.gcd(days,365)
    if min(p,days,g,w,n,bp)<=0 or max(p,days,g,w,n,bp)>100000000:raise ValueError('Range')
    return p,int(bp),days//c,365//c,g,w,n
def data(blob):
    return list(csv.DictReader(io.StringIO(blob.decode('utf-8-sig'))))
def generate(blobs):
    co=data(blobs[CO]);uk=data(blobs[UK]);sa=json.loads(blobs[SA])['decisions'];mx=json.loads(blobs[MX])['results']
    NL=[r for r in uk if r['domain']=='NL_BOX3']
    UKM=[r for r in uk if r['domain']=='UK_MTD']
    sections={'CO':co,'UK':UKM,'NL':NL,'MX':mx,'SA':sa}
    for alt,vals in sections.items():
        if len(vals)!=len({json.dumps(r,sort_keys=True)for r in vals}):raise ValueError('Duplicate in '+alt)
    if tuple(map(len,sections.values()))!=(250,84,40,4,60):raise ValueError('Counts')
    if len({r['decision_id'] for r in sa})!=60:raise ValueError('Decisions')
    flags=[];groups={};residuals=collections.Counter()
    out=['/- Exact integer inequalities for Colombian gross interest and checks for rounded 4% withholding and net balances. -/',
         'set_option maxHeartbeats 800000',
         'def validReference (p r a b g w n : Nat) : Prop :=',
         '  (2*(p+g)-1)^b * 10000^a ≤ (2*p)^b * (10000+r)^a ∧',
         '  (2*p)^b * (10000+r)^a < (2*(p+g)+1)^b * 10000^a ∧',
         '  w = (4*g+50) / 100 ∧ n+w = g',
         '']
    for i,r in enumerate(co,1):
        v=values(r);p,bp,a,b,g,w,n=v
        if v not in groups:
            groups[v]=len(groups)+1
            lo=(2*(p+g)-1)**b*10000**a
            hi=(2*(p+g)+1)**b*10000**a
            if not(lo<=(2*p)**b*(10000+bp)**a<hi and w==(g*4+50)//100 and n+w==g):raise ValueError('Reference')
            out.append('example : validReference '+' '.join(map(str,v))+' := by unfold validReference; decide')
        for field in ('gross','ret','net'):
            if int(r['calc_'+field])-int(r['lean_'+field+'_365'])!=int(r['diff_'+field+'_cop']):raise ValueError('Difference')
        gap=int(r['calc_net'])+int(r['calc_ret'])-int(r['calc_gross'])
        residuals[gap]+=1
        flags.append({'table':'CO','row':i,'witness':groups[v],'amount_gap_COP':gap,'pass_label_differs_from_exact':'','euro_gap':''})
    bylab=collections.Counter()
    for i,r in enumerate(uk,1):
        if r['pass']not in ('True','False'):raise ValueError('Status label')
        passed=r['pass']=='True';same=r['actual']==r['expected']
        bylab[(r['domain'],passed,same)]+=1
        gap=''
        if passed!=same:
            def eur(v):return int(v.removeprefix('€').replace(',',''))
            gap=eur(r['actual'])-eur(r['expected'])
        flags.append({'table':r['domain'],'row':i,'witness':'','amount_gap_COP':'','pass_label_differs_from_exact':passed!=same,'euro_gap':gap})
    for r in mx:
        D=lambda k:Decimal(str(r[k]))
        if D('api_gross_mxn')-D('expected_gross_mxn')!=D('gross_diff_mxn'):raise ValueError('Gross')
        if D('api_isr_mxn')-D('expected_isr_090pct_365d_mxn')!=D('isr_diff_mxn'):raise ValueError('Withholding')
    counts={'rows':{k:len(v)for k,v in sections.items()},'unique_CO_witnesses':len(groups),
            'CO_reported_net_plus_withholding_minus_gross':{str(k):v for k,v in residuals.items()},
            'pass_and_exact_comparisons':[dict(country=c,publisher_pass=p,strings_match=m,count=n) for (c,p,m),n in sorted(bylab.items())],
            'decision_labels':dict(collections.Counter(v['category']for v in sa))}
    table=io.StringIO(newline='')
    w=csv.DictWriter(table,list(flags[0]));w.writeheader();w.writerows(flags)
    return counts,table.getvalue().encode('utf-8-sig'),('\n'.join(out)+'\n').encode()
def check(root):
    meta=json.loads((root/'manifest.json').read_bytes())
    blobs={}
    for p,v in meta['included'].items():
        q=root/'snapshot'/p
        if not q.resolve().is_relative_to((root/'snapshot').resolve()):raise ValueError(p)
        b=q.read_bytes()
        if hashlib.sha256(b).hexdigest()!=v['sha256']:raise ValueError(p)
        blobs[p]=b
    counts,t,lean=generate(blobs)
    if counts!=meta['audit'] or t!=(root/'row-checks.csv').read_bytes() or lean!=(root/'Check.lean').read_bytes():raise ValueError('Regeneration failed')
    return counts
if __name__=='__main__':print(json.dumps(check(ROOT),indent=2))
