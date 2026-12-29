"""Joint hourly replay. No scheduling parameters fitted to site outcomes."""
from weather_io import traces, output, B, MC, MW, CAPTURE, X
from fibre import (AREA_MASS, REF_SPEED, POWER, WATER, RATE, STRUCTURE, CUT,
                   events, feasible)
from brine import bank, recharge
from condense import best, cool_hours, credit

def calc(a, **kwargs):
    evt=list(events(a,**kwargs))
    info=dict(slots=len(evt))
    if not evt:
        return info, evt
    def total(k):
        return sum(r[k] for r in evt)
    y=total('released_C')
    tonnes=y*MC/1000
    inlet=total('feed_C')
    recovery=y/inlet
    assert abs(total('capture_C')-y-total('void_C')-evt[-1]['retained_C'])<1.e-8
    head_vapor=sum(r['void_C']*.8*a[r['stop']].ps/CUT for r in evt)
    assert abs(total('charge_water')-total('evaporated_water')-head_vapor-evt[-1]['wet_inventory'])<1.e-8
    wet=sum(r['gross_wet_kWh_t']*r['released_C'] for r in evt)/y
    evac=total('vacuum_J')/(3.6e6*tonnes)
    fan=total('fan_J')/(3.6e6*tonnes)
    water=MW*total('charge_water')/(1000*tonnes)
    power=wet+evac+fan
    head=power*POWER/1000 + water*WATER
    fill=.30/(5*tonnes)
    structure=STRUCTURE*RATE/(AREA_MASS*tonnes)
    info.update(recovered_mol=y, inlet_C_mol=inlet, recovery=recovery,
                purity_min=min(r['purity'] for r in evt), passes_inventory=int(recovery>=CAPTURE),
                feed_m3_t=total('air_m3')/tonnes, max_velocity=max(r['face_m_s'] for r in evt),
                annual_kg_kg=1000*tonnes, annual_kg_m2=1000*tonnes*AREA_MASS,
                water_m3_t=water, energy_kWh_t=power, pumpdown_kWh_t=evac, fan_kWh_t=fan,
                dry_heat_gap_GJ_t=total('extra_heat_kJ')/(1.e6*tonnes),
                hours_bulk_failed=sum(r['extra_heat_kJ']>.001 for r in evt),
                utilities_USD_t=head, fill_USD_t=fill, structure_USD_t=structure,
                component_USD_t=head+fill+structure,
                max_price_at_5_before_water=B*1000/power,
                max_media_5y_USD_kg_with_no_other_cost=B*5*tonnes)
    assert max(r['face_m_s'] for r in evt)<REF_SPEED
    return info,evt

def cooler(a,evt,drop=250.,decay=48.,price=POWER):
    used=net=mass=peak_heat=flow=dx=0.
    active=0
    buffer=[0.]*len(a)
    for i,r in enumerate(evt[:-1]):
        t=r['stop']
        next_event=evt[i+1]
        future=next_event['stop']
        if future-t>8:
            continue
        y=r['released_C']
        available=next_event['charge_water']*MW/y
        trial=credit(a[t],cool_hours(a,t,decay),available,drop,price)
        if not trial:
            continue
        active+=1
        treated=y*trial['usable_fraction']
        used+=treated
        m=treated*trial['coolant_kg_mol']
        mass+=m
        for j in range(max(0,t-12),future):
            buffer[j]+=m
        peak_heat=max(peak_heat,treated*trial['kJ'])
        flow+=trial['mol_condensed']*treated
        net+=trial['net_kWh_t']*y
        dx+=trial['dissolved_fraction']*treated
    y=sum(r['released_C'] for r in evt)
    t=y*MC/1000
    value=net*MC/1000*price/1000
    return dict(drop_Pa=drop, storage_time_h=decay, active=active, treated_share=used/y,
                condensate_kg=flow*MW, coolant_kg=mass, peak_store_L_kg=max(buffer),
                max_duty_kJ_kg=peak_heat,
                redissolution_share=dx/y, saving_kWh_t=net/y,
                saving_USD_t=value/t, max_added_USD_kg=value/RATE,
                max_added_USD_m2=value/RATE*AREA_MASS,
                max_added_USD_L=value/RATE/max(buffer) if mass else None)

def wetted(a,evt,**kwargs):
    active=0
    added=net=evap=treated=0.
    y=sum(r['released_C'] for r in evt)
    for r in evt:
        b=best(a[r['stop']],**kwargs)
        if not b:
            continue
        active+=1
        z=r['released_C']*b['usable_fraction']
        net+=b['net_USD_t']*z
        added+=b['air_mol']*z
        evap+=b['water_m3_t']*z
        treated+=z
    return dict(water_USD_m3=kwargs.get('water',WATER),
                power_USD_MWh=kwargs.get('price',POWER), pad_slots=active,
                share=treated/y, evaporated_m3_t=evap/y, net_USD_t=net/y,
                recovery_incl_pad=y/(added*X+sum(r['feed_C'] for r in evt)))

def replay():
    main, cold, brines, pads, sensitivity=[],[],[],[],[]
    for meta,a in traces():
        res,evt=calc(a)
        q={**meta,'hours_dry_in_band':sum(feasible(h) and h.rh<=.13 for h in a),**res}
        for name,pars in (('base',{}),('dry 4h',dict(n=4)),('dry 16h',dict(n=16)),
                          ('15% dry',dict(dry_rh=.15)),('slow response',dict(approach=.85)),
                          ('higher wet water',dict(wet_scale=1.3))):
            row=res if not pars else calc(a,**pars)[0]
            sensitivity.append(dict(series=meta['series'],test=name,**row))
        if evt:
            t=res['annual_kg_kg']/1000
            for drop,decay in ((250.,48.),(750.,48.),(250.,6.),(0.,48.)):
                b=cooler(a,evt,drop,decay)
                cold.append(dict(series=meta['series'],**b))
                if drop==250. and decay==48.:
                    q['cold_saved_USD_t']=b['saving_USD_t']
                    q['cold_budget_USD_m2']=b['max_added_USD_m2']
            by_hour=[None]*len(a)
            for e in evt:
                by_hour[e['stop']]=e
            avail=[recharge(h) for h in a]
            for cap,dp,val in ((14.,2.,1.),(14.,0.,1.),(70.,2.,1.),(14.,2.,1.96)):
                b=bank(a,by_hour,avail,capacity=cap,fan_dp=dp,value=val)
                recovery=res['recovered_mol']/(res['inlet_C_mol']+b['added_inlet_CO2_mol'])
                brines.append(dict(series=meta['series'],**b,
                                   recovery_incl_charger=recovery,
                                   avoided_water_share=b['water_saved_m3']/(t*res['water_m3_t']),
                                   gain_before_hardware_USD_t=b['net_USD_kg_y']/t))
                if (cap,dp,val)==(14.,2.,1.):
                    q['KCl_water_pct']=100*b['water_saved_m3']/(t*res['water_m3_t'])
                    q['KCl_gain_USD_t']=b['net_USD_kg_y']/t
            for value,power in ((1.,85.10),(.5,85.10),(1.,127.59693)):
                b=wetted(a,evt,price=power,water=value)
                pads.append(dict(series=meta['series'],**b))
                if (value,power)==(1.,85.10):
                    q['pad_gain_USD_t']=b['net_USD_t']
        main.append(q)
    output('fibre.csv',main)
    output('timing.csv',sensitivity)
    output('cooling.csv',cold)
    output('saltbank.csv',brines)
    output('pad.csv',pads)

if __name__=='__main__':
    replay()
