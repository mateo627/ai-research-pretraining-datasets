"""Recalculate figures 9 to 12 of the Anthropic Institute article from its public chart CSV.
Supply the matching archived HTML as the sole argument to avoid network requests. Uses data only.
"""
from pathlib import Path
import collections,csv,hashlib,io,json,math,re,statistics,sys,urllib.request
URL='https://www.anthropic.com/institute/scaling-agents'
DATE='2026-12-15'
WANT='63be07dbf1a6ed412f86ab26de531671177aa7a9695f223755e210c985bfc372'
def fingerprint(b):return hashlib.sha256(b).hexdigest()
def datasets(doc):
    # Read the serialized text blocks as JSON. No script execution.
    parts=[]
    for p in re.findall(r'<script[^>]*>(.*?)</script>',doc,re.S):
        if p.startswith('self.__next_f.push([1,'):
            x=json.JSONDecoder().raw_decode(p[len('self.__next_f.push('):])[0]
            if isinstance(x[1],str):parts.append(x[1])
    t=''.join(parts)
    for m in re.finditer(r'\{"_key":"[^"]+","_type":"chart"',t):
        r=json.JSONDecoder().raw_decode(t[m.start():])[0]
        if r['_key'] not in {'d138','f9','f10a','f10b','d177'}:continue
        data=r['data']
        if data.startswith('$'):
            assert re.fullmatch(r'\$[a-f0-9]+',data)
            x=re.search(data[1:]+r':T([0-9a-f]+),',t)
            count=int(x[1],16)
            assert 0<count<100000
            data=t[x.end():].encode()[:count].decode()
        yield r['_key'],dict(title=r['title'],csv_sha256=fingerprint(data.encode()),rows=list(csv.DictReader(io.StringIO(data))))
def source(b):
    t=b.decode('utf-8')
    assert 'The two loops may feed each other.' in t
    assert 'training-step test' in t
    data=dict(datasets(t))
    assert len(data)==5
    def series(k):
        out=collections.defaultdict(list)
        for r in data[k]['rows']:
            out[r['series']].append([float(r[x]) for x in ('x','y')])
        return dict(out)
    def terminal(s):
        out={}
        for k,v in s.items():
            assert v[0]==[0.,1.] and v[-1][0]==3 and v==sorted(v)
            assert all(b[1]>=a[1] for a,b in zip(v,v[1:]))
            out[k]=v[-1][1]
        return out
    mythos=series('d138')
    m=terminal(mythos)
    assert set(m)=={'1','5','10','20','30'}
    def cross(k,target):return min(x for x,y in mythos[k]if y>=target)
    h={i:cross(i,m['5']) for i in ('5','20')}
    f=collections.defaultdict(list)
    for r in data['f9']['rows']:
        assert float(r['label'])==float(r['value'])
        f[r['group']].append(float(r['value']))
    factors=sum(f.values(),[])
    assert len(factors)==14
    hours,tokens=series('f10a'),series('f10b')
    tradeoff={}
    for pct in (50,95):
        k='e'+str(pct)
        ht,tt=hours[k],tokens[k]
        assert len(ht)==len(tt)==2 and all(y==pct for x,y in ht+tt)
        tradeoff[pct]=dict(hours_10=ht[1][0],hours_100=ht[0][0],tokens_pct_10=tt[0][0],tokens_pct_100=tt[1][0],
                          speed=ht[1][0]/ht[0][0],token_cost=tt[1][0]/tt[0][0])
    op=terminal(series('d177'))
    names={r['series']:r['label'].split('|')[-1]for r in data['d177']['rows']if r['label'].startswith('|Claude')}
    four={names[k]:v for k,v in op.items()}
    assert set(four)=={'Claude Opus 4.8','Claude Opus 5','Claude Opus 5.5'}
    assert round(four['Claude Opus 5'],1)==1.4 and round(four['Claude Opus 5.5'],1)==2.2
    # Matched precision from text for the four cells. Only the four-agent series is in Fig. 12.
    approximate={'Opus 5':[1.2,1.4],'Opus 5.5':[1.9,2.2]}
    a,b1=approximate['Opus 5'];c,d=approximate['Opus 5.5']
    # Rounding sensitivity, conditional on nearest tenth, not a confidence interval.
    delta=d-b1-c+a
    interaction=d*a/(b1*c)
    lower=(d-.05)*(a-.05)/((b1+.05)*(c+.05))
    upper=(d+.05)*(a+.05)/((b1-.05)*(c-.05))
    return dict(url=URL,date=DATE,snapshot=fingerprint(b),same_html=fingerprint(b)==WANT,
                charts={k:dict(title=v['title'],csv_sha256=v['csv_sha256'],n=len(v['rows']))for k,v in data.items()},
                fig9=dict(model='Mythos 5',speed_at_3h=m,first_record_at_or_above_five_final_hours=h,
                          reference_hours=3,ratio_to_three=3/h['20'],lambda_to_three=math.log(3/h['20'],4)),
                fig10=dict(model='Fable 5.2',values=dict(f),n=len(factors),min=min(factors),max=max(factors),median=statistics.median(factors)),
                fig11=dict(model='Fable 5.2',thresholds=tradeoff),
                fig12=dict(four_agents_speed_at_3h=four),
                paragraph=dict(approximate_speed_for_one_and_four=approximate,
                               time_remaining_pct={k:[100/x for x in v]for k,v in approximate.items()},
                               model_change_at_1=c/a,model_change_at_4=d/b1,team_change_at_5=b1/a,team_change_at_5_5=d/c,
                               additive_delta=delta,multiplicative_interaction=interaction,
                               rounding_sensitivity=[lower,upper]))
if __name__=='__main__':
    blob=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(URL,timeout=40).read(10_000_000)
    print(json.dumps(source(blob),ensure_ascii=False,sort_keys=True,indent=2))
