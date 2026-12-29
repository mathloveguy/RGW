"""Two distinct alternatives: pay for evaporative work or wait for humidity to change."""
from math import exp, log
from common import B, CAPTURE, MC, MW, G, K, P_ATM, TARIFFS, X, write
from humidity import ATM, FULL, MEDIUM
from weather import annual, YEARS

SAT = 3169.929339  # Pa (liquid, 25 C)
Y = X * CAPTURE
AZ_POWER = 80.50   # EIA 2025 sales average
PHX_WATER = (4.93 + .62) / (100 * .3048**3)   # Inside city incremental, low season

def natural(site, label, a):
    for limit in (.8, 1.):
        h = [log(min(x, limit)) for x in a]
        variation = sum(max(0., past - now) for past, now in zip(h[-1:] + h[:-1], h))
        assert abs(2 * variation - sum(abs(h[t-1] - v) for t, v in enumerate(h))) < 1.e-8
        for medium, W in MEDIUM.items():
            for cap, L in [('1 atm', ATM), ('15 MPa work equivalent', FULL)]:
                co2 = variation * W * MC / L
                e = min(TARIFFS)
                left = B - K * (FULL - L) * e / 1000
                yield dict(site=site, RH_source=label, hours=len(h), activity_clip=limit,
                           medium=medium, cap=cap, annual_log_fall=variation,
                           mol_RT_kg_yr=variation * W, max_kgCO2_kg_yr_at_cap=co2,
                           power_USD_MWh=e, max_5y_USD_kg=left * co2 * YEARS / 1000,
                           min_W_mol_kg_for_30c=300 * L / (YEARS * left * MC * variation))

def g(d, w):
    return ((1 - X)*log(1 - X) + (d - 1 + X)*log(d - 1 + X)
            + w*log(w) - (d + w)*log(d + w))

def payment(a, e, s, locked):
    """Optimize single-pass humidification in mol H2O/mol dry feed."""
    w = a * SAT / (P_ATM - a * SAT)
    def residual(b):
        return K / Y * (g(1 - Y, w + b) - g(1, w) - b * log(SAT / P_ATM)) + (0. if locked else G)
    def split(b):
        v = b * MW / (Y * MC)
        kwh = max(0., residual(b)) + (G if locked else 0.)
        return kwh * e / 1000 + v * s, v, kwh
    p_out = SAT * exp(-1000 * s * MW / (K * MC * e))
    b = max(0., (1 - Y) * p_out / (P_ATM - p_out) - w)
    if residual(b) < 0:
        lo = 0.
        for _ in range(44):
            mid = (lo + b) / 2
            if residual(mid) > 0:
                lo = mid
            else:
                b = mid
    out = split(b)
    assert out[0] <= split(0.)[0] + 1e-8
    return out

def paid(site, label, acts):
    for e in (min(TARIFFS), AZ_POWER):
        for locked in (True, False):
            rows = [payment(a, e, PHX_WATER, locked) for a in sorted(set(acts))]
            best = min(rows)
            assert abs(rows[0][0] - best[0]) < 1.e-7
            by_rh = dict(zip(sorted(set(acts)), rows))
            yield dict(site=site, RH_source=label, hours=len(acts), power_USD_MWh=e,
                       water_USD_m3=PHX_WATER, electric_compression_only=int(locked),
                       minimum_RH=min(acts), min_USD_t=best[0], water_at_min_m3_t=best[1],
                       electricity_at_min_kWh_t=best[2],
                       hours_with_room=sum(by_rh[a][0] < B for a in acts))

if __name__ == '__main__':
    free, bought = [], []
    for site, sample in annual():
        for label in ('RH_pct', 'station_RH_pct'):
            a = [float(d[label]) / 100 for d in sorted(sample, key=lambda x:int(x['UTC_hour'])) if d[label]]
            if a:
                free.extend(natural(site, label, a))
                if site == 'phoenix':
                    bought.extend(paid(site, label, a))
    write('weather_swing.csv', free)
    write('evaporation.csv', bought)
