"""DA3 ring-water and refrigeration allowance with a separately sized purge train."""
from match import HERE,read,sites
from rank import assess,price_case,bank,rebase,MODELS,ACC,MARKETS,TARGET,MW,one,replace,WINDOW,environment,save,BASE,LEAN,math
import sys
from pathlib import Path
from statistics import median
# Scenario terms. Leak means the fractional turnover of recirculated seal fluid.
OPTIONS={'lean_loop':(4.,.01,.7,1.,1.15),
         'design_loop':(3.,.05,1.,1.30,1.4),
         'difficult_loop':(2.,.15,1.6,2.35,2.)}
from inputs import crf
def calculate(row,a,source,mode,knockout=False,details=False):
    z,r=rebase(row)
    if r is None:return
    cop,leak,installed,pump_mult,peak=OPTIONS[mode]
    site=row['site']
    g=lambda k:float(row[k])
    env=environment(site.split('_')[0])
    if source=='gas' and not env['gas']:return
    MARKETS['regional']=(env['tariff'],env['gas'] or 0.,env['grid'])
    season=8760/float(WINDOW[site]['hours'])
    a=replace(a,headroom=max(a.headroom,season),load_factor=min(a.load_factor,a.availability/season))
    r.update(site=site,inlet_high_kPa=g('high'))
    tonnes_hr=TARGET/(8760*a.availability)
    B=1000*TARGET/(8760*3600*a.availability*r['eligible_kg_kg'])
    def flow(n,peakday):
        return n*B,B*max(a.headroom*n,365*peakday)
    # Mechanical suction and seal circulation increase in proportion to required
    # production. Per-pump water circulation is a curve input, independent of the
    # idle spare count. Fractional operation for average, integer duty counts.
    def packages(v):
        return [bank(p,m/v,h/v,'DA3',a.spare) for p,(m,h) in [
            (g('high'),flow(g('high_volume'),g('high_day'))),
            (g('low'),flow(g('wet_m3')-g('high_volume'),g('low_day')))]]
    water0=sum(d['utility_water_m3_h'] for d in packages(1.))/tonnes_hr
    ts=273.15+(60-32)*5/9
    henry=.035*math.exp(2400*(1/ts-1/298.15))
    bleed0=water0*leak
    dissolved=bleed0*1000*henry*1.01325*MW/1000
    assert 0<=dissolved<.05
    b=replace(a,net_product=a.net_product*(1-dissolved))
    prod=packages(b.net_product)
    total=lambda key:sum(t[key] for t in prod)
    ring=total('mean_kW')/tonnes_hr
    water=total('utility_water_m3_h')/tonnes_hr
    cold=g('cold_work')/(3.6*z['annual_kg_kg']*b.net_product*b.vacuum_eff)
    purge=flow(g('cold_volume'),g('cold_day'))[1]/b.net_product
    cold_cap=ACC['15.12']*b.vacuum_cost*b.levy*max(purge/5.919256995,cold*tonnes_hr*b.headroom/385.)
    # 30 m recirculating pump head, 65% wire-to-water, 1,000 kg/m3.
    loop=water*1000.*9.80665*30/(3.6e6*.65)
    # Remove heat at cold grade for all evolved water (including prior knockout),
    # product sensible heat and pump work. Also chill makeup from 35 C.
    thermal=(.00245*r['water_kg_t']+.10)/b.net_product+.0036*(ring+loop)+water*leak*.00418*(308.15-ts)
    pv=g('high')*g('high_volume')+g('low')*(g('wet_m3')-g('high_volume'))
    vapor=pv/(.008314462618*298.15)-g('C')
    assert vapor>=-1.e-4
    condensate=max(0.,g('W')-max(0.,vapor))*.01801528*1000/(g('credit')*MW*b.net_product)
    shift=.00245*condensate if knockout else 0.
    thermal-=shift
    chiller=thermal/.0036/cop
    kW=thermal/.0036*tonnes_hr*max(peak,b.headroom)
    # Installed chiller and service package. Do not count the same rejected
    # duty both on the plant cooling tower and the dedicated air-cooled skid.
    r.update(ideal_vac=(ring+cold)*b.net_product*b.vacuum_eff,
        ring_refrigerated_GJ=thermal-.0036*loop-water*leak*.00418*(308.15-ts),
        ring_kWh=loop+chiller,ring_water_cost=leak*water*(1.80+2.40+.14),
        ring_skid=cold_cap+total('installed_USD')*pump_mult,
        ring_thermal_cost=kW*b.pump_USD_kW*installed*b.levy)
    y,d,k,c=one(r,b,'regional',source)
    assert abs(d['vacuum']-ring-cold)<1.e-6
    net=.995-(d['kWh']*env['grid']*.001+1.2*59.2268534171*d['gas_heat_GJ']+
              b.embodied_kg_t+b.media_kg_kg*d['kg_used_t']+10.)*.001
    if details:return r,b,y,d,k,c
    utility_factor=1+1.093*crf(b.wacc,b.years)/(12*b.availability)
    out=dict(site=site,model=r['arm'],policy=row['policy'],case=b.case,source=source,loop=mode,
        condenser='tower' if knockout else 'cold',prior_condensate_min=condensate,
        transferred_GJ=shift,recovery=z['recovery'],finished=z['recovery']*b.net_product,
        qualify=int(z['recovery']*b.net_product>=.745),purity=z['purity'],cycles=z['cycles'],
        signal=env['signal'],schedule_rate=g('rate'),gate=y['at_gate'],stored=y['stored'],net=net,
        net_cost=y['stored']/net if net>0 else None,plant_MUSD=y['plant_USD_million'],
        grid_kWh=d['kWh'],gas_GJ=d['gas_heat_GJ'],energy=y['subtotal_utility'],tariff=env['tariff'],
        medium_t=d['installed_kg']/1000,ring_units=total('installed_n'),seal_tonnes_per_t=water,
        blowdown_m3=water*leak,dissolved_kg_t=dissolved*1000/b.net_product,product_yield=b.net_product,
        cooling_water_m3=d['makeup_m3'],cold_purge_kWh=cold,ring_kWh=ring,loop_kWh=loop,
        refrigeration_GJ=thermal,chiller_kWh=chiller,chiller_kW=kW,chiller_MUSD=k['ring_refrigerator']/1.e6,
        pump_MUSD=k['vacuum']/1.e6,chemistry_spend=y['replacements'],air_cost_MUSD=k['air_headers']*1.e-6)
    out.update(capital=y['capital'],fixed=y['fixed'],maintenance=y['maintenance_parts'],
        water=y['water'],consumables=y['filters_chemicals'],monitoring=y['monitoring'],retirement=y['retirement'],
        gas_price=env['gas'] if source=='gas' else None,grid=env['grid'],grid_limit=env['grid']+net*1.e6/d['kWh'],
        utility_factor=utility_factor,no_utility_charge=y['at_gate']-utility_factor*y['subtotal_utility'],
        heating_kWh=d['heating']/b.grid_eff,compressor_kWh=d['dense']/b.grid_eff,fan_kWh=d['fan']/b.grid_eff,
        hot_GJ=d['heat_input_GJ'],material_USD_kg=y['media_price'],media_use=d['kg_used_t'])
    return out
def study(data):
    validity=[];prices=[]
    for r in data:
        ok=assess(r,BASE,'hp','regional')
        validity.append(ok)
        if ok['status']!='pass':continue
        for a in (BASE,LEAN):
            for source in ('hp','gas'):
                ref=price_case(r,a,source,'DA3')
                if not ref:continue
                raw=ref[0]
                for mode in OPTIONS:
                    bill=calculate(r,a,source,mode)
                    bill.update(no_seal_loop=raw['gate'],base_net=raw['net'],
                        loop_delta=bill['gate']-raw['gate'])
                    prices.append(bill)
                    if mode=='design_loop':
                        alt=calculate(r,a,source,mode,True)
                        saved=alt['transferred_GJ']*(1/(.0036*OPTIONS[mode][0])-a.cooling_kWh_GJ)/a.grid_eff
                        assert abs(bill['grid_kWh']-alt['grid_kWh']-saved)<1e-6
                        alt.update(no_seal_loop=raw['gate'],base_net=raw['net'],
                            loop_delta=alt['gate']-raw['gate'],knockout_delta=alt['gate']-bill['gate'])
                        prices.append(alt)
    fits=[]
    fields=('model','policy','case','source','loop','condenser')
    for key in sorted(set(tuple(r[k] for k in fields) for r in prices if r['qualify'])):
        def applies(r):return r['qualify'] and tuple(r[k] for k in fields)==key
        sub=list(filter(applies,prices))
        best=min(sub,key=lambda r:r['gate'])
        live=[r for r in sub if r['net']>0]
        bestnet=min(live,key=lambda r:r['net_cost']) if live else None
        row=dict(zip(fields,key))
        row.update(n=len(sub),positive=len(live),low=best['gate'],low_site=best['site'],signed_at_low=best['net'],
            net_low=bestnet['net_cost'] if live else None,net_site=bestnet['site'] if live else None)
        for c in ('gate','stored','net','energy','loop_delta','chiller_kWh','blowdown_m3','medium_t'):
            row[c+'_median']=median(x[c] for x in sub)
        fits.append(row)
    return validity,prices,fits
def load(args):
    r=[x for x in read(HERE.parent/'lift'/'long.csv') if x['policy']!='old']
    for f in args:r.extend(read(Path(f)))
    return r
if __name__=='__main__':
    for file,rows in zip(('quality','prices','results'),study(load(sys.argv[1:]))):
        save(HERE/(file+'.csv'),rows)
