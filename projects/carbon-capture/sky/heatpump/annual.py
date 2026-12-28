"""Booked gas, heat and pressure with explicit housing, per annual history."""
import csv,sys
from pathlib import Path
from collections import defaultdict
from statistics import median
from value import HERE,DENSE,DENS,CRF,RESEARCH as P
from arm import schedule
def price(d):
    mass=d['credit']*.0440095
    rate=mass*.90/1000.
    L=d['Lmm']*.001
    face=CRF*P.installed/(DENS*L*rate)
    media=P.resin/(P.years*rate)
    base=face+media
    fan=d['fan']/(3.6*mass)
    vac=d['evacuation']/(P.pump*3.6*mass)
    dense=DENSE/P.dense*d['delivered']/d['credit']
    power=fan+vac+dense
    # If temperature conditioning is required after a weather gap, use resistance heat.
    hp=(d['uniform']+d['gap'])/(3.6*mass)
    E=power+hp
    heat=(d['hold']+d['warm']-d['recovered']+d['gap']+d['casing'])/(mass*1000)
    return dict(kg_y=1000*rate,kg_m2_y=1000*rate*DENS*L,cycles_y=d['n']*.9,
                recovery=d['credit']/d['feed'],water_kg_kg=d['W']*.01801528/mass,
                hot_GJ_t=d['hold']/(mass*1000),net_GJ_t=heat,
                casing_GJ_t=d['casing']/(mass*1000),air_m3_t=d['volume']*1000/mass,
                fan=fan,vacuum=vac,dense=dense,pump=hp,uniform_kWh_t=E,
                graded_kWh_t=power+(d['graded']+d['gap'])/(3.6*mass),
                raw_kWh_t=power+(d['raw']+d['gap'])/(3.6*mass),
                area=face,media=media,partial12=base+.012*E,partial30=base+.03*E,
                limit5=(5.-base)*1000/E,limit5_keep1=(4.-base)*1000/E,
                limit19=(19.-base)*1000/E)
def read(path):
    with path.open() as f:
        for row in csv.DictReader(f):
            d={k:v if k=='site' else float(v) for k,v in row.items()}
            o={k:d[k] for k in ['recipe','site','stress','hardware','Lmm','fault',
              'last_h','n','lower','pause','reject','worst_dry','peak_W10','peak_Lmin10']}
            if d['fault']:o['status']='unresolved'
            elif d['credit']<=0:o['status']='no product'
            else:
                o.update(price(d))
                o['status']='pass' if o['recovery']>=.745 else 'below recovery'
            yield o
def save(path,rows):
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for d in rows for k in d)),lineterminator='\n')
        w.writeheader()
        for d in rows:w.writerow({k:f'{v:.10g}' if type(v)==float else v for k,v in d.items()})
def report(folder):
    rows=list(read(folder/'electrical.csv'))
    grouped=defaultdict(list)
    if folder==HERE:
        seq=[(int(x[4]),x[0],x[1],x[2]) for x in schedule()]
        assert seq==[(x['recipe'],x['site'],x['stress'],x['hardware']) for x in rows]
    for d in rows:grouped[d['recipe'],d['hardware']].append(d)
    save(folder/'bids.csv',rows)
    out=[]
    for (j,h),allrows in grouped.items():
        good=[d for d in allrows if d['status']=='pass']
        unresolved=sum(d['status']=='unresolved' for d in allrows)
        p=dict(recipe=j,hardware=h,cases=len(allrows),accepted=len(good),unresolved=unresolved,
               below_service=len(allrows)-len(good)-unresolved)
        if good:
            p.update(accepted_median_kWh=median(d['uniform_kWh_t'] for d in good),
                     accepted_median_subtotal12=median(d['partial12'] for d in good),
                     accepted_min_ceiling=min(d['limit5'] for d in good),
                     accepted_max_ceiling=max(d['limit5'] for d in good),
                     accepted_max_heat=max(d['peak_W10'] for d in good),
                     accepted_max_suction=max(d['peak_Lmin10'] for d in good))
            if len(good)==16:p.update(all_case_price_cap=min(d['limit5'] for d in good))
        out.append(p)
    save(folder/'qualification.csv',out)
if __name__=='__main__':report(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
