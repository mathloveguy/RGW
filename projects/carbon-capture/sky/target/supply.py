"""Clock-aligned energy budget for synthetic target 7258. No field operations."""
import csv,sys,math
from collections import defaultdict
from pathlib import Path
import numpy as np
from contract import HERE,KOREA
from score import MW,DENSE,RESEARCH,CRF,save
N=8784
HOUR=360
UP=.9
F=8760/N
DEPTH=.008


def key(d):
    return d['site'],int(d['stress']),int(d['core']),float(d['aim'])


def load(path):
    bundles=defaultdict(list)
    with Path(path).open() as f:
        for d in csv.DictReader(f):
            bundles[key(d)].append({k:float(x) for k,x in d.items() if k!='site'})
    return bundles


def sunlight():
    sun=defaultdict(lambda:np.zeros(N))
    with (HERE.parent/'climate/year.csv').open() as f:
        for d in csv.DictReader(f):
            sun[d['site']][int(d['UTC_hour'])]=float(d['GHI_Wh_m2'])/1000.
    return sun


def debt(demand,sun,kw,eta):
    a=demand-sun*kw
    sequence=np.maximum(a,eta*a) # storage measured in deliverable kWh
    if sequence.sum()>1.e-9:return math.inf
    x=np.cumsum(np.r_[0.,sequence,sequence])
    return max(0.,float(np.max(x-np.minimum.accumulate(x))))


def size(demand,sun,eta=.90,pv=691.,battery=192.):
    # Convex capacity frontier. Start at the first year-energy-feasible rating.
    lo=0.;hi=demand.sum()/sun.sum()/eta
    for _ in range(55):
        mid=.5*(lo+hi)
        if math.isfinite(debt(demand,sun,mid,eta)):hi=mid
        else:lo=mid
    def cost(kw):return kw*pv+debt(demand,sun,kw,eta)*battery
    kmin=hi
    lo=kmin;hi=cost(lo)/pv
    for _ in range(48):
        a=(lo*2+hi)/3.;b=(lo+hi*2)/3.
        if cost(a)<cost(b):hi=b
        else:lo=a
    kw=.5*(lo+hi)
    if cost(kmin)<cost(kw):kw=kmin
    B=debt(demand,sun,kw,eta)
    return kw,B,cost(kw)*CRF


def add(A,start,length,x):
    end=start+length
    for j in range(start//HOUR,(end-1)//HOUR+1):
        s=max(j*HOUR,start);e=min((j+1)*HOUR,end)
        A[j]+=x*(e-s)/length


def power(events):
    base=np.zeros(N);heat=np.zeros(N);pump=np.zeros(N)
    for d in events:
        i,n=int(d['start']),int(d['steps'])
        add(base,i,n,d['fan']/3600.)
        W=d['work']/RESEARCH.pump/3600.+d['Y']*MW*DENSE/(1000.*RESEARCH.dense)
        q=(d['Q']-RESEARCH.fraction*d['sensible'])/3600.
        add(base,i+n,180,W)
        add(heat,i+n,180,q)
        source=d['T']+273.15-5.
        hot=d['hot']+273.15+8.
        cop=.50*hot/(hot-source)
        add(pump,i+n,180,q/cop)
    return base*UP,heat*UP,pump*UP


def solar_cost(tag,load,g,ton,eta,face,rest):
    pv,b,usd=size(load,g,eta)
    return dict(**tag,roundtrip=eta,kWh_per_t=load.sum()*F/ton,
               yield_kWh_kWp=g.sum()*F,
               annual_energy_only_floor_USD_t=load.sum()*691.*CRF/(g.sum()*ton),
               kWp_per_tpy=pv/ton,battery_kWh_per_tpy=b/ton,
               PV_plus_storage_USD_t=usd/ton,media_face_and_heat_USD_t=face+rest,
               subtotal_USD_t=usd/ton+face+rest)
def report(year,cycles,dest):
    traces=load(cycles); sun=sunlight()
    sums=[];pvs=[]
    with Path(year).open() as f:
        for d in csv.DictReader(f):
            k=key(d)
            site,stress,core,aim=k
            rows=traces[k]
            assert len(rows)==int(d['n'])
            ton=float(d['credit'])*UP*F*MW/1000.
            if ton<=0:
                empty={k:None for k in sums[0]}
                empty.update(site=site,stress=stress,core=core,aim=aim,
                             status='no completed cycles',accepted=0,declined=sum(int(d['fault'+str(i)]) for i in range(1,17)),
                             annual_production_kg_kg=0,exposure_h=0,thermal_h=0)
                sums.append(empty)
                continue
            base,heat,hp=power(rows)
            electricity=base.sum()*F/ton
            thermal=heat.sum()*.0036*F/ton
            medium=RESEARCH.resin/RESEARCH.years/ton
            area=CRF*RESEARCH.installed/(476.*DEPTH*ton)
            both=medium+area
            run=sum(x['steps'] for x in rows)/HOUR
            tag=dict(site=site,stress=stress,core=core,aim=aim)
            baseprice=electricity*.030+thermal+both
            low=electricity*.012+.4*thermal+both
            local=electricity*KOREA*.001+thermal+both
            status=('below 74.5 percent' if float(d['credit'])<.745*float(d['feed']) else 'passes calendar gas screen')
            sums.append(dict(**tag,status=status,accepted=len(rows),declined=sum(int(d['fault'+str(i)]) for i in range(1,17)),
                          annual_production_kg_kg=ton*1000.,exposure_h=run,thermal_h=len(rows)*.5,
                          aggregate_recovery=float(d['credit'])/float(d['feed']),
                          min_dry=min(r['Y']/(r['Y']+r['i']) for r in rows),
                          recovered_water_t_t=sum(r['w'] for r in rows)*.01801528*UP*F/(ton*1000),
                          power_kWh_t=electricity,heat_GJ_t=thermal,media_USD_t=medium,area_USD_t=area,
                          assumed_base_subtotal=baseprice,low_utility_subtotal=low,
                          KPX_2024_power_proxy_subtotal=local,ceiling_to_5=5.-low,
                          max_grid_USD_MWh_at_heat_040=(5.-.4*thermal-both)*1000./electricity))
            if core==0 and stress in (1,3) and aim==.75:
                g=sun[site.split('_')[0]]
                for eta in (1.,.9):
                    pvs.append(solar_cost(dict(**tag,heat_source='external_040'),base,g,ton,eta,both,thermal*.4))
                    pvs.append(solar_cost(dict(**tag,heat_source='heat_pump'),base+hp,g,ton,eta,both,0.))
    save(dest/'field_target.csv',sums)
    save(dest/'PV.csv',pvs)


if __name__=='__main__':report(sys.argv[1],sys.argv[2],HERE)
