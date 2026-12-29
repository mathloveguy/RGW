"""An exploratory high-temperature cassette. Single outlet, one solar face per air face."""
from math import exp, log
from itertools import accumulate
from common import B, CAPTURE, FINANCE, K, MC, R, T, TARIFFS, write
from humidity import FULL, LIFE, MEDIUM, P0
from solar import RESPONSES, SIGMA
from weather import annual, YEARS

N = 4.
CAP = 3.
COLD = 2.361344975
START = .95*COLD
P50 = P0 * ((CAP-COLD)/COLD)**(1/N)
DH = T*(223. - R*log(P50/1.e5)) / 1000
MASS = .476 * RESPONSES['218'][3]
VOID = 1/476 - 1/1123.1
VELO = .09422767987

# Recovered sensible fraction, net water equivalent, fan Pa, compressor efficiency.
CASES = {'plain': (0., MEDIUM['218'], 5., .8),
         'improved': (.8, .2, 2., .8),
         'reversible gas': (.8, .2, 0., 1.)}

def sunlight(sample, hot):
    def useful(d):
        ta = 273.15 + float(d['T_C'])
        loss = .1*SIGMA*(hot**4 - ta**4) + 2*(hot-ta)
        return max(0., .9*float(d['GHI_Wh_m2']) - loss) * 3.6
    # Cumulative heat per m2 kJ, hottest opportunity first.
    return [0.] + list(accumulate(sorted(map(useful, sample), reverse=True)))

def turns(prefix, kJ, cold_hours):
    # Piecewise linear relaxation: no timing constraint but total hot + cold <= year.
    # Given t regeneration hours, maximize collection by taking the best t slots first.
    total = len(prefix)-1
    lo, hi = 0, total
    while hi-lo > 1:
        mid = (lo+hi)//2
        if prefix[mid]/kJ < (total-mid)/cold_hours:
            lo = mid
        else:
            hi = mid
    v = prefix[lo]/kJ
    slope = (prefix[hi]-prefix[lo])/kJ
    frac = (total-lo - cold_hours*v)/(1+cold_hours*slope)
    assert -1.e-8 <= frac <= 1+1.e-8
    return v + slope*frac

def run(site, case, e, hot, pref):
    recovery, water, dp, eta = CASES[case]
    # 1 kPa of residual air at 25 C before heating. Ideal pore pumpdown with 50% efficiency.
    p_air = 1000.
    s = p_air/1.e5
    evac = 1.e5 * VOID * (1-s+s*log(s)) / .5
    fan = dp * R*T/(P0*CAPTURE*.65)
    heatcap = 1.4 + 2.4/MASS
    results = []
    for step in range(1, 200):
        q = START*step/200
        cut = P50 * (q/(CAP-q))**(1/N) * exp(DH*1000/R*(1/T-1/hot))
        u = log(cut/P0)
        if not (0 < u < FULL):
            continue
        holdup = cut*VOID/(R*hot)
        y = START-q-holdup
        if y <= 0:
            continue
        air = VOID*p_air/(R*T)
        purity = y/(y+air)
        if purity < .995:
            continue
        heat = DH*(START-q) + water * 45 + (1-recovery)*heatcap*(hot-T)
        air_h = MASS*y*R*T/(P0*CAPTURE*VELO*3600)
        loading_h = 9.452968174/60 * log(1+y/(COLD-START))/log(2)
        n = turns(pref, heat*MASS, max(air_h, loading_h))
        if n <= 0:
            continue
        m = n * MASS * y * MC
        fill = max(1/YEARS, n/LIFE) * .30 * MASS
        comp = K*(FULL-u)/eta
        purging = evac/(3600*MC*y)
        aux = (purging+fan/(3600*MC))*e/1000
        c = comp*e/1000 + aux + 1000*fill/m
        cash = m*(B-c)/1000
        results.append(dict(site=site, case=case, USD_MWh=e, hot_C=hot-273.15,
                            heat_kJ_mol=DH, half_Pa=P50, fraction_remaining=step/200,
                            release_CO2_kPa=cut/1000, hold_mol_kg=holdup, Y_mol_kg=y,
                            dry_purity_if_all_air_exits=purity, air_h=air_h, kinetic_h=loading_h,
                            turns_y=n, kg_m2_y=m, kWh_heat_t=heat/(3.6*MC*y),
                            comp_kWh_t=comp, initial_vac_kWh_t=purging,
                            fan_kWh_t=fan/(3600*MC), power_USD_t=comp*e/1000+aux,
                            media_USD_t=1000*fill/m, subtotal_USD_t=c, residual_USD_m2_y=cash,
                            residual_equipment_USD_m2=cash/(FINANCE+.02)))
    assert results
    return results

def life_test(d):
    """Hold the selected stroke fixed, then test service life and ownership separately."""
    n, y = d['turns_y'], d['Y_mol_kg']
    for capex in (0., 5., 24.):
        left = B-d['power_USD_t'] - 1000*capex*(FINANCE+.02)/d['kg_m2_y']
        tonnes = MC*y/1000
        need = .30/(tonnes*left) if left>0 else None
        yield dict(site=d['site'], case=d['case'], USD_MWh=d['USD_MWh'], hot_C=d['hot_C'],
                   structure_USD_m2=capex, annual_cycles=n, residue_before_media_USD_t=left,
                   min_paid_cycles_at_30c=need,
                   possible_before_calendar=int(need is not None and need<=YEARS*n),
                   maximum_price_5y_25k=max(0.,left)*tonnes*min(YEARS*n,LIFE),
                   subtotal_30c_1000_cycles=B-left+.30/(tonnes*min(YEARS*n,1000)))

if __name__ == '__main__':
    vals, comparisons = [], []
    for site, sample in annual():
        for h in (95., 125., 135., 145., 155., 165., 175.):
            t = h+273.15
            curve = sunlight(sample, t)
            for case in CASES:
                for tariff in TARIFFS:
                    options = run(site, case, tariff, t, curve)
                    vals.append(max(options, key=lambda d:d['residual_USD_m2_y']))
                    for structure in (0., 5., 24.):
                        def priced(d):
                            return d['subtotal_USD_t'] + structure*(FINANCE+.02)*1000/d['kg_m2_y']
                        d = min(options, key=priced)
                        comparisons.append(dict(site=site, case=case, USD_MWh=tariff, hot_C=h,
                                                structure_USD_m2=structure, min_USD_t=priced(d),
                                                cut_kPa=d['release_CO2_kPa'], kg_m2_y=d['kg_m2_y'],
                                                power_USD_t=d['power_USD_t'], medium_USD_t=d['media_USD_t'],
                                                structure_USD_t=priced(d)-d['subtotal_USD_t']))
    write('cassette.csv', vals)
    write('structure.csv', comparisons)
    write('calendar.csv', (row for d in vals for row in life_test(d)))
