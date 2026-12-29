"""Capital and energy screen using simulated wet suction and purge volume."""
from challenge import HERE,read,save,programs,run
from money import convert,BASE,LEAN,one,replace,environment,MARKETS,TARGET,WINDOW
from inputs import ACC,crf
from pathlib import Path
import sys,math
def rebase(row):
    f=dict(row)
    if f['policy']=='112_same':f['same_chemistry']=1
    days=int(f['hours'])/24
    scaling=365/days
    # For an artificial block trial only, repeat mean flow, heat and productivity rates.
    for key in ('n','exposure','volume','feed','fan','W','credit','delivered','vacuum',
                'track06','gap_heat','cold_duty','warm','hold'):
        f[key]=str(float(f[key])*scaling)
    # convert() expects a meteorological key. Ignore that field until actual pricing.
    if f['site']=='blocks':f['site']=next(iter(WINDOW))
    z,r=convert(0,{k:v for k,v in f.items() if k!='policy'})
    return z,r
def assess(row,a,source='hp',price_market='US'):
    site=row['site'];g=lambda k:float(row[k])
    z,r=rebase(row)
    ret=dict(model=row['model'],policy=row['policy'],site=site,case=a.case,source=source,market=price_market,
        fault=int(g('fault')),status=z['status'],n=z['cycles'],rejected=z['rejected'],dry=z['purity'],recovery=z['recovery'])
    if r is None:return ret
    r['site']=site
    r['inlet_high_kPa']=g('high')
    if site!='blocks':
        season=8760./float(WINDOW[site]['hours'])
        a=replace(a,headroom=max(a.headroom,season),load_factor=min(a.load_factor,a.availability/season))
        if price_market=='regional':
            q=environment(site.split('_')[0])
            if source=='gas' and not q['gas']:return
            MARKETS['regional']=(q['tariff'],q['gas'] or 0.,q['grid'])
    y,d,k,c=one(r,a,price_market,source)
    volume=g('wet_m3')+g('cold_volume')
    # Use scheduled envelope, plus the busiest complete or partial 24 h UTC bin.
    mean=volume*d['active_kg']/(3600*g('hours'))
    peak=g('peak_day')*d['active_kg']/86400
    flow=max(a.headroom*mean,peak)
    multiple=max(d['vac_multiple'],flow/5.919256995)
    delta=ACC['15.12']*a.vacuum_cost*a.levy*(multiple-d['vac_multiple'])
    # Re-enter the exact parent capital/carrying-cost calculation through vacuum_cost.
    factor=multiple/d['vac_multiple']
    b=replace(a,vacuum_cost=a.vacuum_cost*factor)
    corrected,F,K,C=one(r,b,price_market,source)
    assert abs(K['vacuum']-k['vacuum']-delta)<1.e-6
    ret.update(temp=g('top_K')-273.15,kg_kg_year=r['eligible_kg_kg'],per_cycle=z['per_cycle'],
        wet_load=g('wet_m3')/g('n'),cold_load=g('cold_volume')/g('n'),
        high_fraction=g('at_high')/g('C'),heat_GJ_t=r['heat_GJ'],
        vacuum_kWh_t=d['vacuum']/a.grid_eff,thermal_kWh_t=d['heating']/a.grid_eff,
        life=d['interval_years'],media=d['installed_kg'],mean_suction=mean,peak_day=peak,
        design_m3_s=flow,volume_multiple=flow/5.919256995,power_multiple=d['vacuum_kW']/385,
        old_min_suction=d['minimum_dry_suction_m3_s'],old_vacuum_M=k['vacuum']/1.e6,
        vacuum_M=K['vacuum']/1.e6,plant_M=corrected['plant_USD_million'],variable_utility=y['subtotal_utility'],
        power=d['kWh'],gas=d['gas_heat_GJ'],initial_gate=y['at_gate'],gate=corrected['at_gate'])
    return ret
def options(rows):
    return [assess(r,a,source) for r in rows for a in (BASE,LEAN) for source in ('hp','gas')]
def plan(data):
    # Require cost reduction in both supply scenarios at engineering equipment terms.
    # Select the lowest worst relative price, retaining the 112 °C ceiling in the hot group.
    result=[]
    for model in ('218','wall'):
        ok={(d['policy'],d['source']):d for d in data
            if d['model']==model and d['status']=='pass' and d['case']==BASE.case}
        if not ('old','gas') in ok:continue
        for kind,limit in [('mild',98.),('hot',112.)]:
            scores={}
            for spec in programs():
                k,t,high,low=spec
                if not t or t>limit or (k,'gas') not in ok:continue
                scores[k]=max(ok[k,s]['gate']/ok['old',s]['gate'] for s in ('hp','gas'))
            if scores:
                best=min(scores,key=scores.get)
                result.append(dict(model=model,group=kind,policy=best,worst_relative=scores[best],
                                eligible=len(scores),both_cheaper=int(scores[best]<1)))
    return result
def requests(data,sites):
    pool=plan(data)
    for m in ('218','wall'):
        tags={'old'}|{x['policy'] for x in pool if x['model']==m}
        for spec in programs():
            if spec[0] in tags:
                for site in sites:yield site,spec,m
if __name__=='__main__':
    data=options(read(Path(sys.argv[1])))
    save(HERE/'challenge.csv',data)
    picks=plan(data)
    if picks:save(HERE/'picks.csv',picks)
    print(picks)
    if len(sys.argv)>2:
        queries=list(requests(data,sys.argv[3:]))
        run(Path(sys.argv[2]).resolve(),queries,False)
