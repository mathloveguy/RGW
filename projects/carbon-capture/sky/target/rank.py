"""Rank complete prospective recipes without dropping difficult feed conditions."""
from pathlib import Path
from collections import Counter
import csv, math, sys
from space import recipes,WEATHERS,NAMES
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'amine'))
from score import gate,num,group,ledger,BASE,RESEARCH,robust,save


def utilization(rows,utility,level,limit):
    # At fixed prices find the largest common multiplier on the power and
    # heat tariffs consistent with a fixed total allowance. A sublevel test
    # is convex in layer depth (all coefficients nonnegative).
    def money(L):
        d=[ledger(g,utility,level,L) for g in rows]
        return min((limit-x['resin']-x['area'])/x['utility'] for x in d)
    lo=.006;hi=.030
    if money(hi)<=0:return 0,hi
    for _ in range(40):
        a=(2*lo+hi)/3.;b=(lo+2*hi)/3.
        if money(a)<money(b):lo=a
        else:hi=b
    L=(lo+hi)/2
    return money(L),L


def reader(path):
    with Path(path).open() as f:
        it=csv.DictReader(f)
        for i,*z in recipes():
            info=dict(zip(NAMES[4:],z))
            assert len(info)==len(z)
            rows=[]
            for v in [0,1]:
                block=[]
                for t,rh in WEATHERS:
                    d=num(next(it))
                    assert (d['id'],d['v'],d['T'],d['a'])==(i,v,t,rh)
                    d['status']=gate(d)
                    block.append(d)
                rows.append(block)
            yield i,info,rows
        assert next(it,None) is None


def search(path,limit=8192):
    choices=[]
    counts=Counter()
    covered=Counter()
    for i,info,rows in reader(path):
        n=[sum(d['status']=='accepted' for d in bb) for bb in rows]
        covered[tuple(n)]+=1
        counts.update((d['status'] for b in rows for d in b))
        for scenario,subset in [('nominal',rows[:1]),('both',rows)]:
            if min(n[:len(subset)])<9:continue
            for p in (RESEARCH,BASE):
                gs=[group(b,p) for b in subset]
                for scheme in ['one','three']:
                    result=robust(gs,p,scheme)
                    if p.name=='stretch' and scheme=='three':
                        free,L=utilization(gs,p,scheme,5.)
                        reserve,w=utilization(gs,p,scheme,4.)
                    else:free=L=reserve=w=None
                    choices.append(dict(recipe=i,risk=scenario,case=p.name,headers=scheme,
                                        **info,**result,scale_to_5=free,mm_to_5=1000.*L if L else None,
                                        scale_with_reserve=reserve,mm_with_reserve=1000.*w if w else None))
        if i+1==limit:break
    return counts,covered,choices


def report(path):
    counts,covered,choices=search(path)
    save(HERE/'outcomes.csv',[dict(status=k,cases=n) for k,n in sorted(counts.items())])
    save(HERE/'coverage.csv',[dict(normal=a,stress=b,recipes=n) for (a,b),n in sorted(covered.items())])
    top=[]
    for k in sorted({(x['risk'],x['case'],x['headers']) for x in choices}):
        avail=[x for x in choices if (x['risk'],x['case'],x['headers'])==k]
        top.extend(sorted(avail,key=lambda x:x['subtotal'])[:5])
    save(HERE/'leaders.csv',top)
    f=[x for x in choices if x['scale_to_5'] is not None]
    save(HERE/'tariffs.csv',[dict(criterion=key,**max([x for x in f if x['risk']==r],key=lambda x:x[key]))
         for r in ('nominal','both') for key in ['scale_to_5','scale_with_reserve']
         if any(x['risk']==r for x in f)])
    ids=set(x['recipe'] for x in top[::5])
    results=[]
    for i,info,blocks in reader(path):
        if i not in ids:continue
        results.extend(x for b in blocks for x in b)
    keys=sorted(set().union(*results))
    save(HERE/'winners.csv',[{k:d.get(k,'') for k in keys} for d in results])


if __name__=='__main__':report(sys.argv[1])
