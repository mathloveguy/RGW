"""Engineering prices, region flags and counterfactual net removal on common boundaries."""
from climate import HERE,save,read
import sys,math
from statistics import median
sys.path.insert(0,str(HERE.parent/'plant'))
sys.path.insert(0,str(HERE.parent/'cassette'))
from annual import one,BASE,LEAN,STRESS,MARKETS,records,DENSE,MW,replace,TARGET,crf
from shape import panel
def by(path,key):
    return {r[key]:r for r in read(HERE/path)}
SITES=by('points.csv','station')
GRID=by('../worldgrid/grid.csv','iso3')
ENERGY=by('../worldpower/worldpower.csv','ISO3')
WINDOW={r['series']:r for r in read(HERE/'windows.csv') if r['window']=='extended'}
LINEAGE=by('manifest.csv','series')
NEW={s for s in SITES if not any(r['source']=='previous' and r['series'].split('_')[0]==s for r in LINEAGE.values())}
TEMPLATES={r['arm']:r for r in records()}
def idtag(site):
    s,y=site.split('_')
    return dict(site=site,station=s,year=int(y),iso3=SITES[s]['iso3'],new_station=int(s in NEW),
            old_record=int(LINEAGE[site]['source']=='previous'))
def environment(key):
    iso=SITES[key]['iso3']
    mix=GRID[iso]
    supply=ENERGY.get(iso,{})
    power=supply.get('electric_USD_MWh')
    gas=supply.get('gas_USD_GJ_HHV')
    place=iso
    if iso=='USA':
        place,power,mcfgas,btu={'phoenix':('AZ',80.50,4.41,1.024),'seattle':('WA',70.,13.79,1.096),
                'miami':('FL',89.1,6.58,1.024),'houston':('TX',63.5,3.42,1.016)}[key]
        gas=mcfgas/(btu*1.05505585262)
    if key=='edmonton':
        power=2464331.41/30600/1.3973
        gas=None
        place='Edmonton'
    grid=float(mix['td_proxy_kgco2e_mwh'] or mix['common5_kgco2e_mwh'])
    return dict(market_country=iso,price_area=place,signal=supply.get('evidence','missing'),
                e_period=supply.get('electric_period',''),gas_period=supply.get('gas_period','') if gas else '',
                tariff=float(power) if power else None,gas=float(gas)/.85 if gas else None,
                grid=grid,grid_year=mix['year'],grid_flags=mix['flags'],
                generation=float(mix['generation_kgco2e_mwh']))
def floors():
    for site,w in sorted(WINDOW.items()):
        key=idtag(site);q=environment(key['station'])
        d=dict(**key,**q)
        for suffix,col in [('easy','min_MWh_95_lim'),('delivery','min_MWh_995_at745')]:
            power=q['tariff'];gas=q['gas'];c=float(w['T_min']);work=float(w[col])
            phi=1.-(273.15+c)/393.15
            e=power*work if power else None
            h=gas*3.6*work/phi if gas else None
            d.update({suffix+'_'+k:v for k,v in dict(e_min=e,h_min=h,
                mix_min=min(e,h) if e and h else None,e_limit=5/work,
                h_limit_per_GJ=5*phi/(3.6*work)).items()})
        yield d
def convert(i,row):
    f={k:float(v) for k,v in row.items() if v and k not in ('site','model')}
    model=row['model'];site=row['site']
    wall=model in ('wall','dense')
    ref=TEMPLATES['218' if wall else model]
    rec=f['credit']/f['feed'] if f['feed']>0 else 0.
    status=('fault' if f['fault'] else 'no gas' if f['credit']<=0 else
            'rejected' if f['reject'] or f['worst_dry']<.995 else 'recovery' if rec<.745 else 'pass')
    kg=MW*f['credit']
    z=dict(id=i,**idtag(site),arm=model,status=status,fault=int(f['fault']),clock=f['last_h'],
        cycles=int(f['n']),rejected=int(f['reject']),purity=f['worst_dry'],recovery=rec,
        exposure=f['exposure'],balance=f['residual'],energy_error=f.get('max_energy_gap'),
        annual_kg_kg=kg if not f['fault'] else None,kg_kg_finished=kg*.85*.995 if status=='pass' else None)
    if status!='pass':return z,None
    assert abs(f['residual'])<=1e-4 and f['last_h']<=8760 and f['max_energy_gap']<=.001
    assert (f['rate']==.003 or row.get('same_chemistry')==1) and (f['type']<0)==ref['ref']
    kwh=1./(3.6*kg)
    r=dict(id=i,site=site,arm=model,ref=ref['ref'],rate=f['rate'],cycles=f['n'],
          eligible_kg_kg=kg,hours_air=f['exposure'],air_m3_t=1000*f['volume']/kg,
          water_kg_t=f['W']*.01801528*1000/kg,heater_peak_W_10g=f['peak_W'],
          vac_peak_L_min_10g=f['peak_Lmin'],inlet_high_kPa=ref['inlet_high_kPa'],
          panel_kg_m2=ref['panel_kg_m2'],fan_original=f['fan']*kwh,ideal_vac=f['vacuum']*kwh,
          ideal_dense=DENSE*f['delivered']/f['credit'],
          track_kWh=(f['track06']+f['gap_heat']+f['cold_duty'])*kwh,
          heat_GJ=sum(f[x] for x in ('warm','hold','gap_heat','cold_duty'))/(1000*kg))
    if wall:
        x=panel(218,g=.00025,density=550 if model=='dense' else 220)
        r.update(panel_kg_m2=ref['panel_kg_m2']*1.05/x['face_factor'],
                slit_area_per_kg=x['area_m2_kg'],slit_volume_per_kg=x['face_factor']/x['slit_density'],rack_fill=.65)
    z.update(per_cycle=f['credit']/f['n'],heat=r['heat_GJ'],water=r['water_kg_t'],volume=r['air_m3_t'])
    return z,r
def price(r,a,region,source):
    site=r['site']
    tag=idtag(site)
    q=environment(tag['station'])
    if region=='regional':
        if not q['tariff'] or (source=='gas' and not q['gas']):return
        MARKET=(q['tariff'],q['gas'] or 0.,q['grid'])
    elif region=='common':
        # Price transfer only. Use the same lifecycle intensity to isolate climate.
        MARKET=(*MARKETS['US'][:2],float(GRID['USA']['td_proxy_kgco2e_mwh']))
    else:raise ValueError(region)
    MARKETS[region]=MARKET
    season=8760./float(WINDOW[site]['hours'])
    # Keep all eligible hours. Weather concentration can require extra capacity.
    a=replace(a,headroom=max(season,a.headroom),load_factor=min(a.load_factor,a.availability/season))
    y,d,k,c=one(r,a,region,source)
    e,h,g=MARKET
    u=d['kWh'];v=d['gas_heat_GJ']
    grid=u*g/1000.
    # Grid already includes upstream emissions. Keep a separate fuel allowance.
    other=a.embodied_kg_t+a.media_kg_kg*d['kg_used_t']+10.+1.2*v*59.2268534171
    net=.995-(grid+other)*.001
    y0=y['at_gate'];stored=y['stored']
    limit=(995.-other)*1000/u
    assert abs(net-(limit-g)*u*1.e-6)<1.e-9
    # Working stock includes annual energy in startup. Only that term co-varies with the tariff.
    coefficient=1+1.093*crf(a.wacc,a.years)/(12*a.availability)
    independent=y0-coefficient*y['subtotal_utility']
    return dict(**tag,id=r['id'],arm=r['arm'],market=region,case=a.case,source=source,
        gate=y0,stored=stored,net=net,net_cost=stored/net if net>0 else None,
        electricity_USD_MWh=e,gas_USD_GJ_delivered=h if v else None,grid_kg_MWh=g,
        gate_no_utility_charge=independent,utility_factor=coefficient,energy=y['subtotal_utility'],
        energy_before_dense=y['before_final_compression_operating'],
        power=y['power'],heat=y['heat'],kWh=u,gas_GJ=v,other_kg=other,
        grid_ceiling=limit,max_USD_MWh_at5=(5.-independent-coefficient*v*h)*1000/(coefficient*u),
        total_plant_MUSD=y['plant_USD_million'],capital=y['capital'],fixed=y['fixed'],
        maintenance_parts=y['maintenance_parts'],makeup_m3=d['makeup_m3'],water=y['water'],
        filters_chemicals=y['filters_chemicals'],replacements=y['replacements'],
        monitoring=y['monitoring'],retirement=y['retirement'],t_y=TARGET,installed_kg=d['installed_kg'],
        life_y=d['interval_years'],kWh_fan=d['fan']/a.grid_eff,kWh_vac=d['vacuum']/a.grid_eff,
        kWh_heat=d['heating']/a.grid_eff,kWh_dense=d['dense']/a.grid_eff,
        headroom=a.headroom,air_fraction=d['air_concurrency'],utility_MW=d['utility_MW'],
        delivered_kg_kg=TARGET*1000/d['active_kg'],media_price=y['media_price'])
def study(rows):
    hist=[];cost=[]
    for i,d in enumerate(rows):
        m,r=convert(i,d)
        hist.append(m)
        if r is None:continue
        for region in ['common','regional']:
            for a in ([BASE] if region=='common' else [BASE,LEAN,STRESS]):
                for source in ['hp','gas']:
                    y=price(r,a,region,source)
                    if y:cost.append(y)
    return hist,cost
def choice(hist,cost):
    """Weather transfer only. Select train, energy source once per station, retaining holdout failures."""
    for case in ('engineering','cost_down'):
        for station in sorted(SITES):
            records=[x for x in cost if x['station']==station and x['market']=='regional'
                     and x['case']==case and x['qualify']]
            for objective in ('gate','net_cost'):
                def pick(year):
                    return min((v for v in records if v['year']==year and v[objective] is not None),
                               key=lambda v:(v[objective],v['arm'],v['source']),default=None)
                a=pick(2023);oracle=pick(2025)
                row=dict(station=station,new=int(station in NEW),case=case,objective=objective,
                        best_2025=oracle[objective] if oracle else None,
                        hindsight_arm=oracle['arm'] if oracle else None,
                        hindsight_heat=oracle['source'] if oracle else None)
                if not a:
                    yield dict(**row,status='no 2023 design')
                    continue
                q=next(x for x in hist if x['station']==station and x['year']==2025 and x['arm']==a['arm'])
                policy=next((x for x in records if x['year']==2025 and
                         (x['arm'],x['source'])==(a['arm'],a['source'])),None)
                row.update(arm=a['arm'],source=a['source'],train=a[objective])
                if not policy:
                    yield dict(**row,status=q['status'] if q['status']!='pass' else 'finished recovery')
                    continue
                y=policy[objective]
                row.update(status='ok' if y is not None else 'no net removal',test=y,
                      net_at_test=policy['net'],test_gate=policy['gate'],
                      regret_pct=100*(y/oracle[objective]-1) if y is not None else None)
                yield row
def output(data):
    assert len(data)==336 and len({(s['model'],s['site']) for s in data})==336
    h,c=study(data)
    for z in h:
        z['qualified_engineering']=int(z['status']=='pass' and z['recovery']*BASE.net_product>=.745)
    for y in c:
        a=next(a for a in (BASE,LEAN,STRESS) if a.case==y['case'])
        q=h[y['id']]
        assert q['site']==y['site'] and q['arm']==y['arm']
        y['finished']=q['recovery']*a.net_product
        y['qualify']=int(y['finished']>=.745)
    save('floors.csv',floors())
    save('quality.csv',h)
    save('prices.csv',c)
    save('choice.csv',choice(h,c))
if __name__=='__main__':output(read(HERE/'dynamic.csv'))
