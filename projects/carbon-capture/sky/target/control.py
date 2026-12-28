"""Compare policies on a common weather history. Retain failed schedules."""
import csv,sys
from pathlib import Path
from rank import HERE,BASE,RESEARCH,save
from score import MW,DENSE,CRF,DENS,YR

def read(path):
    with path.open() as file:
        for row in csv.DictReader(file):
            yield {k:x if k in ['site','design','window','status'] else float(x)
                   if x else None for k,x in row.items()}

NAMES={-1:'resin A',-2:'resin B',1:'recipe half rate',2:'recipe wetter',3:'recipe benchmark water and speed'}
FIELDS=['feed_fraction','min_dry','kg_kg_y','power_kWh_t','heat_GJ_t','media_face_USD_t','subtotal','low_subtotal']

def price(d):
    i=int(d['type'])
    prototype=i>0
    p=RESEARCH if prototype else BASE
    L=.008 if prototype else (.012 if i==-1 else .010)
    if d['credit']<=0:return dict.fromkeys(FIELDS)
    mass=d['credit']*MW
    ton=mass*YR/(8784*1000.)
    w=(d['fan']+d['pump']/p.pump)/(3.6*mass)+DENSE/p.dense
    h=(d['raw']-(p.fraction*d['sensible'] if prototype else 0.))/(mass*1000.)
    a=(p.resin/p.years+CRF*p.installed/(DENS*L))/ton
    return dict(zip(FIELDS,[d['credit']/d['feed'],d['min_dry'],ton*1000,w,h,a,
                            w*p.elec*.001+h*p.heat+a,w*.012+h*.4+a if prototype else None]))

def tag(site,i,aim,law,count,decline,x):
    r=x['feed_fraction']
    status='no cycles' if not count else ('changed target' if aim<.745 else
           ('fails service' if r<.745 or x['min_dry']<.995 else 'forecast gas pass'))
    return dict(site=site,kind=NAMES[i],aim=aim,law=law,accepted=count,declined=decline,
                status=status,**x)
def base():
    for d in read(HERE/'field_target.csv'):
        if d['stress'] not in [1,2,3] or d['core'] or d['aim']!=.75:continue
        x=dict(zip(FIELDS,[d['aggregate_recovery'],d['min_dry'],d['annual_production_kg_kg'],
                          d['power_kWh_t'],d['heat_GJ_t'],
                          d['area_USD_t']+d['media_USD_t'] if d['media_USD_t'] else None,
                          d['assumed_base_subtotal'],d['low_utility_subtotal']]))
        yield tag(d['site'],d['stress'],d['aim'],'fixed',d['accepted'],d['declined'],x)
    for d in read(HERE.parent/'amine/campaigns.csv'):
        if d['v']!=1 or d['window']!='expanded' or d['aim']!=.75 or d['warm']:continue
        i=-1 if d['design']=='A' else -2
        x=price(dict(**d,type=i,pump=d['W3'],min_dry=d['min_purity']))
        yield tag(d['site'],i,d['aim'],'fixed',d['cycles'],d['declined'],x)

def main():
    rows=list(base())
    for d in read(HERE/'laws.csv'):
        law=['fixed','half','feedback'][int(d['law'])]
        rows.append(tag(d['site'],d['type'],d['aim'],law,d['n'],d['rejected'],price(d)))
    assert len(rows)==len(set((x['site'],x['kind'],x['aim'],x['law']) for x in rows))==125
    save(HERE/'control.csv',sorted(rows,key=lambda r:(r['kind'],r['site'],-r['aim'],r['law'])))
if __name__=='__main__':main()
