"""Optimistic necessary conditions for buying a passive humidity swing medium."""
from math import exp, log
from common import B, K, G, MC, MW, P_ATM, TARIFFS, X, write

P0 = X * (100000. - .80 * 3169.929339)
ATM = log(P_ATM / P0)
FULL = ATM + G / K
MEDIUM = {'7269': .4799048421, '218': 1.616980805}
CAPS = {'0.6 kPa': log(600. / P0), '5.75 kPa': log(5750. / P0),
        '1 atm': ATM, '15 MPa work equivalent': FULL}
LIFE = 25000

def menu():
    for dry in (.15, .35, .60):
        H = log(.80 / dry)
        for tag, U in CAPS.items():
            for name, W in MEDIUM.items():
                y = W * H / U
                volume = (U / H) * MW / MC
                compression = K * (FULL - U)
                yield dict(medium=name, dry_RH=dry, wet_RH=.8, cap=tag,
                           log_lift=U, S_ceiling=W * H,
                           yield_ceiling_at_cap_mol_kg=y, water_min_at_cap_m3_t=volume,
                           residual_work_kWh_t=compression,
                           lifetime_kg_kg_at_cap=y * MC * LIFE)

def finance():
    for row in menu():
        for p in TARIFFS:
            assert p * K * FULL / 1000 > B
            for s in (.25, .5, 1.):
                e = row['residual_work_kWh_t'] * p / 1000
                water = row['water_min_at_cap_m3_t'] * s
                margin = B - e - water
                cash = margin * row['lifetime_kg_kg_at_cap'] / 1000
                yield dict(medium=row['medium'], dry_RH=row['dry_RH'], cap=row['cap'],
                           electric_USD_MWh=p, water_USD_m3=s,
                           power_at_cap=e, water_at_cap=water,
                           variable_floor=min(e + water, p * K * FULL / 1000),
                           max_water_USD_m3=(B - e) / row['water_min_at_cap_m3_t'],
                           margin_at_cap=margin, reprice_ceiling_USD_kg_25k=cash if margin >= 0 else '',
                           cycles_per_USD_kg_min=LIFE / cash if cash > 0 else '',
                           feasible_input_only=int(margin >= 0))

def thresholds():
    for p in TARIFFS:
        for name, W in MEDIUM.items():
            for price in (.30, 1., 7.64):
                for cap, U in CAPS.items():
                    c = B - p * K * (FULL - U) / 1000.
                    for water in (.25, .5, 1.):
                        slope = (MW / MC) * water + 1000 * price / (MC * W * LIFE)
                        need = U * slope / c if c > 0 else None
                        # Fix wet activity. Solve for the most humid allowed dry reservoir.
                        yield dict(medium=name, cap=cap, price_USD_kg=price,
                                   life_cycles=LIFE, water_USD_m3=water,
                                   tariff_USD_MWh=p, minimum_log_activity_lift=need,
                                   dry_RH_max=.80 * exp(-need) if need else None)
if __name__ == '__main__':
    write('pressures.csv', menu())
    write('turnover.csv', finance())
    write('dry_limit.csv', thresholds())
