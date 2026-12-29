"""Purchased thermal work, direct absorbing surface and two Langmuir responses."""
from math import exp
from common import B, FINANCE, G, K, MC, P_ATM, R, T, TARIFFS, gas, write
from humidity import P0, ATM, FULL
from weather import annual

HOT = 368.15
MAX_G = 1400.
SIGMA = 5.670374419e-8
OPTICS = {'lossless': (0., 0.), 'radiation': (.9, 0.),
          'black': (.9, 5.), 'selective': (.1, 2.)}
# H in kJ/mol, capacity mol/kg, half pressure Pa, depth mm
RESPONSES = {'7269': (107.1541134, 2.939283793, 6.973217785, 7.85677339),
             '218': (114.505578, 2.921346294, 9.707865665, 6.498229111)}
MADRID = 25. * 1.082

def heat():
    for name, hot, low, high in [('Madrid', HOT, MADRID, 32. * 1.082),
            ('Pampa marginal capital', 363.15, FINANCE*23e6/54000, FINANCE*26e6/54000)]:
        eta = 1 - T / hot
        for price in [low, high]:
            for e in TARIFFS:
                yield dict(reference=name, max_C=hot-273.15, exergy_factor=eta, USD_MWh_heat=price,
                           USD_MWh_power=e, USD_MWh_heat_work=price / eta,
                           heat_only_USD_t=(gas() + G) * price / (1000 * eta),
                           mixed_best_USD_t=(gas() + G) * min(e, price / eta) / 1000,
                           max_heat_only_USD_MWh=1000*B * eta / (gas() + G),
                           max_separation_heat_USD_MWh=(1000*B - e*G) * eta / gas())

def optimum(g, ta, eps, h, base=T, top=HOT):
    """Maximize (1-base/t) * (g - losses) with zero as an option."""
    lo, hi = max(base, ta, T), top
    rad = SIGMA * eps
    def q(t):
        return g - (rad*(t**4 - ta**4) + h*(t - ta))
    def slope(t):
        return base*q(t) - t*(t - base)*(4*rad*t**3 + h)
    if lo >= hi or q(lo) <= 0:
        return 0.
    if slope(hi) <= 0:
        for _ in range(34):
            mid = .5*(lo + hi)
            if slope(mid) > 0:
                lo = mid
            else:
                hi = mid
    return (1 - base/hi)*q(hi)

def integrate(trace, optical, base=T, top=HOT):
    eps, h = OPTICS[optical]
    fixed = upper = 0.
    for g, ta in trace:
        fixed += optimum(g, ta, eps, h, base, top)
        upper += g / MAX_G * optimum(MAX_G, ta, eps, h, base, top)
    assert -.00001 <= fixed <= upper + .00001
    return fixed / 1000, upper / 1000

def pressures():
    for medium, (dh, cap, half, depth) in RESPONSES.items():
        beta = dh * 1000 / R
        start = cap * P0 / (P0 + half)
        for c in (85., 90., 95., 105., 120.):
            hot = c + 273.15
            u = beta * (1/T - 1/hot)
            end = cap * P_ATM / (P_ATM + half * exp(u))
            for e in TARIFFS:
                needed = FULL - 1000 * B / (e * K)
                yield dict(medium=medium, hot_C=c, max_log_lift=u,
                           p0_times_lift_kPa=P0 * exp(u) / 1000, q_cold_mol_kg=start,
                           max_1atm_yield_mol_kg=max(0., start - end),
                           media_kg_m2=depth*.476, USD_MWh=e,
                           min_electric_t=K * max(FULL - u, 0.) * e / 1000,
                           onset_C_for_1atm=1 / (1/T - ATM/beta) - 273.15,
                           onset_C_for_budget=1 / (1/T - needed/beta) - 273.15,
                           onset_C_for_full_equivalent=1 / (1/T - FULL/beta) - 273.15,
                           min_kJ_mol_at_budget=needed * R / (1/T - 1/hot) / 1000)

def aperture(trace, site):
    ghi = sum(x for x, a in trace) / 1000
    for optical in OPTICS:
        fixed, upper = integrate(trace, optical)
        for dedicated in (False, True):
            need = gas() + (0. if dedicated else G)
            net = B - (min(TARIFFS)*G/1000 if dedicated else 0.)
            annual = net * fixed / need
            yield dict(site=site, surface=optical, electric_compression_only=int(dedicated),
                       annual_GHI_kWh_m2=ghi, thermal_exergy_kWh_m2=fixed,
                       chord_kWh_m2=upper, thermal_kWh_work_t=need,
                       kg_m2_y=1000*fixed/need, USD_m2_y=annual,
                       installed_USD_m2=annual / FINANCE, chord_USD_m2=net*upper/(FINANCE*need))

def passive(trace, site):
    for name, (dh, cap, half, depth) in RESPONSES.items():
        beta = dh * 1000 / R
        for e in TARIFFS:
            a = B + e*K*(beta/T - FULL)/1000
            base = e*K*beta/(1000*a)
            for optical in OPTICS:
                fixed, upper = integrate(trace, optical, base)
                # kWh*3600/dh converts to mol, MC/1000 to t. The net price scale is a.
                scale = a * 3.6 * MC / dh
                annual = fixed * scale
                chord = upper * scale
                media = depth*.476 * .30 / 5
                yield dict(site=site, surface=optical, medium=name, USD_MWh=e,
                           max_USD_m2_y=annual, max_USD_m2=annual/FINANCE, chord_USD_m2_y=chord,
                           chord_USD_m2=chord/FINANCE, media_annual_USD_m2=media,
                           after_media_USD_m2=(annual - media)/FINANCE,
                           max_5y_media_USD_kg=annual*5/(depth*.476))

if __name__ == '__main__':
    write('solar_heat.csv', heat())
    write('hot.csv', pressures())
    work, by_response = [], []
    for site, sample in annual():
        trace = [(float(d['GHI_Wh_m2']), float(d['T_C']) + 273.15)
                 for d in sample if float(d['GHI_Wh_m2']) > 0]
        assert all(0. <= g <= MAX_G and 0 < ta < HOT for g, ta in trace)
        work.extend(aperture(trace, site))
        by_response.extend(passive(trace, site))
    write('aperture.csv', work)
    write('passive_plate.csv', by_response)
