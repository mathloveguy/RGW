"""Contrast the two nominal pump designs and a larger single-pressure rival."""
from select_pressure import panel,HERE,Path,sys,read,save,defaultdict
from budget import evaluate
from statistics import median
def pairs(path):
    for j,(task,d) in enumerate(zip(panel(),read(path),strict=True)):
        site,m,k,u,v,p,q,cap=task
        assert (d['site'],d['type'],d['rate'],d['U'],d['valve'])==task[:5]
        y=evaluate(d)
        b='A' if m==-1 else '7269'
        name=('single','split','large')[j%3]
        fixed=dict(bed=b,k=k,site=site,model=name,high=p,low=q,pre_cap=cap,
                   status=y['status'],fault=d['fault'],hours=d['last_h'],n=d['n'],rejected=d['reject'])
        if y['status']=='pass':
            assert d['raw_Lmin']<cap+1e-4 and d['peak_Lmin']<=d['raw_Lmin']+1.e-5
            fixed.update(kg_y=y['kg_kg_y'],recovery=y['recovery'],worst_dry=d['worst_dry'],warm_C=d['warm_C']/d['C'],
                primary=y['gross_heat_subtotal' if m<0 else 'electric_subtotal_12'],power=y['power_kWh'],
                heat=y['heat_GJ'],electric=y['all_kWh'],resin=y['resin'],face=y['face'],price5=y['electric_ceiling_5'],
                CO2_kg_m2=y['kg_kg_y']*(.012 if m<0 else .00785677339)*476,
                max_P=d['peak_P'],suction=d['peak_Lmin'],peak_vapor=d['raw_Lmin'])
        yield fixed
def compare(rows):
    cells=defaultdict(dict)
    for d in rows:cells[d['bed'],d['k'],d['site']][d['model']]=d
    for (b,k,s),g in cells.items():
        for x in ('single','large'):
            ref=g[x];r=g['split']
            z=dict(bed=b,k=k,site=s,control=x,baseline=ref['status'],split=r['status'])
            if ref['status']==r['status']=='pass':
                a=ref['primary']-r['primary']
                z.update(saving=a,installed_increment=a*r['CO2_kg_m2']/75.,
                    electricity_cut=ref['power']-r['power'],heat_change=r['heat']-ref['heat'],
                    all_kWh_cut=ref['electric']-r['electric'],output_pct=100.*(r['kg_y']/ref['kg_y']-1.),
                    pressure_change=r['max_P']-ref['max_P'])
            yield z
def summary(comp):
    groups=defaultdict(list)
    for row in comp:groups[row['bed'],row['k'],row['control']].append(row)
    for (b,k,n),g in groups.items():
        h=[r for r in g if 'saving' in r]
        z=dict(bed=b,k=k,control=n,records=len(g),pairs=len(h),wins=sum(x['saving']>0 for x in h),
               gained=sum(r['baseline']!='pass' and r['split']=='pass' for r in g),
               lost=sum(r['baseline']=='pass' and r['split']!='pass' for r in g))
        if h:
            z.update(median=median(r['saving'] for r in h),least=min(r['saving'] for r in h),
                greatest=max(r['saving'] for r in h),min_install=min(r['installed_increment'] for r in h),
                min_output_pct=min(r['output_pct'] for r in h))
        yield z
if __name__=='__main__':
    r=list(pairs(HERE/'qualified.csv'));comp=list(compare(r))
    save(HERE/'costs.csv',r);save(HERE/'paired.csv',comp);save(HERE/'performance.csv',list(summary(comp)))
