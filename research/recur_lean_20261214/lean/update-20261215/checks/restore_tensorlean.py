"""Use Python 3.10+ to verify all 6 volumes and optionally recover one source tree in a new folder."""
from pathlib import Path
import argparse,csv,hashlib,io,json,re,zipfile
def require(ok,msg):
    if not ok:raise ValueError(msg)
def digest(data):return hashlib.sha256(data).hexdigest()
def sha_file(path):
    h=hashlib.sha256()
    with path.open('rb')as stream:
        for b in iter(lambda:stream.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def asset(root,p):
    require('\\' not in p and (root/p).resolve().is_relative_to(root.resolve()) and '..'not in Path(p).parts,'Untrusted input path')
    return root/p
def recover(folder,edition,dest=None,library=None):
    root=Path(__file__).resolve().parent
    docs=set()
    for s in (root/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        h,p=s.split('  ',1)
        require(p not in docs and sha_file(asset(root,p))==h,p)
        docs.add(p)
    rows=list(csv.DictReader(io.StringIO((root/'files.csv').read_text(encoding='utf-8-sig'))))
    require(len(rows)==len({x['sha256']for x in rows})==6558,'release manifest or duplicate')
    volumes=json.loads((root/'volumes.json').read_text(encoding='utf8'))
    require(len(volumes)==6,'volume count')
    selected={'github':'GH_object','huggingface':'HF_object'}[edition]
    expected={'github':6349,'huggingface':6509}[edition]
    targets={x['path']for x in rows if x[selected]}
    require(len(targets)==expected,'tree size')
    for v in volumes:
        p=asset(folder,v['name'])
        require(p.is_file()and p.stat().st_size==v['bytes']and sha_file(p)==v['sha256'],v['name'])
    for p in targets:
        require(bool(re.fullmatch(r'[a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)*\.lean',p))and '..'not in Path(p).parts,p)
    if dest is not None:
        dest.mkdir(parents=True,exist_ok=False)
        for p in ['LICENSE','lean-toolchain','lakefile.toml','README-'+edition+'.md']:
            raw=(root/'original'/p).read_bytes()
            with (dest/('README.md'if p.endswith('.md')else p)).open('xb')as output:output.write(raw)
    found=set();unique=set();total=0
    for v in volumes:
        src=asset(folder,v['name'])
        entries={x['member']:x for x in rows if x['archive']==src.name}
        with zipfile.ZipFile(src)as z:
            require(len(set(z.namelist()))==len(z.namelist()),src.name)
            require(set(entries)=={i for i in z.namelist()if i.endswith('.lean')},'member list')
            for name,r in entries.items():
                size=int(r['bytes'])
                require(0<size<=100_000_000 and z.getinfo(name).file_size==size,name)
                data=z.read(name)
                require(r['sha256']==digest(data) and r['sha256']not in unique,name)
                unique.add(r['sha256'])
                if not r[selected]:continue
                if selected=='GH_object' or r['source_id_kind']=='Git blob':
                    h=hashlib.sha1(b'blob '+str(size).encode()+b'\0'+data).hexdigest()
                    require(h==r[selected],'Git hash')
                else:require(r['sha256']==r['lfs_content_sha256'],'LFS content hash')
                p=r['path']
                require(p not in found,p)
                if dest is not None and (library is None or library==r["library"]):
                    fp=asset(dest,p)
                    fp.parent.mkdir(parents=True,exist_ok=True)
                    with fp.open('xb')as f:f.write(data)
                found.add(p);total+=len(data)
    require(found==targets and len(unique)==6558,'selection')
    print('Verified 6,558 distinct Lean files. Selected',edition,len(found),'files,',total,'bytes.')
    return len(found),total
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--volumes',type=Path,required=True,help='Folder with six data ZIPs')
    parser.add_argument('--edition',choices=['github','huggingface'],required=True)
    parser.add_argument('--out',type=Path,help='New output directory. Omit to verify without writing.')
    parser.add_argument('--library',choices=['DeepGEMM','FA2','FA3','FA4','Lowered'],help='Write only this library. Integrity checks still cover the complete release.')
    opts=parser.parse_args()
    recover(opts.volumes,opts.edition,opts.out,opts.library)
