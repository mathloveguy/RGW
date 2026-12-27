"""Optional cross-check. Uses the adiabatic schedule's pair.py and steps.py, CoolProp 7.2.0.
Pressure losses in fully open valves only. The packed bed and header are lossless.
"""
from math import ceil, log, pi, sqrt
import csv
from pathlib import Path
from sys import argv, path
from switching import (PERIOD, REFERENCE_VOLUME, INCH, RELIA, TORQUE, CV, UPLIFT, COLD,
                       HOT, ANNUAL, FLOW, FIXED, POWER, purchase, switching, renewal, write)

MOLE = .0440095
BEDS = 24
MASS = REFERENCE_VOLUME*320/BEDS
NOMINAL = INCH[:len(RELIA[600])]
AREA = [pi/4*(d*.0254)**2 for d in NOMINAL]


def hydraulic(frac,h,loss=.5,slices=32,**kw):
    """Per-leg seconds for a pair of 50.41 m³ homogeneous packed modules."""
    from pair import V, L, H, E, shift, donor, bar
    from steps import run, endpoint, cap
    d=frac*H
    path=run(h,.001,.5,d,return_path=True,**kw)
    load=endpoint(h,d,kw.get('c_ads'))[0]
    inv_b=[sqrt(6.89476/(.0000630902*CV[600][i])**2+loss/(2*a*a))
           for i,a in enumerate(AREA)]
    vol=base=relative=0.
    times=[0.]*len(AREA)
    for n,m,td,td2,tr2,tr,dp in path:
        e0=E(n,td)+E(m-d,tr)+load.energy(tr)
        start=bar(n,td)
        gap=start-bar(m-d,tr)
        relative=max(relative,gap/start)
        assert gap>=dp>0
        # Work from transfer endpoint. Quadratic spacing resolves the narrow residual gap.
        prev=0.
        for j in range(slices):
            u=(j+.5)/slices
            qd=m+(n-m)*u*u
            qr=n+m-d-qd
            transferred=2*u*(n-m)/slices
            yd,_=donor(n,td,qd)
            yr=shift(qr,tr,e0-E(qd,yd)-E(qr,tr))
            if load.law or load.cp:
                for _ in range(4):
                    yr-=(E(qr,yr)+load.energy(yr)+E(qd,yd)-e0)/(cap(qr,yr)+load.cap(yr))
            pa=(bar(qd,yd)-bar(qr,yr))*1e5
            assert prev<pa<=gap*1e5 and pa>=dp*1e5
            prev=pa
            rho_d,rho_r=qd*MOLE/V,qr*MOLE/V
            dm=transferred*MASS*MOLE
            dt=dm*sqrt((1/rho_d+1/rho_r)/pa)
            dz=dm/rho_r
            vol+=dz
            base+=dt
            for i,b in enumerate(inv_b):
                times[i]+=max(dt*b,dz/(30*AREA[i]))
    exact=MASS*V*log((H-d)/L)
    assert abs(vol/exact-1)<.0001
    return dict(levels=len(path),vol=exact,max_relative_dp=relative,base=base,
                **{f'sec_{size}':time for size,time in zip(NOMINAL,times)})


def average(frac,loss=.5,slices=32):
    from pair import heats, weights
    cases=[hydraulic(frac,h,loss,slices) for h in heats]
    mean={k:sum(w*x[k] for w,x in zip(weights,cases)) for k in cases[0]}
    mean['max_relative_dp']=max(x['max_relative_dp'] for x in cases)
    return dict(frac=frac,loss=loss,**mean)


def timed_cost(x,headers,dead_s,life=1000000,vel_only=False):
    """Optimistic pooled duty, k events per branch on two headers."""
    k=x['levels']
    slots=min(headers*PERIOD/BEDS,PERIOD*(1-COLD-HOT)/2)
    available=slots-k*dead_s
    events=2*k/headers
    result=dict(frac=x['frac'],levels=k,loss=x['loss'],headers=headers,dead_s=dead_s,
                life=life,velocity_only=vel_only,
                branch_cycles_year=events*7446*3600/PERIOD,available_s=available)
    if available<=0:
        return dict(result,status='no_time',size=None,parallel=None,branch_t=None,usd_t=None)
    costs=[]
    for i,size in enumerate(NOMINAL):
        needed=x['vol']/(30*AREA[i]) if vel_only else x[f'sec_{size}']
        mult=ceil(needed/available)
        b,m=purchase('lean',600,i)
        cap=(b+m)*UPLIFT*FIXED
        repl=(b+m)*renewal(result['branch_cycles_year'],life)/ANNUAL
        power=TORQUE[600][i]*pi*events/(.15*PERIOD*1000)*POWER/FLOW
        costs.append(((cap+repl+power)*mult*headers*BEDS,size,mult))
    extra,size,mult=min(costs)
    original=switching(REFERENCE_VOLUME,66,0,life=life)['usd_t']
    return dict(result,status='pooled',size=size,parallel=mult,branch_t=extra,usd_t=original+extra)


def price_cases(data):
    for row in data:
        for life,vel in ((1000000,False),(0,False),(0,True)):
            for dead_s in (0.,.1,.25,.5,1.,2.):
                cases=[timed_cost(row,h,dead_s,life,vel) for h in range(1,9)]
                eligible=[x for x in cases if x['status']=='pooled']
                yield dict(selection='two',**cases[1])
                chosen=min(eligible,key=lambda r:r['usd_t']) if eligible else cases[-1]
                yield dict(selection='best_of_eight',**chosen)


def read_data():
    with (Path(__file__).resolve().parents[1]/'results'/'contact_times.csv').open() as f:
        return [{k:float(v) for k,v in r.items()} for r in csv.DictReader(f)]


if __name__=='__main__':
    if len(argv)>1:
        path.insert(0,str(Path(argv[1]).resolve()))
        n=int(argv[2]) if len(argv)>2 else 32
        data=[average(f,.5,n) for f in (0.,.001,.002,.0023,.0025)]
        write('contact_times.csv',data)
    write('contact_costs.csv',price_cases(read_data()))
