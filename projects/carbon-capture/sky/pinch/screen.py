"""Temperature cuts for one challenging 400 ppm annual trajectory. USD per gross t."""
from pathlib import Path
import csv
from collections import defaultdict
HERE=Path(__file__).resolve().parent
def read(name):
    with (HERE/name).open() as f:yield from csv.DictReader(f)
def save(name,rows):
    with (HERE/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(x,'.10g') if type(x)==float else x for k,x in r.items()})
p=4.
L=p/5+75*210.68/7884.
def rows():
    x,=read('year.csv')
    z=next(d for d in read('../skin/skin.csv') if d['site']=='daejeon_2025' and d['rate']=='0.003')
    assert x==z
    ref=next(d for d in read('../purchase/reuse.csv') if d['site']==x['site'] and d['rate']==x['rate'] and d['p']=='4' and d['arm']=='7269')
    mass=float(x['credit'])*.0440095
    ratio=float(x['delivered'])/float(x['credit'])
    fixed=float(ref['fixed'])+p*float(ref['fixed_aux_kWh'])/1000
    tables=list(read('heat.csv'))
    def above(k,t):return sum(float(r[k]) for r in tables if int(r['celsius'])>=t)/(3.6*mass)
    assert abs(above('need',-20)-float(ref['heat']))<.0001
    assert abs(above('donor',-20)-float(ref['bed_cooling']))<.0001
    c=[]
    for r in read('../recovery/stages.csv'):
        v={int(k[1:]):float(y) for k,y in r.items() if k.startswith('C') and y}
        c.append((int(r['i']),int(r['j']),float(r['power']),v))
    N=max(t[1] for t in c)
    for approach in (0,3,6):
        for t in range(0,101):
            demand=above('need',t);supply=above('donor',t+approach)
            metered=above('priced',t)
            heat=[(u,v,w,sum(x for a,x in bins.items() if a>=t+approach)) for u,v,w,bins in c]
            for price,bill,model in [(L,L*demand,'COP5'),(p,metered,'surface')]:
                # Charge each donor its maximum potential reduction in the lower bound.
                last={0:(0.,0.,0.,[0])}
                answers=[]
                for _ in range(8):
                    best={}
                    for i,j,w,q in heat:
                        if i not in last:continue
                        a,b,d,path=last[i]
                        v=a+p*w-price*q
                        if j not in best or v<best[j][0]:best[j]=(v,b+w,d+q,path+[j])
                    if N in best:answers.append(best[N])
                    last=best
                a,b,d,path=min(answers)
                lower=fixed+(bill-price*supply+ratio*a)/1000
                yield dict(model=model,approach=approach,threshold=t,need=demand,bed=supply,heat_bill=bill/1000,
                        compressor=ratio*b,compressor_donor=ratio*d,other=fixed,bound=lower,
                        path=' '.join(map(str,path)))
if __name__=='__main__':
    data=list(rows())
    save('cuts.csv',data)
    groups=defaultdict(list)
    for r in data:groups[r['model'],r['approach']].append(r)
    save('best.csv',[max(x,key=lambda t:t['bound']) for x in groups.values()])
