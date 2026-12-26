"""Verify the research tables. With a local Git repository, also recompute the line counts."""
import argparse,csv,json,hashlib,itertools,subprocess
from datetime import datetime
from pathlib import Path

HERE=Path(__file__).resolve().parent
def js(name):return json.loads((HERE/(name+'.json')).read_bytes())
def rows(name):
    with (HERE/(name+'.csv')).open(encoding='utf8',newline='')as fp:yield from csv.DictReader(fp)
def check():
    if not __debug__:raise SystemExit('Enable Python assertions.')
    d=js('measurements');v=js('Summary');h=v['HF'];p,q=js('releases')
    assert q['number']==9 and p['number']==8
    def dt(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
    assert int((dt(q['merged_at'])-dt(p['merged_at'])).total_seconds())==224259
    assert d['diff']['entire']['added']==q['additions']==155503
    assert d['diff']['sources']==dict(added=98716,deleted=21,files=669,fresh=661,sha=669)
    assert d['diff']['Beal']['files']==655 and d['diff']['Beal']['added']==98128
    assert v['head']==q['head_sha']and v['base']==q['base_sha']
    assert v['modules']==v['distinct_sha256']+v['identical_paths']==212302
    sub=list(rows('Subjects'));assert sum(int(x['modules'])for x in sub)==v['modules']
    assert len({r['domain']for r in sub})==v['domains']==23
    assert len({(r['domain'],r['subdomain'])for r in sub})==v['pairs']==1019
    refs=list(rows('Challenges'));assert len(refs)==len({v['name']for v in refs})==458
    assert len(set(r['solution']for r in refs))==451
    assert sum(bool(r['hf_id'])for r in refs)==h['checked_challenges']==455
    assert sum(bool(r['sft_id'])for r in refs)==h['matched_sft_refs']==453
    assert sum(int(r['solution_files'])for r in refs)==v['solution_associations']
    sets={x['name']:int(x['solution_files'])for x in refs}
    pairs={}
    for r in rows('Overlap'):
        x,y=r['left'],r['right'];n=int(r['shared'])
        assert x!=y and n>0 and n+int(r['left_only'])==sets[x] and n+int(r['right_only'])==sets[y]
        k=tuple(sorted([x,y]));assert k not in pairs;pairs[k]=n
    assert len(pairs)==v['nonzero_pairs']
    for m,n in v['fermat_overlap'].items():
        if m!='FermatLastTheorem':assert pairs[tuple(sorted([m,'FermatLastTheorem']))]==n
    imp=v['imports']
    assert imp['hf_unique_edges']==imp['overlap_edges']+imp['metadata_only']
    assert imp['lean_unique_edges']==imp['overlap_edges']+imp['declared_only']
    assert imp['files_missing']+imp['files_extra']-imp['both']==imp['different_files']
    parts=list(rows('Hugging-Face-parts'))
    assert len(parts)==h['parts']==32
    assert sum(int(q['rows'])for q in parts if q['config']=='lean_modules')==h['checked_modules']==210925
    n=0
    for row in rows('finite'):
        a,b=int(row['X']),int(row['Y'])
        assert int(row['pairs'])==(a*(a+1)//2 if row['search']!='full65' else a*b)
        assert int(row['primitive_sums'])==int(row['primitive_differences'])==0
        if row['search'].startswith('full'):n+=int(row['pairs'])
    assert n==36322495092
    assert len(js('check-pairs'))==61
    print('Release metadata, topic totals, challenge sizes, import counts and arithmetic tables agree.')
def verify_git(repository):
    p,q=js('releases')
    def git(*args):
        return subprocess.check_output(['git','-C',str(repository),*args],stdin=subprocess.DEVNULL)
    def tree(h):return git('rev-parse',h+'^{tree}').decode().strip()
    assert tree(q['base_sha'])==tree(p['head_sha'])==tree(p['merge_commit_sha'])
    assert tree(q['head_sha'])==tree(q['merge_commit_sha'])
    raw=git('diff','--no-ext-diff','--no-textconv','--no-renames','--numstat','-z',q['base_sha'],q['head_sha'])
    rows=[v.decode().split('\t',2)for v in raw.rstrip(b'\0').split(b'\0')]
    diff=js('measurements')['diff']
    for key,fn in [('entire',lambda x:True),('sources',lambda x:x.endswith('.lean')),('Beal',lambda x:x.startswith('lean/OAI/NumberTheory/Beal/')and x.endswith('.lean'))]:
        sub=[v for v in rows if fn(v[2])]
        assert len(sub)==diff[key]['files']
        for i,k in enumerate(['added','deleted']):
            assert sum(int(v[i])for v in sub if v[i]!='-')==diff[key][k],k
    print('The two release trees and the three change counts agree with local Git.')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--git',type=Path)
    args=ap.parse_args()
    check()
    if args.git:verify_git(args.git)
