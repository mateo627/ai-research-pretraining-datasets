"""Restore the frozen evaluation files offline. Does not compile generated code."""
from pathlib import Path
import argparse,hashlib,json,sys,re
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,reason):
    if not x:raise ValueError(reason)
def rows(buf):return list(map(json.loads,buf.splitlines()))
def dump(q):return (json.dumps(q,separators=(',',':'),ensure_ascii=False,allow_nan=False).replace('/','\\/')+'\n').encode('utf8')
def reconstruct(files):
    pool={}
    for entry in rows(files['data/strings.jsonl']):
        k=entry['sha256']
        content=entry['text']
        need(k==sha(content.encode())and k not in pool,'invalid string')
        pool[k]=content
    records=[];keys=set();used=set()
    for row in rows(files['data/trials.refs.jsonl']):
        for col in ['system','prompt','response']:
            k=row[col]
            if k is not None:
                used.add(k)
                row[col]=pool[k]
        key=row['model']+'/'+row['trial_id']
        need(key==row['record_id']and key not in keys,'duplicate or inconsistent trial')
        need(row['prompt_sha']==sha(row['prompt'].encode())[:16],'prompt digest')
        keys.add(key)
        records.append(dump(row))
    need(used==pool.keys()and len(keys)==1478,'orphan text or missing trial')
    original={'data/trials.jsonl':b''.join(records)}
    info=json.loads(files['sources.json'])
    for entry in info['hugging_face']['files']:
        name=entry['path']
        need(bool(re.fullmatch(r'data/[a-z_]+\.jsonl',name)),'invalid name')
        if name!='data/trials.jsonl':original[name]=files[name]
        need(entry['sha256']==sha(original[name]) and len(original[name].splitlines())==entry['rows'],name)
    need(len(original)==7,'wrong number of configurations')
    return original
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,help='Write the 7 original data files into a new directory')
    opts=ap.parse_args()
    root=Path(__file__).resolve().parent
    files={}
    for row in (root/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        h,p=row.split('  ',1);path=(root/p).resolve()
        need(path.is_relative_to(root)and p not in files,'path error')
        files[p]=path.read_bytes()
        need(sha(files[p])==h,p)
    original=reconstruct(files)
    print('Verified',len(files),'archive members and',len(original),'original data files with',sum(len(b.splitlines())for b in original.values()),'rows.')
    if opts.out is not None:
        opts.out.mkdir(parents=True,exist_ok=False)
        (opts.out/'data').mkdir()
        for name,b in original.items():
            with (opts.out/name).open('xb')as f:f.write(b)
        print('Restored',opts.out/'data')
if __name__=='__main__':main()
