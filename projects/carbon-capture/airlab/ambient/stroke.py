"""Optimize the paid fraction of an isosteric Langmuir pressure swing."""
from math import log1p, expm1
from common import B, CAPTURE, K, MC, R, T, TARIFFS, FINANCE, write
from humidity import FULL, LIFE, P0
from solar import RESPONSES, HOT, OPTICS, integrate
from weather import annual

def gap(f, a):
    """Penalty at the last delivered molecule, in dimensionless log units."""
    return log1p(a*f) - log1p(-f)

def area(f, a):
    """Integral of t*gap'(t) from 0 to f."""
    return -log1p(-f) - log1p(a*f)/a

def pressure(f, a, stepped):
    end = gap(f, a)
    return end - area(f, a)/f if stepped else end

def penalty(f, a, stepped):
    return area(f, a) if stepped else f*f*(1+a)/((1-f)*(1+a*f))

def root(c, b, a, stepped):
    lo, hi = 0., 1.
    for _ in range(44):
        f = .5*(lo + hi)
        if c*penalty(f, a, stepped) >= b:
            hi = f
        else:
            lo = f
    return hi

def limits():
    for name, (dh, cap, half, depth) in RESPONSES.items():
        a = P0 / half
        cold = cap * a/(1+a)
        beta = dh*1000 / R
        for e in TARIFFS:
            c = e*K/1000
            factor = LIFE * MC * cold / 1000
            for m in (.30, 1., 7.64):
                b = m/factor
                for stepped in (True, False):
                    f = root(c, b, a, stepped)
                    spent = pressure(f, a, stepped) + b/(c*f)
                    assert not stepped or abs(spent - gap(f, a)) < 1e-9
                    for hot in (363.15, HOT, 378.15):
                        u = beta*(1/T - 1/hot)
                        media = b/f
                        power = c * (FULL - u + pressure(f, a, stepped))
                        needed = FULL - B/c + spent
                        min_ideal_hot = 1/(1/T - needed/beta) - 273.15 if needed < beta/T else None
                        if needed >= FULL:
                            # Formula neglects pressure work exported in excess of delivery.
                            min_ideal_hot = None
                        room = u - FULL + B/c
                        favg = expm1(room) / (1 + a + expm1(room)) if room > 0 else 0.
                        yield dict(medium=name, USD_MWh=e, price_kg=m, lifetime_cycles=LIFE,
                                   release='pressure ladder' if stepped else 'single outlet',
                                   hot_C=hot-273.15, min_fraction=f, Y_mol_kg=f*cold,
                                   endpoint_log_lift=u-gap(f, a), mean_log_lift=u-pressure(f, a, stepped),
                                   min_power_USD_t=power, media_USD_t=media,
                                   min_both_USD_t=media+power, min_hot_C=min_ideal_hot,
                                   min_kJ_mol_for_5=needed * R / (1/T - 1/hot) / 1000 if needed < FULL else None,
                                   max_price_kg_ladder=c*area(favg, a)*factor)

def annual_budgets(site, trace):
    m = .30
    for d in limits():
        if d['hot_C'] != 95. or d['price_kg'] != m:
            continue
        name = d['medium']
        dh, _, _, depth = RESPONSES[name]
        beta = dh*1000 / R
        c = d['USD_MWh'] * K/1000
        margin = B - d['min_both_USD_t']
        scale = margin + c * beta / HOT
        base = c * beta / scale
        assert 0. < scale and base > T
        for optical in ('black', 'selective'):
            fixed, upper = integrate(trace, optical, base)
            fac = scale * 3.6 * MC / (dh * FINANCE)
            yield dict(site=site, medium=name, USD_MWh=d['USD_MWh'], price_kg=m,
                       release=d['release'], surface=optical, max_margin_at_95C=margin,
                       installed_USD_m2=fac*fixed, chord_USD_m2=fac*upper)

def pressure_loss():
    """Inlet fixed at the 40.935 Pa partial pressure. Friction left after media and delivery."""
    volume = 1000*R*T/(MC*P0*CAPTURE)
    for name, (dh, cap, half, _) in RESPONSES.items():
        a = P0 / half
        cold = cap * a/(1+a)
        u = dh*1000/R * (1/T - 1/HOT)
        b = .30*1000 / (LIFE * MC * cold)
        for e in TARIFFS:
            def optimal(eta):
                c = e*K/(eta*1000)
                f = root(c, b, a, True)
                return c*(FULL - u + gap(f, a))
            for reserve in (0., 1.):
                rem = B - reserve
                lo, hi = 0., 1.
                if optimal(1.) > rem:
                    hi = None
                else:
                    for _ in range(40):
                        mid = (lo+hi)*.5
                        if optimal(mid) > rem:
                            lo = mid
                        else:
                            hi = mid
                for efficiency in (1., .8, .7):
                    cost = optimal(efficiency)
                    dp = max(0.,rem - cost)*1000*3.6e6*.65/(volume*e)
                    yield dict(medium=name, USD_MWh=e, hot_C=95, reserved_USD_t=reserve,
                               min_efficiency=hi, trial_efficiency=efficiency, min_USD_t=cost,
                               volume_m3_t=volume, margin_USD_t=rem - cost, max_fan_Pa=dp)

if __name__ == '__main__':
    write('compression.csv', pressure_loss())
    write('stroke.csv', limits())
    values = []
    for site, sample in annual():
        trace = [(float(d['GHI_Wh_m2']), float(d['T_C']) + 273.15)
                 for d in sample if float(d['GHI_Wh_m2']) > 0]
        values.extend(annual_budgets(site, trace))
    write('stroke_cost.csv', values)
