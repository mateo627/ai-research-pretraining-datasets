"""Stream selected PureLean records from adjacent ZIP volumes. Does not execute Lean."""
import argparse,hashlib,io,json,sys,zipfile
from pathlib import Path
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parent
def read(folder,subset=None,use='first_goal',domain=None,subdomain=None):
    files=json.loads((ROOT/'files.json').read_text(encoding='utf-8'))
    allowed={use}if isinstance(use,str)else set(use)
    if not allowed<=set(json.loads((ROOT/'use.json').read_text(encoding='utf-8'))):
        raise ValueError("Unknown use")
    for f in files:
        if subset is not None and not (f['subset']==subset or subset=='validation' and f['subset'].startswith('validation_')):continue
        if not allowed&set(f['use']):continue
        if not any((domain is None or x['domain']==domain)and(subdomain is None or x['subdomain']==subdomain)for x in f['topics']):continue
        with zipfile.ZipFile(Path(folder)/f['archive'])as z:
            payload=z.read(f['file'])
        if hashlib.sha256(payload).hexdigest()!=f['sha256']:raise ValueError(f['file'])
        for b in pq.ParquetFile(io.BytesIO(payload)).iter_batches(batch_size=512,use_threads=False):
            for r in b.to_pylist():
                if r['use']not in allowed:continue
                if domain and r['domain']!=domain:continue
                if subdomain and r['subdomain']!=subdomain:continue
                if r['goal_group']is not None:r['goal_group']=r['goal_group'].hex()
                yield r
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('zip_folder',type=Path)
    p.add_argument('--subset',choices=['sft','pretrain_2k','pretrain_8k','validation','validation_comp','validation_mathlib','validation_long'])
    p.add_argument('--use',choices=['first_goal','alternative','context','review','validation'],default='first_goal')
    p.add_argument('--domain')
    p.add_argument('--subdomain')
    p.add_argument('--limit',type=int,help='Maximum records to print')
    opts=p.parse_args()
    if opts.limit is not None and opts.limit<1:p.error("The limit must be positive")
    if opts.subset and opts.subset.startswith('validation')and opts.use!='validation':
        p.error("Use --use validation to read the held-out panel")
    if opts.subset and not opts.subset.startswith('validation')and opts.use=='validation':
        p.error("Validation rows are only in the validation volume")
    count=0
    for row in read(opts.zip_folder,opts.subset,opts.use,opts.domain,opts.subdomain):
        print(json.dumps(row,ensure_ascii=False,separators=(',',':')))
        count+=1
        if count==opts.limit:break
    print(f'{count:,} selected',file=sys.stderr)
