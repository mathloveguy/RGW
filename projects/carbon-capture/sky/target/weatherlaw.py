"""A transferable feedback law on the center-eligible subset of the target search."""
from rank import reader,gate,num,save,robust,group,RESEARCH,BASE,WEATHERS,HERE
from math import exp
from collections import Counter
import sys,csv
R=.008314462618


def setpoint(t,a):
    h=a['binding_kJ']
    t0=298.15
    th0=a['hot']+273.15
    dt=1/t0-1/th0
    air=t+273.15
    warm=max(343.15,min(393.15,1/(1/air-dt)))
    d=1/air-1/warm-dt
    return warm-273.15,max(3.,min(75.,a['end']*exp(h*d/R)))


def eligible(path):
    for i,a,rows in reader(path):
        if all(d['status']=='accepted' for r in rows for d in r[3:6]):
            yield i,a,rows


def generate(path,dest):
    with open(dest,'w') as f:
        for i,a,blocks in eligible(path):
            for v in (0,1):
                for t,r in WEATHERS:
                    if t==25:continue
                    hot,end=setpoint(t,a)
                    print(i,v,t,r,*[format(u,'.11g') for u in [*list(a.values())[:-2],hot,end]],file=f)


def analyse(path,changed):
    rows=[]
    transitions=[]
    raw={}
    with open(changed) as f:
        it=csv.DictReader(f)
        for i,a,s0 in eligible(path):
            s1=[]
            for v,b in enumerate(s0):
                bb=[]
                for s in b:
                    if s['T']==25:y=s.copy()
                    else:
                        y=num(next(it))
                        assert (y['id'],y['v'],y['T'],y['a'])==(i,v,s['T'],s['a'])
                        y['status']=gate(y)
                    bb.append(y)
                s1.append(bb)
            passed=[]
            for name,x in [('fixed',s0),('seasonal',s1)]:
                ok=all(d['status']=='accepted' for r in x for d in r)
                passed.append(int(ok))
                if ok:
                    raw[name,i]=x
                    for price in [BASE,RESEARCH]:
                        g=[group(y,price) for y in x]
                        result=robust(g,price,'three')
                        h1,e1=setpoint(15,a) if name=='seasonal' else (a['hot'],a['end'])
                        h2,e2=setpoint(35,a) if name=='seasonal' else (a['hot'],a['end'])
                        rows.append(dict(recipe=i,policy=name,case=price.name,**a,
                                         hot15=h1,end15=e1,hot35=h2,end35=e2,**result))
            transitions.append(tuple(passed))
        assert next(it,None) is None
    save(HERE/'transitions.csv',[dict(fixed=k[0],seasonal=k[1],recipes=n)
        for k,n in sorted(Counter(transitions).items())])
    save(HERE/'seasonal.csv',rows)
    winners=[]
    for name in ['fixed','seasonal']:
        for price in [BASE,RESEARCH]:
            win=min((d for d in rows if d['policy']==name and d['case']==price.name),key=lambda d:d['subtotal'])
            for b in raw[name,win['recipe']]:
                for d in b:winners.append(dict(policy=name,case=price.name,**d))
    save(HERE/'seasonal_best.csv',winners)


if __name__=='__main__':
    if sys.argv[1]=='generate':generate(*sys.argv[2:])
    elif sys.argv[1]=='report':analyse(*sys.argv[2:])
