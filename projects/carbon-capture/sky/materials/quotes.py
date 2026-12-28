"""Infer common price and replacement limits from actual delivered annual volumes."""
from setups import HERE,csv
from summary import save,defaultdict
from statistics import median

def rows():
    with (HERE/'seasons.csv').open() as f:
        for x in csv.DictReader(f):
            if x['high']!='6' or x['status']!='pass':continue
            yield {k:v if k in ('site','status') else float(v) for k,v in x.items()}

def quotes():
    for x in rows():
        m=x['kg_kg_y'];a=x['kg_m2_y'];n=x['cycles']*.90
        z=dict(site=x['site'],k=x['k'],recipe=int(x['recipe']),cycles_per_year=n,
            five_year_cycles=5*n,kg_per_cycle=m/n,kg_per_fill_5y=5*m)
        # Every count assumes constant cycle output and full availability as modeled.
        for t,e,res in [(5,4,1),(5,6,0),(5,12,0),(10,12,0),(19,12,0),(19,30,0)]:
            key=f'b{t}_p{e}_r{res}'
            spare=t-res-x['total']*e*.001-75*5/a
            z[key+'_USD_t_remaining']=spare
            z[key+'_max_price_5y']=spare*.005*m
            if spare>0:
                z[key+'_min_cycles_030']=300*n/(spare*m)
                z[key+'_min_cycles_764']=7640*n/(spare*m)
                z[key+'_min_years_030']=300/(spare*m)
        yield z

def crossover():
    groups=defaultdict(dict)
    for x in rows():groups[x['site'],x['k']][int(x['recipe'])]=x
    for (s,k),g in groups.items():
        a,b=g[7269],g[218]
        d=(1000/a['kg_kg_y']-1000/b['kg_kg_y'])
        # Cost(7269) minus cost(218) = d * annualized price - saved.
        assert d>0
        for e,f,l in [(12,5,5),(30,5,5),(12,30,2),(30,30,2)]:
            saved=(b['total']-a['total'])*.001*e+75*f*(1/b['kg_m2_y']-1/a['kg_m2_y'])
            equal=saved/d*l
            yield dict(site=s,k=k,price_MWh=e,face=f,years=l,price_kg_equal=equal,
                delta_USD_t=d*(.30 if l==5 else 7.64)/l-saved,
                # A cycle warranty can cap calendar life even on apparently cheap media.
                cycle_delta_at_16000=(.30 if l==5 else 7.64)*1000*(
                max(1/l,a['cycles']*.90/16000)/a['kg_kg_y']-
                max(1/l,b['cycles']*.90/16000)/b['kg_kg_y'])-saved)

if __name__=='__main__':
    data=list(quotes());save(HERE/'warranty.csv',data)
    x=list(crossover());save(HERE/'crossover.csv',x)
    for e,f in [(12,5),(30,5),(12,30),(30,30)]:
        q=[r for r in x if (r['price_MWh'],r['face'])==(e,f)]
        u=[r['price_kg_equal'] for r in q]
        print('Power / face / crossover min, median, max / 218 cheaper / with 16k',e,f,
            *(round(t,3) for t in (min(u),median(u),max(u))),sum(r['delta_USD_t']>0 for r in q),
            sum(r['cycle_delta_at_16000']>0 for r in q))
    for i in (7269,218,6532):
        g=[r for r in data if r['recipe']==i]
        n=[r['five_year_cycles'] for r in g]
        print(i,min(n),max(n),sum(t>16000 for t in n))
        for key in ('b5_p4_r1','b5_p6_r0','b10_p12_r0','b19_p12_r0','b19_p30_r0'):
            req=[r[key+'_min_cycles_030'] for r in g if key+'_min_cycles_030' in r]
            print(key,len(req),round(min(r[key+'_max_price_5y'] for r in g),3),
                round(max(req),2) if len(req)==16 else 'infeasible')
