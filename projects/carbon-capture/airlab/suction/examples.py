"""Create the CSV screens in this directory with Python 3, using only the standard library."""
import csv
from pathlib import Path
from math import log, ceil
from pumps import (R, ATM, MC, MODELS, TPC_FACTOR, NETL2025, ASK_FACTOR,
                   bank, size_train, curve, psat)

ROOT = Path(__file__).resolve().parent
P = [.5, 1.5, 3., 4.5, 6., 9., 12., 18., 24., 40., 48., 60., 75.]
TPC_PER_Q = .375 * NETL2025 / 5.919256995


def read(path):
    with (ROOT.parent / path).open() as f:
        return list(csv.DictReader(f))


def save(path, seq):
    rows = list(seq)
    with (ROOT / path).open('w', newline='') as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:format(v,'.9g') if type(v)==float else v for k,v in row.items()})


def feasible_models(p):
    return [x for x, (_, _, pts) in MODELS.items() if pts[0][0] <= p <= pts[-1][0]]


def unit_rates():
    for p in P:
        for tech in feasible_models(p):
            u = bank(p, 1., tech=tech)
            k = u['mean_kW']
            price = MODELS[tech][0] * ASK_FACTOR
            per_q = price / u['allowed_m3_s']
            yield dict(tech=tech, p_kPa=p, unit_m3_h=u['rated_m3_h'],
                       unit_capacity_m3_s=u['allowed_m3_s'], unit_kW=u['unit_kW'],
                       kW_per_m3_s=k, fixed_gas_iso_over_kW=p*log(ATM/p)/k,
                       purchased_USD_per_m3_s=per_q, installed_USD_per_m3_s=per_q*TPC_FACTOR,
                       ratio_to_cost_down_volume=per_q*TPC_FACTOR/TPC_PER_Q,
                       utility_m3_h_per_m3_s=u['utility_water_m3_h'])


def examples():
    for p in (.5, 1.5, 3., 4.5, 6., 12., 24., 60.):
        for t in (5., 15., 25.):
            for rate in (10., 100000.*1000/(8760*.90)):
                for tech in feasible_models(p):
                    yield size_train(rate, .5*rate, p, t, tech, inlet_c=25.,
                                     headroom=1.2, spare=.03)


def plant(lean):
    # Grant all release at the high header. Input purity bounds the worst accepted receiver lot.
    hist = {x['id']:x for x in read('plant/histories.csv')}
    prices = [x for x in read('plant/prices.csv') if x['market']=='US'
              and x['case']=='cost_down' and x['heat_source']=='hp']
    rate = 100000./(8760*lean['availability'])
    gross = rate / lean['net_product']
    for arm in ('single', 'split', '7269', '218'):
        row = min((x for x in prices if x['arm']==arm), key=lambda x:float(x['at_gate']))
        x = hist[row['id']]
        p = float(x['inlet_high_kPa'])
        netl_flow = gross*1000/MC*R*298.15/p/3600
        netl_kW = gross*float(x['ideal_vac'])/lean['vacuum_eff']*lean['headroom']
        budget = NETL2025 * max(netl_flow/5.919256995, netl_kW/385.)*lean['vacuum_cost']*lean['levy']
        for tech in feasible_models(p):
            u = size_train(gross*1000, gross*float(x['water_kg_t']), p, 25., tech,
                           dry_y=float(x['purity']), headroom=lean['headroom'], spare=lean['spare'])
            yield dict(arm=arm, id=x['id'], site=x['site'], plant_dry_m3_s=netl_flow,
                       plant_design_kW=netl_kW, plant_budget_MUSD=budget/1e6,
                       installed_over_budget=u['installed_USD']/budget,
                       power_over_plant=u['mean_kW']*lean['headroom']/netl_kW, **u)


def lift(lean):
    rows = {(x['model'], x['policy']):x for x in read('lift/blocks.csv')}
    chosen = {(x['model'], x['policy']) for x in read('lift/picks.csv')}
    for r in read('lift/challenge.csv'):
        k = r['model'], r['policy']
        if (r['case']!='cost_down' or r['source']!='hp' or r['status']!='pass'
                or (k not in chosen and k[1]!='old')):
            continue
        x = {n:float(v) for n,v in rows[k].items() if n not in ('policy','model','site')}
        assert x['reject']==0 and float(r['rejected'])==0
        # Divide collected wet volume only. Cold purge does not reach the product.
        scale = float(r['mean_suction']) / (x['wet_m3'] + x['cold_volume'])
        q = scale*x['wet_m3']
        c = scale*x['C'] / 1000  # kmol/s CO2 before product losses
        low, high = x['low'], x['high']
        hv = R/1000*298.15*x['at_high']/high * scale
        lv = R/1000*298.15*(x['C']-x['at_high'])/low * scale
        assert hv>0 and lv>0 and hv+lv <= q + 1.e-6
        # Allocate all volume beyond dry 25 C minima to each side in turn.
        # Each bank runs at the same peak/average ratio as the full vacuum train.
        peak = float(r['design_m3_s']) / float(r['mean_suction'])
        budget = 1e6*float(r['vacuum_M'])
        rate = 100000./(8760*lean['availability'])
        for tech in feasible_models(low):
            for label, hi in [('min_high', hv), ('max_high', q-lv)]:
                parts = [bank(p, v, v*peak, tech, lean['spare'])
                         for p, v in [(high,hi), (low, q-hi)]]
                def total(key):
                    return sum(a[key] for a in parts)
                # The 99.5% margin even for otherwise pure dry CO2.
                allowable = c*(1/.995-1)*R*273.15/ATM * 60000/total('online_n')
                cost = total('installed_USD')
                electricity = total('mean_kW') / (rate*lean['grid_eff'])
                money = carrying(cost, electricity * 85.1/1000, lean)
                base_e = float(r['vacuum_kWh_t'])
                base = carrying(budget, base_e * 85.1/1000, lean)
                diff = carrying(0., (electricity-base_e)/1000, lean)
                crossover = carrying(budget-cost, 0., lean) / diff if diff else None
                min_tau = (q/max(a['allowed_m3_s'] for a in parts))
                purity_best = 1/(1 + 22*min_tau/(c*60000*R*273.15/ATM))
                yield dict(model=k[0], policy=k[1], tech=tech, assignment=label,
                           low_kPa=low, high_kPa=high, mean_high_m3_s=hi, mean_low_m3_s=q-hi,
                           omitted_cold_m3_s=scale*x['cold_volume'], design_ratio=peak,
                           online_n=total('online_n'), installed_n=total('installed_n'),
                           purchase_MUSD=total('purchased_USD')/1.e6, installed_MUSD=cost/1.e6,
                           lift_budget_MUSD=budget/1.e6, installed_over_budget=cost/budget,
                           grid_kWh_t=electricity, lift_vac_grid_kWh_t=float(r['vacuum_kWh_t']),
                           pump_account_USD_t=money, lift_vac_account_USD_t=base,
                           delta_USD_t=money-base, crossover_USD_MWh=crossover,
                           utility_m3_h=total('utility_water_m3_h'),
                           dry_best_if_seal_mixes_any_split=(purity_best if tech=='DV800' else None),
                           allowable_slm_995_if_feed_pure=allowable,
                           dry_ceiling_if_seal_mixes=(1/(1+22*(1/.995-1)/allowable)
                                                     if tech=='DV800' else None))


def carrying(cost, electricity_usd_t, a):
    """Partial cost using only the linear vacuum terms in costbase/accounts.py."""
    crf = a['wacc']/(1-(1+a['wacc'])**-a['years'])
    t = cost / 100000.
    annual = (.0076*1.25 + .02 + .0114 + .10/a['years'])*t + electricity_usd_t
    stock = (.0114*t + electricity_usd_t)/(12*a['availability'])
    overnight = (1+.5*.0076*1.25+.02+.005+.15+.027)*t + stock
    return annual + overnight*1.093*crf


def precooling():
    # Staged condenser. Remove the 25 C condensate first, then chill the remainder.
    for p in (1.5, 3., 4.5, 6., 12., 24., 60.):
        warm, cold = [size_train(1000., 500., p, t, inlet_c=25.) for t in (25., 5.)]
        mass = cold['condensed_kg_h'] - warm['condensed_kg_h']
        benefit = warm['pump_kWh_t'] - cold['pump_kWh_t']
        latent = mass*2489./3600.
        yield dict(p_kPa=p, m3_s_25C=warm['mean_m3_s'], m3_s_5C=cold['mean_m3_s'],
                   extra_condensed_kg_t=mass, extra_latent_kWh_th_t=latent,
                   DV800_kWh_saved_t=benefit, COP_parity_latent=latent/benefit if benefit>0 else None)


def roots():
    # Dry isothermal illustration. DOL and sensitivity ceilings, no interstage sink.
    for p in (.5, 1.5, 3., 4.5, 6., 12.):
        for name, dp, nominal, usd in [('WH2500', 7.5, 2200., 54564.),
                                        ('WH2500_FC_proxy', 5.5, 2200., 54564.),
                                        ('WH7000', 2., 5400., 62037.),
                                        ('WH7000_upside', 2.5, 5400., 62037.)]:
            optimistic = min(nominal, 800*(p+dp)/p)
            on_curve = min(nominal, curve(p+dp)[0]*(p+dp)/p)
            threshold = curve(p)[0]*(52304.+usd)/52304.
            yield dict(booster=name, p_kPa=p, delta_kPa=dp, pair_peak_m3_h=nominal,
                       pair_optimistic_m3_h=optimistic, purchase_parity_m3_h=threshold,
                       pair_to_single_USD_per_flow=threshold/optimistic,
                       pair_curve_m3_h=on_curve, pair_to_single_curve_basis=threshold/on_curve)


if __name__=='__main__':
    lean = next(x for x in read('plant/assumptions.csv') if x['case']=='cost_down')
    lean = {k:float(v) for k,v in lean.items() if k not in ('case','scenario')}
    assert abs(psat(25.)-3.17)<.01
    assert abs(lean['vacuum_cost']*lean['levy']-.375)<1.e-9
    save('rates.csv', unit_rates())
    save('netl_flow.csv', [bank(40., 5.919256995, tech=t) for t in MODELS])
    save('continuous.csv', examples())
    save('plant_check.csv', plant(lean))
    save('precooling.csv', precooling())
    save('lift_check.csv', lift(lean))
    save('roots.csv', roots())
