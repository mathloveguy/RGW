"""An hourly path that ever leaves the physical model is not priced."""
from pathlib import Path
import csv,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'amine'))
from score import DENS,MW,DENSE,YR,CRF,BASE,RESEARCH,save
NAMES={-1:'A',-2:'B',1:'half',2:'wetter',3:'benchmark'}
def key(r):
    return tuple(r[k] for k in ['site','type','aim','feedback','offset','block'])
def cost(d):
    # All component unit costs have an annual denominator of credited tonnes.
    i=int(d['type'])
    p=RESEARCH if i>0 else BASE
    L=.008 if i>0 else (.012 if i==-1 else .010)
    mass=d['credit']*MW
    rate=mass*YR/(8784.*1000)
    g=3.6*mass
    fan=d['fan']/g
    a,b,c=[d[k]/g/p.pump for k in ('one','two','three')]
    dense=DENSE/p.dense*d['delivered']/d['credit']
    power=fan+c+dense
    heat=(d['raw']-p.fraction*d['sensible'])/(mass*1000.)
    sens=d['sensible']/(mass*1000.)
    media=p.resin/p.years/rate
    area=CRF*p.installed/(DENS*L*rate)
    recovery=d['credit']/d['feed']
    return dict(recovery=recovery,kg_kg_y=1000.*rate,cycles_y=d['cycles']*YR/8784.,
                fan=fan,single=a,two=b,three=c,dense=dense,kWh_t=power,GJ_t=heat,
                sensible_GJ_t=sens,medium=media,face=area,volume_m3_t=d['air_m3']*1000./mass,
                water_kg_kg=d['W']*.01801528/mass,
                subtotal=power*p.elec*.001+heat*p.heat+media+area,
                low_subtotal=power*.012+heat*.40+media+area if i>0 else None,
                kWh_t_saved_1to2=a-b,kWh_t_saved_2to3=b-c,
                allowance_1to2_USD_m2=(a-b)*p.elec*.001*rate*L*DENS/CRF,
                electricity_ceiling_at_040_USD_MWh=1000.*(5.-media-area-.40*heat)/power)
def evaluate(path):
    records=[]
    with path.open() as f:
        for row in csv.DictReader(f):
            d={k:v if k=='site' else float(v) for k,v in row.items()}
            base={k:d[k] for k in ['site','type','aim','feedback','offset','block','fault',
                                      'last_h','cycles','pause_h','idle_h','feed_h','rejected','worst_dry']}
            base['design']=NAMES[d['type']]
            if d['fault']:status='unresolved'
            elif d['credit']<=0:status='no product'
            elif d['credit']/d['feed']<.745:status='below recovery'
            else:status='eligible'
            base['status']=status
            if status in ('eligible','below recovery'):base.update(cost(d))
            records.append(base)
    return records
def summary(r,root):
    ordered=list(dict.fromkeys(k for d in r for k in d))
    save(root/'comparison.csv',[{k:d.get(k) for k in ordered} for d in r])
    # The three offset histories share a control and differ in sensor bias alone.
    groups={}
    for d in r:
        if d['aim']!=.765:continue
        name=(d['site'],d['design'],d['feedback'],d['block'])
        groups.setdefault(name,{})[d['offset']]=d
    out=[]
    for (site,design,law,block),g in groups.items():
        if len(g)<3:continue
        good=all(x['status']=='eligible' for x in g.values())
        out.append(dict(site=site,design=design,law=law,block=block,
            minus5=g[-5]['status'],zero=g[0]['status'],plus5=g[5]['status'],
            recovery_min=min(x['recovery'] for x in g.values()) if good else None,
            worst_subtotal=max(x['subtotal'] for x in g.values()) if good else None,
            worst_low=max(x['low_subtotal'] for x in g.values()) if good and design not in ['A','B'] else None))
    save(root/'bias.csv',out)
if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else HERE
    records=evaluate(root/'operation.csv')
    if root==HERE:assert len(set(map(key,records)))==len(records)==750
    summary(records,root)
