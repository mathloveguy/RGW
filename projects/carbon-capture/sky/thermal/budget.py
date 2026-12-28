"""Annual cost of measured-temperature style controls. Model output only."""
from summary import read,charge,Path,save,HERE,sys,MW,median,defaultdict,Counter
from years import panel
from plan import parameters
def evaluate(r):
    x={k:r[k] for k in ('site','type','rate','U','valve','fault','last_h','n','short_high','pause',
        'reject','worst_dry','peak_Lmin','peak_P','extra_h','miss','start_min','dip_min')}
    x['peak_hot_W']=r['peak_W']
    x['heater_limit_W']=10
    if r['fault']:return dict(**x,status='unresolved')
    if r['credit']<=0:return dict(**x,status='no gas')
    t=r['type']
    mass=r['credit']*MW
    L=.012 if t<0 else float(parameters()[-1])*.001
    heat=r['warm']+r['hold']+r['gap_heat']
    electricity=r['hp']+r['gap_heat']
    price=charge(t,L,mass,r['fan'],r['vacuum'],r['delivered']/r['credit'],heat,electricity,
                 mass*.90/1000)
    recovery=r['credit']/r['feed']
    return dict(**x,status='pass' if recovery>=.745 else 'below recovery',**price,
           recovery=recovery,water_kg=.01801528*r['W']/mass,mean_dip=r['deficit_sum']/r['n'],
           max_dry_sensible_GJ=r['sensible']/(1000.*mass))
def contrast(data):
    blocks=defaultdict(dict)
    for d in data:
        blocks[d['type'],d['rate'],d['U'],d['site']][d['valve']]=d
    rows=[]
    for (t,k,U,site),g in blocks.items():
        a=g[0]
        for j,b in g.items():
            if not j:continue
            x=dict(design='A' if t<0 else '7269',rate=k,UA=U,policy=j,site=site,base=a['status'],trial=b['status'])
            if a['status']==b['status']=='pass':
                x.update(saving_heat=a['gross_heat_subtotal']-b['gross_heat_subtotal'],
                    saving_electric=a['electric_subtotal_30']-b['electric_subtotal_30'],
                    power_cut=a['power_kWh']-b['power_kWh'],output_pct=100.*(b['kg_kg_y']/a['kg_kg_y']-1),
                    heat_change=b['heat_GJ']-a['heat_GJ'],dip_C=b['dip_min'],worst_dry=b['worst_dry'],
                    ceiling=b['electric_ceiling_5'])
            rows.append(x)
    return rows
def stats(rows):
    groups=defaultdict(list)
    for x in rows:groups[x['design'],x['rate'],x['UA'],x['policy']].append(x)
    for (d,k,U,j),g in groups.items():
        good=[r for r in g if 'saving_heat' in r]
        s=dict(design=d,k=k,UA=U,policy=j,comparisons=len(g),pairs=len(good),
               lost=sum(x['base']=='pass' and x['trial']!='pass' for x in g),
               gained=sum(x['base']!='pass' and x['trial']=='pass' for x in g))
        if good:
            for field in ['saving_heat','saving_electric']:
                a=[x[field] for x in good]
                s[field+'_wins']=sum(v>0 for v in a)
                s[field+'_min']=min(a);s[field+'_median']=median(a)
            s.update(worst_production_change=min(x['output_pct'] for x in good),
                     lowest_temperature=min(x['dip_C'] for x in good),
                     median_kWh_saved=median(x['power_cut'] for x in good),
                     all_electric_max_price=min(x['ceiling'] for x in good))
        yield s
def all_cases(root):
    data=[evaluate(r) for r in read(root/'finite.csv')]
    if root==HERE:
        assert [(x['site'],x['type'],x['rate'],x['U'],x['valve']) for x in data]==list(panel())
    comp=contrast(data)
    save(root/'calendar.csv',data)
    save(root/'differences.csv',comp)
    save(root/'limits.csv',list(stats(comp)))
if __name__=='__main__':all_cases(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
