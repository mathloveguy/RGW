"""Compare intervals within the same hardware. Debit all gross thermal energy."""
from plan import HERE,csv,sys,cases
from pathlib import Path
from collections import Counter,defaultdict
from statistics import median
sys.path.insert(0,str(HERE.parent/'amine'))
from score import BASE,RESEARCH,DENSE,MW,YR,DENS,CRF
def read(path):
    with path.open() as f:
        for row in csv.DictReader(f):
            yield {k:(v if k=='site' else float(v)) for k,v in row.items() if v}
def save(path,rows):
    if not rows:return
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(v,'.10g') if type(v)==float else v for k,v in r.items()})

def charge(t,L,m,fan,work,dense,heat,hp,rate):
    p=BASE if t<0 else RESEARCH
    E=(fan+work/p.pump)/(3.6*m)+DENSE/p.dense*dense
    allE=E+hp/(3.6*m)
    Q=heat/(1000*m)
    area=p.installed*CRF/(DENS*L*rate)
    medium=p.resin/(rate*p.years)
    # Compare both thermal procurement and an ambient-electric source.
    return dict(kg_kg_y=rate*1000.,power_kWh=E,heat_GJ=Q,all_kWh=allE,
       face=area,resin=medium,
       gross_heat_subtotal=area+medium+Q*p.heat+E*.001*p.elec,
       electric_subtotal_30=area+medium+allE*.03,
       electric_subtotal_12=area+medium+allE*.012,
       electric_ceiling_5=1000.*(5.-area-medium)/allE)
def rate(d):
    q={k:d[k] for k in ['id','type','model','C','RH','rate','UA','W','early','activation','dt','extra','speed']}
    if d['fault']:return dict(**q,status='fault '+str(int(d['fault'])))
    dry=d['C_out']/(d['C_out']+d['I_out'])
    recovery=(d['C_out']-d['error'])/d['feed']
    reason='pass' if recovery>=.745 and dry>=.995 else ('purity' if dry<.995 else 'recovery')
    mass=d['C_out']*MW
    ton=YR*mass/1000./(d['air_h']+d['seconds']/3600.)
    out=charge(d['type'],d['L_m'],mass,d['fan'],d['purgeW']+d['work'],1.,
               d['warm']+d['hold'],d['hp'],ton)
    return dict(**q,status=reason,**out,recovery=recovery,purity=dry,
             release_C=d['C_out'],release_W=d['W_out'],begin_C=d['begin_C'],dip_C=d['dip_C'],
             end_C=d['final_C'],cool_C=d['cool_C'],turn_min=d['seconds']/60,
             peak_hot_W=d['peak_hold_W'],peak_all_W=d['peak_W'],peak_L_min=d['peak_Lmin'],suction_L=d['volume_L'],
             peak_pressure=d['max_P'],pressure_before_drain=d['start_P'],
             residual=d['residual'],contact_h=d['air_h'],fraction_first=d['C_early']/d['C_out'])
def grouped(rows):
    result=[]
    group=defaultdict(list)
    for d in rows:
        tag=(d['type'],d['model'],d['rate'],d['UA'],d['W'],d['activation'],d['extra'],d['speed'],d['early'])
        group[tag].append(d)
    for k,g in group.items():
        if k[-1]==0:continue
        ref=group[k[:-1]+(0.,)]
        if len(g)!=len(ref):continue
        pairs=[(x,y) for x,y in zip(g,ref) if x['status']==y['status']=='pass']
        z=dict(zip('type model rate UA W activation extra speed early'.split(),k))
        z.update(pairs=len(pairs),lost=sum(x['status']!='pass' and y['status']=='pass'
                       for x,y in zip(g,ref)),gained=sum(x['status']=='pass' and y['status']!='pass'
                       for x,y in zip(g,ref)))
        if pairs:
            for field,short in [('gross_heat_subtotal','heat'),('electric_subtotal_30','electric')]:
                diff=[y[field]-x[field] for x,y in pairs]
                z[short+'_wins']=sum(c>0 for c in diff)
                z[short+'_min']=min(diff);z[short+'_median']=median(diff)
            z.update(min_temp=min(x['dip_C'] for x,y in pairs),
                     max_turn=max(x['turn_min'] for x,y in pairs),
                     worst_output_change=min(100.*(x['kg_kg_y']/y['kg_kg_y']-1.) for x,y in pairs))
        result.append(z)
    return result
def report(path,dest):
    rows=[rate(r) for r in read(path)]
    if dest==HERE:assert len(rows)==len(list(cases()))
    stats=Counter((d['type'],d['model'],d['status']) for d in rows)
    save(dest/'status.csv',[dict(type=i,model=v,status=s,n=n) for (i,v,s),n in sorted(stats.items())])
    save(dest/'transfer.csv',grouped(rows))
    center=[d for d in rows if d['C']==25 and d['RH']==.5 and d['activation']==20 and d['W']==10
            and d['extra']==1 and d['speed']==3]
    save(dest/'center.csv',center)
    primary=[d for d in rows if d['UA']==.3 and d['model']==1 and d['activation']==20
             and d['extra']==1 and d['speed']==3 and d['W']==10 and d['rate']==.01 and d['early'] in [0,.6]]
    save(dest/'operating.csv',primary)
if __name__=='__main__':report(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
