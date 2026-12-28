"""A finite-air humidity budget, screening and site transfer diagnostics."""
from sample import HERE,N,SITES,svp
import csv,math,statistics
from math import log,exp
X=420.e-6
Y=.745*X
MW=.0440095
A1=.8
TARGET=5000.
NOMINAL=17.


def weather():
    with (HERE/'year.csv').open() as f:
        for d in csv.DictReader(f):
            site=d['site']
            for basis,prefix in [('grid',''),('station','station_')]:
                if d[prefix+'RH_pct']:
                    yield (site+'_'+basis,int(d['UTC_hour']),float(d[prefix+'T_C']),
                           float(d[prefix+'RH_pct'])/100.,float(d['pressure_kPa'])*1000.)


def g(dry,water):
    inert=1-X
    c=dry-inert
    return (inert*log(inert)+c*log(c)+water*log(water)
            -(dry+water)*log(dry+water))


def tests(t,rh,p):
    sat=svp(t)
    wet=rh*sat
    w=wet/(p-wet)
    source=A1*sat
    maxB=max(0.,(1-Y)*source/(p-source)-w)
    base=g(1.,w)-Y*log(TARGET/p)
    def gap(b):
        return (g(1.-Y,w+b)-b*log(source/p)-base)/Y
    ideal=gap(maxB)
    limited=gap(min(Y*NOMINAL,maxB))
    need=None
    if ideal<=0.:
        lo,hi=0.,maxB
        for _ in range(33):
            mid=(lo+hi)/2
            if gap(mid)>0: lo=mid
            else:hi=mid
        need=hi/Y
    q=Y*NOMINAL
    # Water-only evaporative screening. No heat of reaction or heat exchange.
    tout=t-q*(45050.-42.*t)/(29.1+33.6*(w+q))
    aout=p*(w+q)/(1.-Y+w+q)/svp(tout)
    # Sensible heating of the entire untreated stream before contact.
    z=log(wet/.15/611.2)
    rise=max(0.,243.12*z/(17.62-z)-t)
    heat=rise*(29.1+33.6*w)/(Y*MW*1e6)
    return dict(dry=rh<=.15,bench=15<=t<=35 and .2<=rh<=.8,
                feasible=ideal<=0,limited=limited<=0,heat=heat,
                need=need,adiabatic=tout>=0 and aout<=A1,
                full=limited<=0 and tout>=0 and aout<=A1,below_zero=tout<0)


def summary():
    data={}
    for key,h,t,rh,p in weather():
        data.setdefault(key,{})[h]=(t,rh,p)
    rows=[]
    for key,a in data.items():
        b=[tests(*r) for r in a.values()]
        d=dict(site=key,valid=len(a),missing=N-len(a),
               annual_mean_RH=statistics.mean(q[1]*100 for q in a.values()))
        for k in ['dry','bench','feasible','limited','adiabatic','full','below_zero']:
            d[k+'_hours']=sum(r[k] for r in b)
        d['median_preheat_GJ_t']=statistics.median(r['heat'] for r in b)
        s=[r['need'] for r in b if r['need'] is not None]
        d['median_min_H2O_mol_per_CO2_if_possible']=statistics.median(s) if s else None
        rows.append(d)
    write('windows.csv',rows)
    matches=[]
    for site in SITES[:2]:
        a=data[site+'_grid']
        b=data[site+'_station']
        diff=[100*(a[h][1]-b[h][1]) for h in b]
        matches.append(dict(site=site,matched=len(b),grid_minus_station_pp=statistics.mean(diff),
                           mean_abs_pp=statistics.mean(map(abs,diff)),
                           grid_dry=sum(a[h][1]<=.15 for h in b),
                           station_dry=sum(b[h][1]<=.15 for h in b),
                           both_dry=sum(max(a[h][1],b[h][1])<=.15 for h in b)))
    write('paired.csv',matches)


def write(name,rows):
    with (HERE/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for d in rows:
            w.writerow({k:round(v,7) if type(v)==float else v for k,v in d.items()})


if __name__=='__main__':
    summary()
