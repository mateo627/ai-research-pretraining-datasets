"""Recompute structural indices from the historical El Salvador Lean data. Uses Python 3.10+."""
import json,io,csv,collections,hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
base='CodigoTributario/'
F={'CT':('Indice','ClausulasDatos','codigo-tributario-oea.txt'),
   'IVA':('Iva/Datos','Iva/Datos','ley-iva-oea.txt'),
   'Renta':('Renta/Datos','Renta/Datos','ley-impuesto-renta-oea.txt')}
HIST='informes/historico-2009.json'
REVIEW='informes/revision-fase-ii.json'
def dig(b):return hashlib.sha256(b).hexdigest()
def as_csv(rows):
    table=io.StringIO(newline='');w=csv.DictWriter(table,list(rows[0]))
    w.writeheader();w.writerows(rows)
    return table.getvalue().encode('utf-8-sig')
def valid(p,msg='Failed comparison'):
    if not p:raise ValueError(msg)
def index(blobs):
    loc=r'  ⟨⟨(\d+), "([^"]+)"⟩, "([^"]*)", (\d+), (\d+), (true|false)⟩,?'
    head=r'  ⟨⟨(\d+), "([^"]+)"⟩, (?:(?:some ⟨(\d+), (\d+), (\d+), (\d+)⟩)|none), #\['
    clause=r'    ⟨(\d+), \.([A-Za-z]+)(?: ([^,]+))?, (?:none|some (\d+)), ⟨(\d+), (\d+), (\d+), (\d+)⟩⟩,?'
    articles=[];spans=[];source={};stats={}
    for law,(locname,clname,text) in F.items():
        locfile=base+locname+'.lean';clfile=base+clname+'.lean';trans='fuentes/'+text
        lines=blobs[trans].decode('utf-8-sig').split('\n')
        source[trans]=lines
        def span(u,v):
            valid(1<=u<=v<=len(lines),'line range')
            b='\n'.join(lines[u-1:v]).encode()
            valid(b.strip(),'empty span')
            return dig(b)
        start=len(spans)
        ids={};groups={}
        for i,line in enumerate(blobs[locfile].decode().splitlines(),1):
            m=re.fullmatch(loc,line)
            if not m:continue
            d,a,t,p,s,r=m.groups();key=f'{law}/{d}/{a}'
            valid(key not in ids,'article')
            ids[key]=dict(code=law,article=key,decree=int(d),label=a,title=t,page=int(p),opening_line=int(s),
                          repealed=r=='true',index_path=locfile,index_line=i)
        key=None
        for i,line in enumerate(blobs[clfile].decode().splitlines(),1):
            h=re.fullmatch(head,line)
            if h:
                d,a,u,v,m,n=h.groups()
                key=f'{law}/{d}/{a}'
                valid(key in ids and key not in groups,key)
                groups[key]=[]
                ids[key].update(heading_begin=u or '',heading_end=v or '',heading_hash=span(int(u),int(v)) if u else '',
                                table=clfile,table_line=i,transcript=trans)
            elif line.startswith('    ⟨'):
                m=re.fullmatch(clause,line)
                valid(m is not None,line[:120])
                ordno,kind,label,parent,u,v,f,l=m.groups()
                ordno,u,v,f,l=map(int,(ordno,u,v,f,l))
                valid(ordno==len(groups[key])+1,line)
                valid(parent is None or 1<=int(parent)<ordno,'parent')
                valid(0<f<=l,'page')
                valid(not groups[key] or groups[key][-1]['last_line']<u,'overlap')
                entry=dict(article=key,ordinal=ordno,kind=kind,marker=(label or '').strip('"'),parent=int(parent) if parent else '',
                           first_line=u,last_line=v,first_page=f,last_page=l,lean_line=i,transcript_sha256=span(u,v))
                groups[key].append(entry);spans.append(entry)
            elif line.startswith('  ⟨⟨'):valid(re.fullmatch(loc,line),line)
        valid(set(ids)==set(groups),(len(ids),len(groups)))
        for k,a in ids.items():
            arr=groups[k];a['clauses']=len(arr)
            valid(arr and arr[0]['first_line']==a['opening_line'] and arr[0]['first_page']==a['page'],(k,a['opening_line'],arr[:1]))
            articles.append(a)
        data=spans[start:]
        stats[law]={'articles':len(ids),'marked_repealed':sum(v['repealed']for v in ids.values()),'clauses':len(data),
                    'parents':sum(bool(r['parent'])for r in data),'forms':dict(collections.Counter(r['kind']for r in data))}
    hist=json.loads(blobs[HIST]);review=json.loads(blobs[REVIEW]);items=review['hallazgos']
    valid(hist['failed']==len(hist['findings'])==len(items)==22)
    valid([t['id']for t in items]==list(range(1,23)),'finding numbering')
    cross=[]
    for kind,rows in [('findings',hist['findings']),('observations',hist['observations'])]:
        for i,s in enumerate(rows,1):
            hits=re.findall(r'\((fuentes/[^)#]+)#L(\d+)-L(\d+)\)',s)
            valid(len(hits)==s.count('#L'),'reference format')
            for j,(path,u,v)in enumerate(hits,1):
                lines=source[path];u=int(u);v=int(v);valid(1<=u<=v<=len(lines))
                raw='\n'.join(lines[u-1:v]).encode();valid(raw.strip())
                cross.append(dict(section=kind,record=i,citation=j,path=path,first_line=u,last_line=v,sha256=dig(raw)))
    stats['review']={'historical_checks':hist['total'],'findings':len(items),'observations':len(hist['observations']),
                     'citations':len(cross),'statuses':dict(collections.Counter(v['estado']for v in items))}
    return stats,{'article-index.csv':as_csv(articles),'clause-index.csv':as_csv(spans),'citation-index.csv':as_csv(cross)}
def check(root=ROOT):
    manifest=json.loads((root/'manifest.json').read_bytes())
    src={}
    for path,v in manifest['files'].items():
        f=root/'files'/path
        valid(f.resolve().is_relative_to((root/'files').resolve()))
        data=f.read_bytes()
        valid(dig(data)==v['sha256'],path)
        src[path]=data
    counts,idx=index(src)
    valid(manifest['counts']==counts)
    for p,b in idx.items():valid(b==(root/p).read_bytes(),p)
    return counts
if __name__=='__main__':print(json.dumps(check(),indent=2))
