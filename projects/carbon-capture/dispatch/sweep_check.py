"""Reprice the product membrane on staggered flows. Keeps the front dryer fixed."""
import argparse
import csv
from pathlib import Path
import sys

def test(row, lib, m=3, bits=14, margin=0., timed=False, package=False, config=None, details=None, before_heat=0.):
    import model
    from reproduce import parse
    from tandem import C, INERT
    from burden import MEMBRANE
    from qualified import Z
    x = parse(row)
    from integrated import CASES, evaluate_joint
    if row.get('name'):
        from financed import TRIALS, hardware
        case,supply,rule = TRIALS[row['name']]
    else:
        case,supply = 'shift' if row['case']=='rinse' else row['case'],22.
        rule = CASES[case][1]
    duty = model.Duty(supply=supply,void=float(row['void']),product_ppm=int(row['ppm']))
    model.load(lib)
    from dataclasses import replace
    duty = replace(duty,margin=margin,precool=float(row.get("precool",20.)))
    if row.get('name'):
        duty = hardware(row['name'],x,duty)
    if config is not None:
        duty = config
    ticks = duty.cold_steps or m*80
    state = []
    if not timed:
        y = model.column(x,duty,m,ticks,bits,history=state)
    offset = 0.
    result = {}
    if timed:
        legs = CASES[case][0]
        a,y,alt = evaluate_joint(case,x,duty,m,bits,history=state)
        if package:
            from allocate_heat import solutions
            from assist_heat import reprice
            from financed import calendar
            from plant_cost import choices
            def bill(r):
                return reprice(y,r,2062,250)
            r = min(solutions(x,y,legs,ballast=duty.ballast),key=lambda r:bill(r)['subtotal'])
            alt = bill(r)
            a.update(r)
            if details is not None:
                details.update(flow=y,profile=a)
            screen = (a['physical_slack']>=0 and y['inert_ppm']+duty.product_ppm<=500
                      and y['sweep_max']<y['dry_end_limit'] and r['hot_GJ']<=model.LIMIT
                      and y['net']>=.95 and y['drop_bar']<=1 and y['head_pa']<1000)
            a['pass_screen'] = int(screen)
            def calendar_price(rule):
                return next(choices(x,duty,alt,calendar(rule),[500.]))
            priced = calendar_price(rule)
            a['priced'] = priced['cost']
            gross = r['hot_GJ']+r['gas_GJ']
            overlap = model.HEAT*(max(0.,gross-model.STEAM)-max(0.,r['hot_GJ']-model.STEAM))
            result.update(schedule=rule,legs=legs,water_ppm=duty.product_ppm,
                          void=duty.void,kg=y['kg'],q=y['q'],delivered=y['delivered'],
                          hot_gas=y['hot_gas'],gas_contact_s=y['gas_contact_s'],hot_tau=y['hot_tau'],
                          valve_bar=y['drop_bar'],support_m2=a['support_m2'],gap_um=a['min_gap_um'],
                          installed_UA=y['ua_fixed'],thermal=y['thermal'],life=y['life'],
                          heat_MW=r['hot_GJ']*model.FLOW/3.6,gas_MW=r['gas_GJ']*model.FLOW/3.6,
                          steam_span=r['steam_span'],gas_UA=r['gas_UA'],approach=r['approach'],
                          remaining_s=y['free_s']-r['time_s'],peak_MW=priced['peak_MW'],
                          valve_K=priced['minimum_rise'],chiller=priced['capital_t'],
                          same_heat_charge=overlap,same_heat_direct=int(gross<=model.LIMIT),
                          tower_floor=model.CAPITAL_CW*(alt['rejected_GJ']-.0036*y['pump_kW']/model.FLOW),
                          price_stress=y['reference_prices']-y['subtotal'],
                          hot_duty=r['hot_GJ'],raw_duty=r['gas_GJ'])
            for sch in ('even','weekly','coolest'):
                result[sch+'_USD_t'] = calendar_price(sch)['cost']
        # Recovered heat plus the raw assist and hot trim precede the hot hold.
        # Put any spare idle time after discharge.
        import math
        mass_rate = y['kg']/x.period
        heatup = 1000/x.gamma*((legs/2*a['rec_UA']+3*a['gas_UA'])/mass_rate+
                               1.5*(1+duty.ballast)*math.log1p(a['steam_span']/6.04))
        offset = ((before_heat+heatup)*x.beds/x.period)%1
        # Reprice delivered peak capacity when the feed-per-kg reserve is used.
        increment = (alt['peak_premium']+alt['compression']-
                     model.ELEC*(model.WORK[66]+(model.WORK[65]-model.WORK[66])*alt['drop_bar']))
        extra = (y['delivered']/y['q']-1)*(increment+model.ELEC*model.WORK[66])
        result.update(heatup_s=heatup,phase=offset,proxy_USD_t=a['priced'],
                      peak_adjustment=extra,pass_before_dryer=a['pass_screen'],
                      inert_ppm=alt['inert_ppm'],slack_L_kg=a['physical_slack'])
    co2,w,g,target,*_ = model.prepare(duty.product_ppm,duty.precool)
    out = state[:3*ticks:3]
    loadings = state[3*ticks:]
    a,d = x.cold_slots,x.hot_slots
    slot = x.period/x.beds
    lean = 3*duty.retained/(1+x.drive**(-30))
    cfg = model.layers(x,duty,m)[1]
    def accumulated(t):
        value = 0.
        for l in range(d):
            sent = sum(c[0]*(q-model.unload(q,lean,t+l*slot,y['hot_tau'],c[4]))
                       for c,q in zip(cfg,loadings))
            value += max(0.,sent-y['hot_gas'])
        return value
    from conditioning import product_film
    dryer,liquid,wet = product_film(duty.product_ppm)
    feed = target*(1-liquid)
    steady,steady_lp = dryer(feed,co2-target,w)
    assert abs(feed-steady_lp-C)<1e-8
    # Each interval sees a flow-weighted product pulse and the instantaneous
    # pooled cold sweep. The offset is in units of one stagger interval.
    edges = sorted({(j/ticks-offset)%1 for j in range(ticks)}|{0.,1.,y['gas_contact_s']/slot})
    lost = sold = top = above = max_sweep = 0.
    before = accumulated(0.)
    for s,t in zip(edges,edges[1:]):
        if t-s<1e-12:
            continue
        after = accumulated(t*slot)
        v = feed*(after-before)/((t-s)*y['q'])
        before = after
        mix = sum(out[int((k+((s+t)/2+offset)%1)*ticks/a)] for k in range(a))/a
        water = w+Z*(mix-co2+target)
        max_sweep = max(max_sweep,1.e6*water/(INERT+mix+water))
        area,loss = dryer(v,mix,water)
        top = max(area,top)
        lost += loss*(t-s)
        sold += (v-loss)*(t-s)
        if area>steady:
            above += t-s
    assert abs(y['sweep_max']-max_sweep)<1e-6
    if timed:
        addon = extra+(top-steady)*(200*model.OWN+MEMBRANE)
        result['adjusted_USD_t'] = result['proxy_USD_t']+addon
        if package:
            for sch in ('even','weekly','coolest'):
                result[sch+'_USD_t'] += addon
            result.update(installed_room=(5.84-result['adjusted_USD_t'])/model.OWN,
                          pass_timed=int(result['pass_before_dryer'] and sold/.3075>=.95))
    return dict(**result,steady_m2=steady,peak_m2=top,
                peak_extra_USD_t=(top-steady)*(200*model.OWN+MEMBRANE),
                excess_time_fraction=above,sweep_peak_ppm=max_sweep,
                sweep_limit_ppm=y['dry_end_limit'],steady_CO2_loss=steady_lp,
                varying_CO2_loss=lost,base_net=y['net'],varying_net=sold/.3075)

if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib')
    cli.add_argument('csv')
    cli.add_argument('--dispatch',default=str(Path(__file__).resolve().parent))
    cli.add_argument('--index',type=int,default=0)
    cli.add_argument('--cells',type=int,default=3)
    cli.add_argument('--bits',type=int,default=14)
    cli.add_argument('--timed',action='store_true')
    cli.add_argument('--margin',type=float,default=0.)
    a = cli.parse_args()
    sys.path.insert(0,a.dispatch)
    row = list(csv.DictReader(open(a.csv)))[a.index]
    print(row['case'],row.get('evaluation',''))
    for key,v in test(row,a.lib,a.cells,a.bits,a.margin,a.timed).items():
        print(key,v)
