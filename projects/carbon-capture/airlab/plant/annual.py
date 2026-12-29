"""Transfer operating histories onto declared equipment and financing assumptions."""
from inputs import *
def service(r,a,price):
    I=TARGET*1000/(a.availability*r['eligible_kg_kg']*a.net_product)
    M=I*(1+a.spare)
    life=min(a.shelf_y,a.cycle_life/(r['cycles']*a.availability))
    k=math.ceil(a.years/life-1e-9)
    intervals=range(1,k)
    annuity=crf(a.wacc,a.years)
    nxt=sum((1+a.wacc)**(-j*life) for j in intervals)*annuity
    retired=nxt+annuity*(1+a.wacc)**(-a.years)
    return dict(active_kg=I,installed_kg=M,interval_years=life,fills=k,
        kg_used_t=M*k/(a.years*TARGET),initial=M*price,replace=nxt*M*price,
        waste=retired*M*.60,service=nxt*M*1.25)
def demand(r,a,heat,market):
    electricity,gas,grid=MARKETS[market]
    rate=TARGET/(8760*a.availability)
    E=1./a.net_product
    Q=(r['heat_GJ']+a.heat_extra)*E/a.heat_delivery
    fan=(r['fan_original']*.7/a.fan_eff+r['air_m3_t']*a.extra_Pa/(3.6e6*a.fan_eff))*E
    vac=r['ideal_vac']*E/a.vacuum_eff
    press=r['ideal_dense']*E/a.compression_eff
    # Auxiliary fixed loads are per tonne delivered. Cooling includes a full heat dump
    # and compressor rejection. No water, heat or condensate credits.
    rejected=Q+.0036*(vac+press)-r.get('ring_refrigerated_GJ',0.)
    assert rejected>=0.
    cold=a.cooling_kWh_GJ*rejected
    water=rejected*a.cooling_m3_GJ+.15
    if heat=='hp':
        electric_heat=min(Q/.0036,(r['track_kWh']*a.hp_ratio+a.heat_extra/.0036)*E/a.heat_delivery)
        gas_heat=0.
    elif heat=='gas':
        electric_heat=.002*Q/.0036
        gas_heat=Q
    else:raise ValueError(heat)
    auxiliary=12.+.025*(fan+vac+press+electric_heat)+r.get('ring_kWh',0.)+r.get('gate_motion_kWh',0.)
    kwh=(fan+vac+press+a.drying_kWh+electric_heat+cold+auxiliary)/a.grid_eff
    MWe=kwh*TARGET/(8760*a.load_factor)/1000
    # Conservatively carry the demand component even if the power bill is normalized
    # to a smaller nameplate load. Preserve the observed energy-period mix.
    if market=='Daejeon':electricity+=KDEMAND*(.90/a.load_factor-1)
    air_avg=r['air_m3_t']*E*rate/3600
    air_max=air_avg*8760/r['hours_air']
    air=(air_max if r.get('full_intake') else min(air_max,a.headroom*air_avg))*(1+a.spare)
    qdesign=Q/.0036*rate*a.headroom
    return dict(fan=fan,vacuum=vac,dense=press,dryer=a.drying_kWh,aux=auxiliary,
        heating=electric_heat,cooling=cold,kWh=kwh,heat_input_GJ=Q,gas_heat_GJ=gas_heat,
        rejected_GJ=rejected,makeup_m3=water,condensate_m3=r['water_kg_t']*E/1000,
        air_avg=air_avg,air_max=air_max,air_design=air,utility_MW=MWe,
        hot_kW=qdesign,cold_kW=rejected/.0036*rate*a.headroom,
        fan_kW=fan*rate*air/air_avg,vacuum_kW=vac*rate*a.headroom,
        dense_kW=press*rate*a.headroom,e_price=electricity,gas_price=gas,
        power_USD_t=kwh*electricity/1000,heat_USD_t=gas_heat*gas,
        operation_kgCO2e=kwh*grid/1000+gas_heat*59.2268534171)
def equipment(r,a,m,d,heat):
    equip={}
    I=m['installed_kg'];face=I/r['panel_kg_m2']
    tube=I/476/.002
    # Same nominal outer depth as the reference but multiple thin beds folded in parallel.
    # tray_fill is total packed volume per shell envelope volume.
    envelope=(I/476*1.05)/a.tray_fill
    # The optional wall overlay includes its explicit slit and plate volume.
    if 'slit_area_per_kg' in r:
        tube=I*r['slit_area_per_kg']
        envelope=I*r['slit_volume_per_kg']/r['rack_fill']
    ref_vol=1125.7079194
    design_v=d['air_design']/8100.4074074
    U=a.availability
    cap=d['hot_kW']
    equip['vessel']=ACC['15.1']*(envelope/ref_vol)*a.contact
    equip['plates']=tube*a.tube_USD_m2
    equip['air_headers']=ACC['15.4']*design_v*a.manifold
    equip['filter']=d['air_design']*a.filter_USD_air
    equip['fan']=ACC['15.5']*(max(.25*design_v,d['fan_kW']/17560))*a.fan_cost
    equip['collection']=ACC['15.6']*max(1.,envelope/ref_vol)
    equip['gas_buffer']=ACC['15.10']*(.85/U)
    # Compare a power scaling and an inlet-volume screen at the highest suction pressure.
    mol_s=TARGET*1e3/MW/(U*8760*3600*a.net_product)
    min_suction=mol_s*8.314462618*298.15/(1000*r['inlet_high_kPa'])
    vac_multiple=max(d['vacuum_kW']/385,min_suction/5.919256995)
    equip['vacuum']=ACC['15.12']*a.vacuum_cost*vac_multiple
    equip['product_dryer']=ACC['15.11']*(.85/U)
    equip['compression']=(ACC['15.2']+ACC['15.3'])*d['dense_kW']/1545
    equip['heat_headers']=ACC['15.7']*cap/27770
    equip['heat_supply']=cap*(a.pump_USD_kW if heat=='hp' else ACC['15.9']/27770)
    equip['water']=ACC['3']*(d['cold_kW']/42500)**.65
    equip['cooling']=ACC['9']*d['cold_kW']/42500
    equip['electricity']=ACC['11']*(d['utility_MW']*1000/47810)**.7
    equip['automation']=(ACC['12']+ACC['15.8'])*max(1.,envelope/ref_vol)**.5
    equip['handling']=(ACC['1']+ACC['2']+ACC['10'])*(I/432770.66585)**.65
    area=max(1.,envelope/ref_vol,design_v)
    equip['site_and_buildings']=(ACC['13']+ACC['14'])*area**.65
    for key in equip:equip[key]*=a.levy
    if 'installed_headers' in r:equip['air_headers']=r['installed_headers']
    if 'ring_skid' in r:
        equip['vacuum']=r['ring_skid']
        equip['ring_refrigerator']=r['ring_thermal_cost']
    plan=dict(face_m2=face,plate_m2=tube,shell_m3=envelope,
        native_plate_m2_cost=a.tube_USD_m2,
        vessel_one_layer_USD=face*5385.5755436,
        minimum_dry_suction_m3_s=min_suction,vac_multiple=vac_multiple,
        peak_if_all_pump_m3_s=r['vac_peak_L_min_10g']*m['active_kg']/600,
        peak_if_all_heat_kW=r['heater_peak_W_10g']*m['active_kg']/10,
        land=164868.*area,air_concurrency=d['air_design']/((1+a.spare)*d['air_max']))
    return equip,plan
def one(r,a,market,heat,price=None,route=100):
    if price is None:price=a.media_USD if r['ref'] else FACT[a.scenario,'E']
    m=service(r,a,price);d=demand(r,a,heat,market)
    equip,plan=equipment(r,a,m,d,heat)
    tpc=sum(equip.values())
    annual_energy=TARGET*(d['power_USD_t']+d['heat_USD_t'])
    filters=equip['filter']*.18
    water=TARGET*(d['makeup_m3']*1.8+(d['condensate_m3']+d['makeup_m3']*.25)*a.effluent)
    water+=TARGET*r.get('ring_water_cost',0.)
    chem=TARGET*(2.12+.14*d['makeup_m3'])+filters
    extra=m['service']+TARGET*a.extra_monitoring
    stock=(price*m['installed_kg']/m['interval_years']+chem)/6
    c=charge(tpc,a.post,41*a.labor_multiplier,water,chem,annual_energy,m['replace'],m['waste'],
         plan['land'],m['initial'],stock,a.availability,TARGET,fcr=crf(a.wacc,a.years),
         t_and_s=TS[route],additional_annual=extra,closure_fund=.10*tpc/a.years,
         calendar_consumables=m['replace']+m['waste'])
    gate=c['gate_per_t']
    # Exposure to components. Each entry below is charged once in the plant account.
    line=dict(capital=c['capital_per_t'],fixed=c['fixed_per_t'],power=d['power_USD_t'],heat=d['heat_USD_t'],
        maintenance_parts=.0114*tpc/TARGET,water=water/TARGET,filters_chemicals=chem/TARGET,
        replacements=(m['replace']+m['waste']+m['service'])/TARGET,
        monitoring=a.extra_monitoring,retirement=c['closure_per_t'])
    assert abs(sum(line.values())-gate)<1e-6
    # Separate carbon screen, without certifying a supply chain or a storage reservoir.
    grid=d['kWh']*MARKETS[market][2]/1000
    fuel=d['gas_heat_GJ']*59.2268534171
    other=a.embodied_kg_t+a.media_kg_kg*m['kg_used_t']+10.+.10*grid+.20*fuel
    net=.995-(grid+fuel+other)/1000.
    before=gate+TS[route]
    key=dict(id=r['id'],site=r['site'],arm=r['arm'],k=r['rate'],case=a.case,market=market,heat_source=heat)
    summary=dict(**key,media_price=price,**line,at_gate=gate,TS_zero_miles=TS[0],TS_100_miles=TS[100],
       stored=before,operation_kgCO2e=d['operation_kgCO2e'],other_kgCO2e=other,net_t=net,
       USD_net_t=before/net if net>0 else None,grid_max_kg_MWh_for_net=(995.-a.embodied_kg_t-
          a.media_kg_kg*m['kg_used_t']-10.-1.2*fuel)*1000/(1.1*d['kWh']),
       plant_USD_million=tpc*1.e-6,
       subtotal_utility=annual_energy/TARGET,
       before_final_compression_operating=annual_energy/TARGET-
         d['dense']/a.grid_eff*d['e_price']/1000)
    return summary,dict(**key,**m,**plan,**d),dict(**key,**equip),dict(**key,**c)
def media_effect(r,a,market,heat):
    z=one(r,a,market,heat,price=0.)[0]
    slope=one(r,a,market,heat,price=1.)[0]['at_gate']-z['at_gate']
    q=dict(id=r['id'],arm=r['arm'],site=r['site'],rate=r['rate'],case=a.case,market=market,
           source=heat,zero_price=z['at_gate'],per_USD_kg=slope,
           mathematical_ceiling_5=(5-z['at_gate'])/slope,
           free_lifetime_medium_with_final_disposal=one(r,replace(a,shelf_y=100.,cycle_life=10**8),market,heat,0.)[0]['at_gate'])
    if r['ref']:q['priced']=z['at_gate']+a.media_USD*slope
    else:
        for name in ['cast','buy_proxy','cast_lean']:
            for pair in 'EPG':q[name+'_'+pair]=z['at_gate']+FACT[name,pair]*slope
    return q
if __name__=='__main__':
    from statistics import median
    hist=list(records())
    save('histories.csv',hist)
    save('assumptions.csv',map(asdict,RUNS))
    data=[];detail=[];capital=[];cash=[];report=[];effect=[]
    for a in RUNS:
        for market in MARKETS:
            for source in ['hp','gas']:
                for arm in ['single','split','7269','218']:
                    batch=[]
                    for r in hist:
                        if r['arm']!=arm:continue
                        quote,d,c,x=one(r,a,market,source)
                        data.append(quote);batch.append(quote)
                        if a==BASE:
                            detail.append(d);capital.append(c);cash.append(x)
                            effect.append(media_effect(r,a,market,source))
                    q=dict(case=a.case,market=market,source=source,arm=arm,n=len(batch),
                           positive=sum(x['net_t']>0 for x in batch))
                    for col in ['at_gate','stored','net_t','USD_net_t','plant_USD_million','subtotal_utility','before_final_compression_operating']:
                        arr=[x[col] for x in batch if x[col] is not None]
                        for f in (min,median,max):q[col+'_'+f.__name__]=f(arr) if arr else None
                    report.append(q)
    save('tally.csv',report)
    save('prices.csv',data)
    save('sizes.csv',detail)
    save('plant.csv',capital)
    save('accounts.csv',cash)
    save('media.csv',effect)
