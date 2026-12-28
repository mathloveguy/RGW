"""Prepare the chronological stress cases. Run from this directory."""
from transfer import weather,DEPTH,BASE,YR,CAL,MW,CRF,DENS,DENSE,HERE,save
from pathlib import Path
import sys,csv


def generate(folder):
    panel={}
    with (folder/'seasons').open('w') as f:
        for site,h,t,a,p in weather():
            panel[site]=True
            print(site,h,t,round(a,7),round(p/1000.,6),file=f)
    with (folder/'schedules').open('w') as f:
        for v in [1,2,0,3]:
            for site in panel:
                for d in [0,1]:
                    for region in [0,1]:
                        print(site,d,v,region,.75,0,0,file=f)
                    if v==1:
                        print(site,d,v,0,.80,0,0,file=f)
                        for lag in [0,15,30]:
                            print(site,d,v,0,.75,5 if not d else 10,lag,file=f)


if __name__=='__main__' and sys.argv[1]=='inputs':generate(Path(sys.argv[2]))

def price(r,j):
    # Raw totals describe a complete 8784 h trajectory at continuous availability.
    # Apply equivalent proportional availability to all flows and variable costs.
    kg=r['credit']*MW
    tpy=kg/1000.*YR/CAL
    if tpy<=0: raise ValueError('No accepted gas for this schedule')
    heat=r['Q'+str(j)]/(1000.*kg)
    hi=r['H'+str(j)]/(1000.*kg)
    w=r['W'+str(j)]/(3.6*kg*BASE.pump)
    fan=r['fan']/(3.6*kg)
    c=DENSE/BASE.dense
    energy=(w+fan+c)*BASE.elec*.001
    face=CRF*BASE.installed/(tpy*DENS*DEPTH[r['design']])
    media=BASE.resin/(tpy*BASE.years)
    return dict(kg_per_kg_y=tpy*1000,booked_recovery=r['credit']/r['feed'],
                accepted_per_pass=(r['adsorbed']-r['purged'])/r['feed'],
                min_dry_CO2=r['min_purity'],kg_water_per_kg=.01801528*r['water']/kg,
                fan_kWh_t=fan,upstream_kWh_t=w,dense_kWh_t=c,
                total_GJ_t=heat,high_GJ_t=hi,electric_USD_t=energy,
                annual_face_USD_t=face,media_USD_t=media,
                subtotal_uniform=heat*3.50+energy+face+media,
                subtotal_discount=hi*3.50+(heat-hi)*1.+energy+face+media)


def summarise(path,dest):
    cases=[]
    with path.open() as f:
        data=[{k:x if k in ('site','window','design') else float(x)
               for k,x in r.items()} for r in csv.DictReader(f)]
    for r in data:
        for j in (1,2,3):
            cases.append(dict(site=r['site'],design=r['design'],model=r['v'],basis=r['window'],
                              aim=r['aim'],intermediate_kPa=r['warm'],extra_min=r['minutes'],
                              headers=j,cycles=r['cycles'],actual_splits=r['splits'],foregone=r['declined'],
                              exposure_h=r['air_h'],turnaround_h=r['hold_h'],**price(r,j)))
    save(dest/'sequence.csv',cases)
    def key(q): return q['site'],q['design'],q['headers']
    controls={key(q):q for q in cases if q['model']==1 and q['basis']=='expanded'
              and q['aim']==.75 and q['intermediate_kPa']==0}
    steps=[]
    for x in cases:
        if x['intermediate_kPa']==0:continue
        y=controls[key(x)]
        steps.append(dict(site=x['site'],design=x['design'],headers=x['headers'],
                          extra_min=x['extra_min'],warm_stop=x['intermediate_kPa'],
                          eligible_share=x['actual_splits']/x['cycles'],
                          output_change_pct=100*(x['kg_per_kg_y']/y['kg_per_kg_y']-1),
                          shifted_high_GJ=y['high_GJ_t']-x['high_GJ_t'],
                          extra_power=x['upstream_kWh_t']-y['upstream_kWh_t'],
                          saving_uniform=y['subtotal_uniform']-x['subtotal_uniform'],
                          saving_discount=y['subtotal_discount']-x['subtotal_discount']))
    save(dest/'lag.csv',steps)


if __name__=='__main__' and sys.argv[1]=='score':
    summarise(Path(sys.argv[2]),HERE)
