"""Partition connected path groups before training. No model evaluations are used."""
import collections

def split(groups):
    # Try to balance 80/10/10 within each project on all files and three filters.
    basis=[]
    for project in ('leansnippets','Spectral'):
        for mode in ('all','separate','unflagged','both'):
            basis.append((project,mode))
    counts={}
    for group,items in groups.items():
        c=collections.Counter()
        for r in items:
            if r['reason']!='include':continue
            k=r['group'];c[k,'all']+=1
            if not int(r['related_to_earlier']):c[k,'separate']+=1
            if not int(r['proof_marker']):c[k,'unflagged']+=1
            if not int(r['related_to_earlier'])and not int(r['proof_marker']):c[k,'both']+=1
        if c:counts[group]=tuple(c[v]for v in basis)
    totals=list(map(sum,zip(*counts.values())))
    weights=[(8,2,2,2)[j%4] /max(15,n)for j,n in enumerate(totals)]
    objective=(8,1,1)
    def gap(assigned,part,inc):
        # Change in sum of weighted squared deviations. Absolute scale is arbitrary.
        return sum(w*d*(2*(10*x-r*total)+10*d)for x,d,total,w,r in
            zip(assigned[part],inc,totals,weights,[objective[part]]*len(totals))if d)
    loads=[[0 for _ in basis]for _ in objective]
    allocation={}
    def put(k,j):
        if k in allocation:
            a=allocation[k]
            loads[a]=[y-x for y,x in zip(loads[a],counts[k])]
        loads[j]=[y+x for y,x in zip(loads[j],counts[k])]
        allocation[k]=j
    order=sorted(counts,key=lambda k:(-sum(w*x*x for w,x in zip(weights,counts[k])),k))
    for k in order:
        put(k,min(range(3),key=lambda j:gap(loads,j,counts[k])))
    # Keep the best strict improvement from moving a group or exchanging two.
    for _ in range(1000):
        best=-1e-9;edit=None
        for it,k in enumerate(order):
            a=allocation[k]
            for other in [*order[it+1:],0,-1,-2]:
                b=allocation[other]if other>0 else -other
                if a==b:continue
                step=tuple(x-y for x,y in zip(counts[k],counts[other]))if other>0 else counts[k]
                delta=gap(loads,a,[-x for x in step])+gap(loads,b,step)
                if delta<best:
                    edit=(k,b,other,a);best=delta
        if edit is None:break
        k,b,other,a=edit
        put(k,b)
        if other>0:put(other,a)
    return {k:('train','validation','test')[j]for k,j in allocation.items()}
