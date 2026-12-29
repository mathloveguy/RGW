"""Reversible separation and the cheapest possible mix of paid utilities. Standard library."""
import csv,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
def price(src,col):
    with open(HERE.parent/'energy'/src) as f:
        return {r['series']:float(r[col]) for r in csv.DictReader(f)}
P=price('prices.csv','USD_MWh')
H=price('heat.csv','USD_MWh_heat')
CASES={'US':(P['US_industrial'],H['US_industrial_2025']),
       'US_low_grid_national_gas':(P['New_Mexico_industrial'],H['US_industrial_2025']),
       'Daejeon':(P['Korea_B_III_flat90'],H['Daejeon_industrial_Apr01_2025'])}
def save(name,rows):
    rows=list(rows)
    with open(HERE/name,'w',newline='') as f:
        wr=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        wr.writeheader()
        for r in rows:wr.writerow({k:format(v,'.11g') if isinstance(v,float) else v for k,v in r.items()})
def relative(p,q):
    return (p*math.log(p/q) if p>0 else 0)+((1-p)*(math.log1p(-p)-math.log1p(-q)) if p<1 else 0)
def min_MWh(C=25,q=.000420,p=.95,r=0.):
    assert 0<q<=p<=1 and 0<=r<=1
    dry=relative(p,q)/p
    if r>0:
        reject=1/(q*r)-1/p
        y=(1./r-1)/reject
        dry+=reject*relative(y,q)
    return 8.31446261815324*(C+273.15)*dry*1e6/44.0095/3.6e9
def highest(air,q,r,w):
    l,u=q,1.
    if min_MWh(air,q,u,r)<=w:return 1.
    for i in range(55):
        p=(l+u)/2.
        if min_MWh(air,q,p,r)<=w:l=p
        else:u=p
    return (l+u)/2
def mix(air,hot,q,p,r,case):
    e,h=CASES[case]
    w=min_MWh(air,q,p,r)
    phi=1-(273.15+air)/(273.15+hot)
    mine=min(e,h/phi)
    return dict(case=case,ambient_C=air,heat_max_C=hot,dry_ppm=q*1e6,purity=p,recovery=r,
        reversible_kWh_t=w*1000,exergy_fraction=phi,USD_MWh_e=e,USD_MWh_th=h,
        electric_floor=e*w,thermal_floor=h*w/phi,best_mix=mine*w,
        overhead_left=5-mine*w,free_exergy_fraction_needed=max(0.,1-5/(mine*w)),
        electric_ceiling=5/w,heat_ceiling=5*phi/w,
        required_heat_source_C=(air+273.15)/(1-h*w/5)-273.15 if h*w<5 else None,
        highest_purity_at_budget=highest(air,q,r,5/mine),highest_purity_keep_2_USD=highest(air,q,r,3/mine))
def sweep():
    for case in CASES:
        for air in [15,25,35]:
            for hot in [85.7,90,100,120,150,200,300]:
                for q in [.000400,.000420,.000450]:
                    for p,r in [(.95,0),(.95,.5),(.95,.745),(1.,0),(1.,.745)]:
                        yield mix(air,hot,q,p,r,case)
def inverse():
    for case,(e,_) in CASES.items():
        for air in [15,25,35]:
            for r in [0,.50,.745]:
                for reserve in [0,1,2,3,4]:
                    for eta in [1.,.6,.3]:
                        budget=(5-reserve)*eta/e
                        m=highest(air,.00042,r,budget)
                        yield dict(case=case,air_C=air,recovery=r,non_energy_USD_t=reserve,eta_second_law=eta,
                                   max_ideal_kWh_t=budget*1000,max_product_mole_percent=100*m)
if __name__=='__main__':
    assert abs(min_MWh()*1e3-118)<4
    assert min_MWh(r=.745)>min_MWh(r=.5)>min_MWh()
    save('utility.csv',sweep())
    save('dilute.csv',inverse())
