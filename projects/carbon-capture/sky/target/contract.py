"""Turn the selected synthetic response into simultaneous lab tests and budgets."""
import csv
from math import exp
from pathlib import Path
from rank import HERE,num,group,save,RESEARCH,BASE,ledger,utilization
from weatherlaw import setpoint,R
from dataclasses import replace
import sys
sys.path.insert(0,str(HERE.parent/'amine'))
from joint import state,psat

T0=298.15
KOREA=128.33*1000./1363.4381


def winner():
    with (HERE/'seasonal.csv').open() as f:
        best=min([d for d in csv.DictReader(f) if d['policy']=='seasonal' and d['case']=='stretch'],
                 key=lambda d:float(d['subtotal']))
    for k in ['case','policy']:best.pop(k)
    a=num(best)
    tests=[]
    with (HERE/'seasonal_best.csv').open() as f:
        for d in csv.DictReader(f):
            if d['policy']!='seasonal' or d['case']!='stretch':continue
            assert float(d['id'])==a['recipe']
            for k in ['case','policy','status']:d.pop(k)
            tests.append(dict(status='accepted',**num(d)))
    assert len(tests)==18
    return a,tests


def properties(a):
    for t in (15,25,35):
        h,p=setpoint(t,a)
        cold=t+273.15
        half=a['half_Pa']*exp(a['binding_kJ']/R*(1/T0-1/cold))
        for rh in (.2,.5,.8):
            w=psat(cold)*rh
            pc=.420*(100.-w)
            frac=1./(1+(half/pc)**a['n'])
            r=a['speed_factor']*.0239*exp(-9.58/(R*cold))
            q=a['capacity']*frac
            water=a['water']*state(cold,0,w,'separate')[1]
            yield dict(T_C=t,a=rh,CO2_Pa=pc,half_Pa=half,carbon_mol_kg=q,
                   water_mol_kg=water,ratio=q/water,kC_s_inv=r,half_min=.69314718/(60*r),
                   target_hot_C=h,target_end_kPa=p)


def report():
    a,tests=winner()
    save(HERE/'spec.csv',properties(a))
    g=[group(b,RESEARCH) for b in [tests[:9],tests[9:]]]
    joint=[]
    for target,holdback in [(1.13,0.),(5.,0.),(5.,1.),(19.,0.)]:
        for active in (1.,.75,.5,.25):
            # The base pricing has 90% availability. Hold all inventory and
            # area when the combined utilities are available only intermittently.
            keep=[[r[0]*active,*r[1:]] for r in g]
            factor,L=utilization(keep,RESEARCH,'three',target-holdback)
            d=[ledger(row,RESEARCH,'three',L) for row in keep]
            installed=max(x['area']+x['resin'] for x in d)
            joint.append(dict(target=target,reserve=holdback,additional_duty=active,L_mm=L*1e3,
                              year_hours=8760*.9*active,electric_USD_MWh=factor*30.,
                              thermal_USD_GJ=factor,stock_and_area=installed,
                              feasible_positive_price=int(factor>0.)))
    save(HERE/'joint_prices.csv',joint)
    dollars=[]
    for e in (10.,12.,15.,30.,KOREA):
        for w in (.40,1.,3.5):
            p=replace(RESEARCH,elec=e,heat=w)
            for L in (.006,.008):
                ds=[ledger(row,p,'three',L) for row in g]
                x=max(ds,key=lambda r:r['subtotal'])
                dollars.append(dict(power=e,delivered_heat=w,thickness_mm=1000*L,
                                     **x,remaining_to_5=5.-x['subtotal'],
                                     remaining_to_19=19.-x['subtotal']))
    save(HERE/'examples.csv',dollars)


if __name__=='__main__':report()
