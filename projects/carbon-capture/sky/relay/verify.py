"""Read complete calendars only. All primary endpoints are in HOLDOUT.md."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import median
import csv,sys
from score_relay import HERE,TYPE,write,DENS,MW,DENSE,CRF,BASE,RESEARCH

def price(r):
    p=BASE if r['type']<0 else RESEARCH
    L=.012 if r['type']<0 else .008
    mass=r['credit']*MW
    rate=mass*.9/1000
    z=3.6*mass
    fan=r['fan']/z
    withdrawal=(r['cold']+r['split'])/z/p.pump
    dense=DENSE/p.dense*r['delivered']/r['credit']
    power=fan+withdrawal+dense
    raw=r['hold']+r['warm']+r['gap_heat']
    heat=(raw-p.fraction*r['sensible'])/(mass*1000)
    area=p.installed*CRF/(DENS*L*rate)
    resin=p.resin/(p.years*rate)
    out=power*p.elec*.001+heat*p.heat+area+resin
    return dict(recovery=r['credit']/r['feed'],kg_kg_y=rate*1000,
        kg_m2_y=rate*1000*DENS*L,fan=fan,vacuum=withdrawal,delivery=dense,
        total_kWh_t=power,heat_GJ_t=heat,gross_GJ_t=raw/(mass*1000),
        sensible_GJ_t=r['sensible']/(mass*1000),
        face=area,media=resin,partial_USD_t=out,
        lower_price_USD_t=power*.012+heat*.40+area+resin if r['type']>0 else None,
        m3_air_t=r['volume']*1000/mass,
        m3_suction_t=r['suction']*1000/mass,
        same_path_saving=(r['single']-r['split'])/z/p.pump,
        water_kg_kg=.01801528*r['W']/mass)
def load(path):
    rows=[]
    with path.open() as f:
        for s in csv.DictReader(f):
            x={k:v if k=='site' else float(v) for k,v in s.items()}
            d={k:x[k] for k in ('site','rate','valve','fault','last_h','n','cooler',
                   'short_high','pause','reject','worst_dry','peak_W_10g','preheat_W_10g','peak_Lmin_10g')}
            d['design']=TYPE[x['type']]
            if x['fault']:d['status']='unresolved'
            elif x['credit']<=0.:d['status']='no product'
            else:
                d.update(price(x))
                d['status']='pass' if d['recovery']>=.745 else 'below recovery'
            rows.append(d)
    return rows
def group(rows):
    grid=defaultdict(dict)
    for r in rows:
        k=r['site'],r['design'],r['rate']
        assert r['valve'] not in grid[k]
        grid[k][r['valve']]=r
    pairs=[]
    for (site,i,k),g in grid.items():
        ref=g[0]
        for j,z in g.items():
            if not j:continue
            d=dict(site=site,design=i,rate=k,valve=j,single=ref['status'],trial=z['status'])
            if ref['status']==z['status']=='pass':
                benefit=ref['partial_USD_t']-z['partial_USD_t']
                d.update(gain_USD_t=benefit,allowance_USD_m2=benefit*z['kg_m2_y']/(1000*CRF),
                   kg_change_pct=100*(z['kg_kg_y']/ref['kg_kg_y']-1),
                   power_saved=ref['total_kWh_t']-z['total_kWh_t'],
                   heat_saved=ref['heat_GJ_t']-z['heat_GJ_t'],
                   peak_thermal=z['peak_W_10g'],peak_suction=z['peak_Lmin_10g'])
            pairs.append(d)
    return pairs
def aggregate(pairs):
    grid=defaultdict(list)
    for d in pairs:grid[d['design'],d['rate'],d['valve']].append(d)
    out=[]
    for (i,k,j),g in grid.items():
        matched=[x for x in g if 'gain_USD_t' in x]
        d=dict(design=i,rate=k,valve=j,pairs=len(g),matched=len(matched),
               lost=sum(x['single']=='pass' and x['trial']!='pass' for x in g),
               gained=sum(x['single']!='pass' and x['trial']=='pass' for x in g),
               wins=sum(x['gain_USD_t']>0. for x in matched))
        if matched:
            values=[x['gain_USD_t'] for x in matched]
            d.update(minimum=min(values),median=median(values),maximum=max(values),
                     median_kWh_saved=median(x['power_saved'] for x in matched),
                     min_area_budget=min(x['allowance_USD_m2'] for x in matched),
                     peak_W=max(x['peak_thermal'] for x in matched),
                     peak_Lmin=max(x['peak_suction'] for x in matched))
        out.append(d)
    return out
if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else HERE
    data=load(folder/'travel.csv')
    pairs=group(data)
    if folder==HERE:assert len(data)==168 and len(pairs)==112
    write('annual',data,folder)
    write('changes',pairs,folder)
    write('transfer',aggregate(pairs),folder)
