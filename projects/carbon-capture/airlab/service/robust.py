"""Transfer two policies to the same chemistry. Price with and without transferred thermal stress."""
from refrigeration import *
from rank import stability
from inputs import STRESS,KDEMAND
from money import SITES
HOT='112_same'
COOL='98_24_6'
def records(include=False):
    raw=[r for r in load([HERE/'same.csv']) if r['policy'] in (HOT,COOL) and r['model']=='218']
    if include:
        for k in ('98','112'):raw+=read(HERE/f'more{k}.csv')
    keys={(r['site'],r['policy']) for r in raw}
    assert len(keys)==len(raw)==(84 if include else 20)
    return sorted(raw,key=lambda r:(r['site'],r['policy']))
def costs(raw):
    for row in raw:
        check,_=rebase(row)
        if check['status']!='pass':continue
        decay={r['anchor']:r for r in stability(row) if r['Ea_kJ_mol']==80}
        for plant in (LEAN,BASE,STRESS):
            for src in ('hp','gas'):
                for mode in ('cycle_cap','dry','humid'):
                    cap=plant.cycle_life
                    if mode!='cycle_cap':cap=min(cap,int(decay[mode]['cycle_to_90']))
                    b=replace(plant,cycle_life=cap)
                    result=calculate(row,b,src,'design_loop')
                    if not result:continue
                    result.update(age=mode,cap=cap,eq_s=decay['dry']['sec_eq_cycle'],
                        max_loss_16k=decay['dry']['for16k_max_ref_loss_pct'])
                    r,p,y,d,k,c=calculate(row,b,src,'design_loop',details=True)
                    free=one(r,p,'regional',src,0.)[0]['at_gate']
                    leanest=replace(p,cycle_life=10**9,shelf_y=1.e3)
                    floor=one(r,leanest,'regional',src,0.)[0]['at_gate']
                    result.update(gate_free_media=free,gate_per_media_USD_kg=(y['at_gate']-free)/y['media_price'],
                        free_immortal_no_meter=floor-result['utility_factor']*result['energy'],
                        standby=round(100*p.spare),life_y=d['interval_years'],charges=d['fills'])
                    # A separate demand-charge sensitivity where the split is known.
                    if row['site']=='daejeon_2025':
                        uplift=KDEMAND*(.90/p.load_factor-1.)
                        result.update(power_with_demand=result['tariff']+uplift,
                                      gate_with_demand=y['at_gate']+uplift*d['kWh']*.001*result['utility_factor'])
                    assert abs(result['net']-(result['grid_limit']-result['grid'])*d['kWh']/1.e6)<1.e-8
                    yield result
def winner(case,objective,site,rows):
    # Select a single design minimizing worst dollars over all three life cases.
    group=[r for r in rows if r['site']==site and r['case']==case]
    def select(s):return min(s,key=lambda a:(a[0],a[1:])) if s else None
    out=dict(site=site,case=case,objective=objective,extension=int(site not in sites()))
    bag=[]
    for policy in (HOT,COOL):
        for source in ('hp','gas'):
            g=[r for r in group if r['policy']==policy and r['source']==source and r['qualify']]
            if len(g)!=3 or any(x[objective] is None for x in g):continue
            worst=max(g,key=lambda x:x[objective])
            v=worst[objective]
            out[policy+'_'+source]=v
            bag.append((v,policy,source,worst['age']))
    if bag:
        value,policy,source,age=select(bag)
        w=next(x for x in group if (x['policy'],x['source'],x['age'])==(policy,source,age))
        out.update(decision='candidate',policy=policy,source=source,worst=age,value=value,
                   gate=w['gate'],net=w['net'],net_cost=w['net_cost'],grid_limit=w['grid_limit'],
                   energy=w['energy'],capital=w['capital'],plant_MUSD=w['plant_MUSD'])
    else:out['decision']='no eligible option'
    return out
def main(full):
    data=records(full)
    cases=list(costs(data))
    sel=[winner(plant.case,obj,site,cases) for site in sorted(set(x['site'] for x in data))
         for plant in (BASE,LEAN,STRESS) for obj in ('gate','net_cost')]
    hold=[{k:v for k,v in assess(row,BASE,'hp','regional').items()
           if k in ('site','policy','model','fault','status','n','rejected','dry','recovery')} for row in data]
    if full:
        assert len({x['site'].split('_')[0] for x in data})==len(SITES)
        for file,rows in zip(('matched','costs','decision'),(hold,cases,sel)):
            save(HERE/(file+'.csv'),rows)
    return cases,sel
if __name__=='__main__':main(True)
