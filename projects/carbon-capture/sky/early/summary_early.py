"""Score only service-matched contrasts. Keep both mechanisms' denominators explicit."""
from set import *
from summary import rate,read,save,median,defaultdict
from budget import evaluate
from panel import panel
import math
def measure(raw,is_year):
    for r in read(raw):
        t=r['type']
        a=t<0
        if is_year:
            z=evaluate(r)
            j=int(r['valve'])-10
            x=dict(bed='A' if a else '7269',mode=modes[j][0],k=r['rate'],cap=3.,site=r['site'],
                   status=z['status'],fault=r['fault'],n=r['n'],reject=r['reject'],last_h=r['last_h'])
        else:
            z=rate(r)
            j=int(r['id'])%len(modes)
            x=dict(id=r['id'],bed='A' if a else '7269',mode=modes[j][0],k=r['rate'],
                cap=3. if r['id']<252 else 1.,C=r['C'],RH=r['RH'],status=z['status'],fault=r['fault'])
        if z['status']=='pass':
            x.update(kg_y=z['kg_kg_y'],recovery=z['recovery'],
                electric=z['power_kWh'],heat=z['heat_GJ'],all_kWh=z['all_kWh'],
                resin=z['resin'],face=z['face'],partial_heat=z['gross_heat_subtotal'],
                partial_12=z['electric_subtotal_12'],partial_30=z['electric_subtotal_30'],
                ceiling=z['electric_ceiling_5'],primary=z['gross_heat_subtotal' if a else 'electric_subtotal_12'])
            if is_year:
                x.update(P=r['peak_P'],suction=r['peak_Lmin'],warm_share=r['warm_C']/r['C'],
                       raw=r['raw_Lmin'],dry_min_all=r['worst_dry'],gap=r['max_energy_gap'])
            else:
                x.update(P=z['peak_pressure'],suction=z['peak_L_min'],warm_share=r['early_C']/r['C_out'],
                       raw=r['pre_peak_Lmin'],dry_min_all=z['purity'],gap=r['check_kJ_kg'],
                       inlet_L=z['suction_L'],CO2_g=r['C_out']*.440095,water_g=r['W_out']*.1801528,
                       air_h=r['air_h'],hold_min=r['seconds']/60.,begin=z['begin_C'],trough=z['dip_C'])
            assert x['raw']<=x['cap']+1.e-5 and x['suction']<=x['raw']+1.e-5
        yield x
def diff(rows,is_year):
    cells=defaultdict(dict);summary=defaultdict(list)
    for d in rows:
        tag=(d['site'],) if is_year else (d['C'],d['RH'])
        cells[d['bed'],d['k'],d['cap'],tag][d['mode']]=d
    out=[]
    for (a,k,cap,tag),g in cells.items():
        for i,j in [(1,3),(0,2),(2,3),(2,4),(3,5),(4,5),(1,5),(0,1),(3,6)]:
            u,v=modes[i][0],modes[j][0]
            if v not in g or u not in g:continue
            b,d=g[u],g[v]
            row=dict(bed=a,k=k,cap=cap,ref=u,test=v,condition='/'.join(map(str,tag)),
                ref_status=b['status'],test_status=d['status'])
            if b['status']==d['status']=='pass':
                gain=b['primary']-d['primary']
                mass=d['kg_y']*.001*(.012 if a=='A' else .00785677339)*476.
                row.update(saving=gain,installed_limit=gain*mass/.075,rate_pct=100.*(d['kg_y']/b['kg_y']-1.),
                    electric_saving=b['all_kWh']-d['all_kWh'],peak_kPa=d['P'],peak_change=d['P']-b['P'],
                    test_air_ceiling=d['ceiling'],test_price=d['primary'])
            summary[a,k,cap,u,v].append(row)
            out.append(row)
    group=[]
    for (a,k,cap,u,v),p in summary.items():
        both=[x for x in p if 'saving' in x]
        r=dict(bed=a,k=k,cap=cap,ref=u,test=v,records=len(p),pairs=len(both),
            lost=sum(x['ref_status']=='pass' and x['test_status']!='pass' for x in p),
            gained=sum(x['ref_status']!='pass' and x['test_status']=='pass' for x in p))
        if both:
            r.update(wins=sum(x['saving']>0 for x in both),
                     min_saving=min(x['saving'] for x in both),median=median(x['saving'] for x in both),
                     install_min=min(x['installed_limit'] for x in both),
                     output_min_pct=min(x['rate_pct'] for x in both),
                     P_max=max(x['peak_kPa'] for x in both),test_max=max(x['test_price'] for x in both))
        group.append(r)
    return group,out
if __name__=='__main__':
    yearly=sys.argv[1]=='year'
    root=HERE if len(sys.argv)<3 else Path(sys.argv[2])
    if yearly:
        if root==HERE:
            assert [(x['site'],x['type'],x['rate'],x['U'],x['valve']) for x in read(root/'path.csv')]==list(panel())
        rows=list(measure(root/'path.csv',True))
        key='calendar'
    else:
        rows=list(measure(root/'start.csv',False))
        assert len(rows)==len(list(plan()))
        key='grid'
        save(root/'center.csv',list(measure(root/'refined.csv',False)))
    save(root/(key+'.csv'),rows)
    groups,comparisons=diff(rows,yearly)
    save(root/(key+'_pairs.csv'),comparisons)
    save(root/(key+'_summary.csv'),groups)
