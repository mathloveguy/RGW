"""Annual physical and age crosschecks and size-specific vacuum comparison."""
from assess import *
from statistics import median
sys.path.insert(0,str(HERE.parent/'suction'))
from pumps import bank,MODELS
from inputs import MW,TS
def price_case(row,a,heat,tech):
    site=row['site']
    g=lambda k:float(row[k])
    z,r=rebase(row)
    if r is None:return
    r['site']=site
    r['inlet_high_kPa']=g('high')
    season=8760./float(WINDOW[site]['hours'])
    a=replace(a,headroom=max(a.headroom,season),load_factor=min(a.load_factor,a.availability/season))
    q=environment(site.split('_')[0])
    if heat=='gas' and not q['gas']:return
    MARKETS['regional']=(q['tariff'],q['gas'] or 0.,q['grid'])
    y,d,k,c=one(r,a,'regional',heat)
    per=d['active_kg']/(8760*3600.)
    t_h=TARGET/(8760*a.availability)
    def sizing(vol,peak):
        return vol*per,per*max(a.headroom*vol,365*peak)
    hot=[(g('high'),*sizing(g('high_volume'),g('high_day'))),
         (g('low'),*sizing(g('wet_m3')-g('high_volume'),g('low_day')))]
    cold,design=sizing(g('cold_volume'),g('cold_day'))
    cold_kWh=g('cold_work')/(3.6*z['annual_kg_kg']*a.net_product*a.vacuum_eff)
    vacuum=k['vacuum']
    cc=ACC['15.12']*a.vacuum_cost*a.levy
    pump={}
    if tech=='transfer':
        peak=sizing(g('wet_m3')+g('cold_volume'),g('peak_day'))[1]
        cost=max(vacuum,cc*peak/5.919256995)
    else:
        if min(v[0] for v in hot)<MODELS[tech][2][0][0] or min(v[1] for v in hot)<=0:return
        machines=[bank(p,m,h,tech,a.spare) for p,m,h in hot]
        total=lambda name:sum(s[name] for s in machines)
        cost_cold=cc*max(design/5.919256995,cold_kWh*t_h*a.headroom/385.)
        # Feed actual pump kWh back into the plant at the vacuum shaft boundary.
        load=total('mean_kW')/t_h
        r['ideal_vac']=(load+cold_kWh)*a.vacuum_eff*a.net_product
        cost=cost_cold+total('installed_USD')
        n=total('online_n')
        carbon=per*g('C')
        seal=22*n/(60000.*8.314462618*273.15/101325.)
        pump=dict(online=n,installed=total('installed_n'),product_pump_kWh=load,
              cold_pump_MUSD=cost_cold*1e-6,coolant_circulation_m3_h=total('utility_water_m3_h'),
              purity_upper_with_seal=carbon/(carbon+seal) if tech=='DV800' else None)
        # The larger driving power changes the nominal NETL allowance. Replace
        # that entry exactly, and let the new power propagate through all others.
        vacuum=one(r,a,'regional',heat)[2]['vacuum']
    b=replace(a,vacuum_cost=a.vacuum_cost*cost/vacuum)
    tariff=MARKETS['regional']
    def bill(life):
        MARKETS['regional']=tariff
        return one(r,replace(b,cycle_life=life),'regional',heat)
    y,d,k,c=bill(b.cycle_life)
    assert abs(k['vacuum']-cost)<1.e-4
    if tech!='transfer':assert abs(d['vacuum']-load-cold_kWh)<1.e-6
    net=.995-(d['kWh']*q['grid']*.001+1.2*59.2268534171*d['gas_heat_GJ']+
              a.embodied_kg_t+a.media_kg_kg*d['kg_used_t']+10.)*.001
    leak=g('room_mol_kg')*.01*8.314462618*273.15/101325.*1e6
    record=dict(site=site,model=row['model'],policy=row['policy'],case=a.case,source=heat,tech=tech,
        gate=y['at_gate'],stored=y['stored'],net=net,net_cost=y['stored']/net if net>0 else None,
        energy=y['subtotal_utility'],purchase_kWh=d['kWh'],fuel_GJ=d['gas_heat_GJ'],
        cold_kWh=cold_kWh,all_vac_kWh=d['vacuum'],high_mean=hot[0][1],high_design=hot[0][2],
        low_mean=hot[1][1],low_design=hot[1][2],cold_mean=cold,cold_design=design,
        purity=z['purity'],recovery=z['recovery'],leak_limit_mL_10g=leak,
        pressure_vac_MUSD=cost*1.e-6,headers_MUSD=k['air_headers']*1e-6,plant_MUSD=y['plant_USD_million'],
        installed_media_t=d['installed_kg']/1000,life_y=d['interval_years'],**pump)
    return record,bill
def stability(row):
    n=int(float(row['n']))
    for a in (40,80,120):
        sec=float(row[f'dose{a}_s'])/n
        assert sec>0
        for wet,capacity in [('dry',1.97),('humid',2.10)]:
            decay=-math.log(capacity/2.15)/(72*3600.)
            cycles=-math.log(.9)/(decay*sec)
            yield dict(site=row['site'],policy=row['policy'],model=row['model'],Ea_kJ_mol=a,anchor=wet,
                     s_ge100C=float(row['hot_100_s'])/n,sec_eq_cycle=sec,k_ref_s=decay,
                     cycle_to_90=cycles,for16k_max_ref_loss_pct=100*(1-math.exp(math.log(.9)*72*3600/(16000*sec))))
def min_life(bill,maximum,target):
    # Monotone under uniform replacement costs, calendar damage and no salvage.
    lo=0;hi=maximum
    if bill(hi)[0]['at_gate']>target:return None
    while hi>lo+1:
        mid=(lo+hi)//2
        if bill(mid)[0]['at_gate']>target:lo=mid
        else:hi=mid
    return hi
def analyze(rows):
    totals=[];life=[];valid=[];basic=[];calls={}
    for row in rows:
        m=assess(row,BASE,'hp','regional')
        basic.append(m)
        if m['status']!='pass':continue
        valid.append(row)
        life+=list(stability(row))
        for case in (BASE,LEAN):
            for heat in ['hp','gas']:
                for tech in ('transfer',*MODELS):
                    p=price_case(row,case,heat,tech)
                    if not p:continue
                    d,bill=p
                    if tech=='transfer' and heat=='hp' and case==BASE:assert abs(d['gate']-m['gate'])<1.e-5
                    key=tuple(d[k] for k in ('site','model','case','source','tech','policy'))
                    calls[key]=d,bill
    cohorts={}
    for (site,model,a,heat,tech,tag),(d,bill) in calls.items():
        base=calls.get((site,model,a,heat,tech,'old'))
        if base:
            d['gate_change_pct']=100*(d['gate']/base[0]['gate']-1)
            if tag!='old' and a==BASE.case and heat=='hp':
                d['cycles_match_old']=min_life(bill,16000,base[0]['gate'])
        if a==BASE.case and heat=='hp':
            for v in life:
                if (v['site'],v['model'],v['policy'],v['Ea_kJ_mol'])!=(site,model,tag,80):continue
                n=math.floor(v['cycle_to_90'])
                if n>0:
                    age=bill(min(16000,n))[0]['at_gate']
                    assert age>=d['gate']-1.e-5
                    d['gate_age_'+v['anchor']]=age
        totals.append(d)
        cohorts.setdefault((model,a,heat,tech,tag),[]).append(d)
    report=[]
    for (model,a,heat,tech,tag),lst in cohorts.items():
        s=dict(model=model,case=a,source=heat,tech=tech,policy=tag,n=len(lst),
               carbon_positive=sum(d['net']>0 for d in lst))
        for k in ['gate','energy','net_cost','all_vac_kWh','gate_change_pct','cycles_match_old',
                  'gate_age_dry','gate_age_humid','leak_limit_mL_10g','purity_upper_with_seal']:
            arr=[d[k] for d in lst if d.get(k) is not None]
            if arr:
                for fn in (min,median,max):s[k+'_'+fn.__name__]=fn(arr)
        report.append(s)
    return basic,life,totals,report
if __name__=='__main__':
    data=read(Path(sys.argv[1]))
    assert len(data)==len({(v['model'],v['policy'],v['site']) for v in data})==60
    for name,rows in zip(['annual','exposure','pump','summary'],analyze(data)):
        save(HERE/(name+'.csv'),rows)
