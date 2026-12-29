"""Price the wall transfer only if clock, recovery and gas product checks are met."""
import sys,os,csv,math
from pathlib import Path
from statistics import median
from shape import panel,HERE
sys.path.insert(0,str(HERE.parent/'plant'))
from annual import save,read,one,BASE,LEAN,MW,DENSE,records
def transfer(row,original):
    i=int(row['id']); ref=original[i]
    assert row['site']==ref['site'] and row['arm']==ref['arm'] and float(row['rate'])==ref['rate']
    omit={'arm','site'}
    h={k:float(v) for k,v in row.items() if v and k not in omit}
    s=panel(218,g=h['slit_um']*1e-6)
    assert abs(s['heat_capacity_added']-h['cp_increment'])<1e-5
    q=dict(id=i,arm=row['arm'],site=row['site'],rate=h['rate'],slit=int(h['slit_um']),
         end=h['cold_end_kPa'],fault=int(h['fault']),rejected=int(h['reject']),
         cycles=int(h['n']),clock=h['last_h'],gas_L_kg=h['gas_L_kg'],
         core_Pa=h['core_Pa_25C'],length_mm=h['physical_length_mm'],
         mean_temp_shortfall=h['deficit_sum']/max(1,h['n']),lowest_dry=h['worst_dry'])
    if h['fault'] or h['credit']<=0 or h['feed']<=0:
        return dict(**q,status='fault' if h['fault'] else 'no delivery'),None
    assert abs(h['residual'])<1.e-4
    kg=MW*h['credit']; kwh=1./(3.6*kg)
    y=h['credit']/h['feed']
    v=dict(ref=ref['ref'],eligible_kg_kg=kg,
        hours_air=h['exposure'],air_m3_t=1000*h['volume']/kg,
        recovery=y,purity=h['worst_dry'],water_kg_t=h['W']*.01801528*1000/kg,
        heater_peak_W_10g=h['peak_W'],vac_peak_L_min_10g=h['peak_Lmin'],
        inlet_high_kPa=ref['inlet_high_kPa'],start_t=h['start_min'],min_t=h['dip_min'],
        panel_kg_m2=ref['panel_kg_m2']*1.05/s['face_factor'],
        slit_area_per_kg=s['area_m2_kg'],slit_volume_per_kg=s['face_factor']/s['slit_density'],
        rack_fill=.65,fan_original=h['fan']*kwh,ideal_vac=h['vacuum']*kwh,
        ideal_dense=DENSE*h['delivered']/h['credit'],
        track_kWh=(h['track06']+h['gap_heat']+h['cold_duty'])*kwh,
        heat_GJ=sum(h[x] for x in ['warm','hold','gap_heat','cold_duty'])/(1000*kg))
    status='below recovery' if y<.745 else ('discard required' if h['reject']>0 or h['worst_dry']<.995 else 'pass')
    assert q['core_Pa']>0 and h['last_h']<=8760
    q.update(status=status,recovery=y,kg_kg_yr_unscaled=kg,relative_output=kg/ref['eligible_kg_kg'],
         CO2_mol_per_cycle=h['credit']/h['n'],purge_mol_per_cycle=h['purge']/h['n'],
         purge_volume_L_per_10g=h['cold_volume']*10/h['n'],
         purge_s=h['cold_seconds']/h['n'],thermal_GJ_t=v['heat_GJ'],water_kg_per_t=v['water_kg_t'],
         increase_heat_GJ=v['heat_GJ']-ref['heat_GJ'],carbon_inventory_change=h['inventory'],
         balance=h['residual'],air_m3_t=v['air_m3_t'])
    return q,dict(**q,**{k:v0 for k,v0 in v.items() if k not in q})
def evaluate(path):
    old=list(records())
    result=[];cost=[];counts=[];quotes=[]
    rows=read(path)
    for d in rows:
        q,r=transfer(d,old)
        result.append(q)
        if q['status']!='pass':continue
        for a in (BASE,LEAN):
            for region in ['US','Daejeon']:
                for heat in ['hp','gas']:
                    z,b,k,c=one(r,a,region,heat)
                    cost.append(dict(slit=q['slit'],end=q['end'],**z,
                        inventory_t=b['installed_kg']/1000,face=b['face_m2'],envelope=b['shell_m3'],
                        vessel_cost=k['vessel']/1e6,plate_cost=k['plates']/1e6,
                        air_headers=k['air_headers']/1e6,vacuum_cost=k['vacuum']/1e6))
    for core in sorted(set((x['arm'],x['slit'],x['end']) for x in result)):
        def match(d):return (d['arm'],d['slit'],d['end'])==core
        label=dict(zip(['arm','slit','end'],core));group=list(filter(match,result))
        ok=[x for x in group if x['status']=='pass']
        delivered=[x for x in group if x.get('relative_output') is not None]
        v=dict(**label,n=len(group),passed=len(ok),faults=sum(bool(x['fault']) for x in group),
            rejected_cycles=sum(x['rejected'] for x in group),cycles=sum(x['cycles'] for x in group),
            discarded_rows=sum(x['rejected']>0 for x in group),recovery_fails=sum(x['status']=='below recovery' for x in group))
        for name in ['relative_output','CO2_mol_per_cycle','lowest_dry','recovery','purge_s','thermal_GJ_t']:
            z=[x[name] for x in delivered]
            if z:v.update({name+'_min':min(z),name+'_median':median(z)})
        counts.append(v)
        if not ok:continue
        for a in (BASE,LEAN):
            for region in ['US','Daejeon']:
                for heat in ['hp','gas']:
                    costs=[x for x in cost if match(x) and x['case']==a.case and x['market']==region and x['heat_source']==heat]
                    prices=[x['at_gate'] for x in costs]
                    quotes.append(dict(**label,case=a.case,market=region,heating=heat,n=len(ok),
                        all_pass=int(len(ok)==16),low=min(prices),median=median(prices),high=max(prices),
                        net_count=sum(x['net_t']>0 for x in costs),
                        median_energy=median(x['subtotal_utility'] for x in costs),
                        median_plant=median(x['plant_USD_million'] for x in costs)))
    return result,counts,cost,quotes
if __name__=='__main__':
    path=HERE/'raw.csv'
    output=evaluate(path)
    assert len(output[0])==288
    for file,rows in zip(('quality','transfer','prices','costs'),output):
        if rows:save(HERE/(file+'.csv'),rows)
