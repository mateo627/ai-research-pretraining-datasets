"""Join exact source records by one-based position. No Lean code is run."""
import csv,argparse,hashlib,io,json,sys,zipfile
from pathlib import Path
import pyarrow.parquet as pq
HOME=Path(__file__).resolve().parent
def load(x):
    return json.loads((HOME/x).read_text(encoding="utf-8"))
def mappings():
    for batch in pq.ParquetFile(HOME/'alignments.parquet').iter_batches(batch_size=4096,use_threads=False):
        yield from batch.to_pylist()
def getfile(source,info):
    """Accept the Parquet file, the earlier HF ZIP or a local repository folder."""
    src=Path(source)
    if src.is_dir():src=src/info['path']
    if src.name.endswith('.zip'):
        with zipfile.ZipFile(src) as z:
            hit=[k for k in z.namelist()if k.endswith(info['path'])and z.getinfo(k).file_size==info['bytes']]
            if not hit:hit=[k for k in z.namelist()if k.endswith('.parquet')and z.getinfo(k).file_size==info['bytes']]
            if len(hit)!=1:raise ValueError("Choose the source Parquet named in huggingface.json")
            payload=z.read(hit[0])
    else:
        if src.stat().st_size!=info['bytes']:raise ValueError("Unexpected source size")
        payload=src.read_bytes()
    if hashlib.sha256(payload).hexdigest()!=info['sha256']:raise ValueError("Unexpected source digest")
    return io.BytesIO(payload)
def selected(source,info,which):
    idx=0;result={}
    raw=getfile(source,info)
    pf=pq.ParquetFile(raw)
    if pf.metadata.num_rows!=info['rows']:raise ValueError("Row count")
    for batch in pf.iter_batches(batch_size=2048,columns=['symbolic_name','type','statement','proof','filename','commit'],use_threads=False):
        for j in range(1,len(batch)+1):
            pos=idx+j
            if pos not in which:continue
            r=batch.slice(j-1,1).to_pylist()[0]
            if r['commit']!=info['source_commit']:raise ValueError("Unexpected source commit")
            result[pos]=r
        idx+=len(batch)
        if len(result)==len(which):break
    if set(result)!=which:raise ValueError("Missing selected positions")
    return result
def paired(a,b,keep):
    info=load('huggingface.json')
    rows3=selected(a,info[0],{x['hf3_row'] for x in keep})
    rows4=selected(b,info[1],{x['hf4_row'] for x in keep})
    for q in keep:
        left=rows3[q['hf3_row']];right=rows4[q['hf4_row']]
        for r,i in ((left,'3'),(right,'4')):
            if (r['symbolic_name'],r['filename'],r['type'])!=(q['lean'+i],q['hf'+i+'_path'],q['hf'+i+'_kind']):
                raise ValueError("Incorrect pointer")
        yield {"alignment":q,"source":left,"target":right}
def filtered(split,mode):
    if mode=='full':return None
    ids=set()
    with (HOME/'candidate-flags.csv').open(encoding='utf-8',newline='')as f:
        for row in csv.DictReader(f):
            if row['split']==split and row['target_'+mode]=='1':ids.add(int(row['id']))
    return ids
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--split',choices=['train','validation','test','all','other'],default='train')
    ap.add_argument('--screen',choices=['full','fresh','exclusive'],default='full',help='Choose all, exclude target matches to training, or exclude matches to any other split')
    ap.add_argument('--domain')
    ap.add_argument('--subdomain')
    ap.add_argument('--limit',type=int)
    ap.add_argument('--source3',type=Path)
    ap.add_argument('--source4',type=Path)
    a=ap.parse_args()
    if bool(a.source3)!=bool(a.source4):ap.error('Specify both sources together')
    if a.limit is not None and a.limit<=0:ap.error('Choose a positive limit')
    if a.source3 and a.split in ('other','all'):ap.error('Select one candidate split to join theorem records')
    if a.screen=='fresh'and a.split not in ('validation','test'):ap.error('Use --screen fresh with a held-out split')
    if a.screen!='full'and a.split in ('all','other'):ap.error('Text screens require a candidate split')
    ids=filtered(a.split,a.screen)
    keep=[]
    for q in mappings():
        if a.split!='all' and a.split!=q['split']:continue
        if ids is not None and q['id']not in ids:continue
        if a.domain and q['domain']!=a.domain:continue
        if a.subdomain and q['subdomain']!=a.subdomain:continue
        keep.append(q)
        if len(keep)==a.limit:break
    for item in (paired(a.source3,a.source4,keep) if a.source3 and keep else keep):
        print(json.dumps(item,ensure_ascii=False,separators=(',',':')))
    print(f'{len(keep):,} rows',file=sys.stderr)
if __name__=='__main__':main()
