"""Match independent pair runs against all lines of the two published logs."""
import csv,sys,pathlib,hashlib
def check(fp,base):
    with fp.open(encoding='ascii')as f: a,b,c=csv.DictReader(f)
    assert [t['search']for t in [a,b,c]]==['powers57','full57','full65']
    def hit(q,absdiff):
        t='|y-x|' if absdiff else 'y-x'
        return ['x+y hits={sums} coprime={primitive_sums}'.format_map(q),t+' hits={differences} coprime={primitive_differences}'.format_map(q)]
    assert a["X"]==a["Y"] and int(a["pairs"])==int(a["X"])*(int(a["X"])+1)//2
    simple=[f'N={2**57} |S|={a["X"]} |T|={a["T"]} pairs={a["pairs"]}']+hit(a,False)
    exact=[]
    for k,m in ((57,b),(65,c)):
        x,y=map(int,[m['X'],m['Y']])
        assert int(m['pairs'])==(x*(x+1)//2 if k==57 else x*y)
        exact+=['N=2^'+str(k)+' |X|={X} |Y|={Y} |T|={T}'.format_map(m),'pairs='+m['pairs']]+hit(m,True)+['mod 2^64: sx={sx} sy={sy} dx={dx} dy={dy}'.format_map(m)]
    for name,ls in [('direct',simple),('exact',exact)]:
        file=base/name/(name+'.log')
        assert file.read_text().splitlines()==(2 if name=='direct'else 1)*ls,(name,repr(ls))
        print(name,'matched every published line',hashlib.sha256(file.read_bytes()).hexdigest())
    print('Counts',int(a['pairs']),int(b['pairs'])+int(c['pairs']))
if __name__=='__main__':
    if len(sys.argv)!=3 or not __debug__:raise SystemExit('python check_finite.py finite.csv <path to the Beal preprint verification directory>')
    check(*(pathlib.Path(p)for p in sys.argv[1:]))
