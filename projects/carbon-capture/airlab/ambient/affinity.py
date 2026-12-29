"""An analytic optimum for the price of a cooperative, pressure-following medium."""
from math import exp, expm1, log, log1p
from common import B, G, K, MC, P_ATM, R, T, TARIFFS, write
from humidity import P0, FULL, LIFE
from solar import HOT

CAP = 3.0
NIST_CO2 = 213.785   # J/(mol K), 1 bar ideal-gas standard state

def choice(lam, floor=0.):
    """Return optimum cold fraction, end fraction, dimensionless net value."""
    if lam <= 0:
        return max(.5, floor), max(.5, floor), 0.
    d = -expm1(-lam)
    x = max(1/d - 1/lam, floor)
    z = x*(1-d) / (1-x*d)
    return x, z, x*lam + log1p(-x*d)

def solve(wanted, floor):
    lo, hi = 0., 24.
    assert choice(hi, floor)[2] >= wanted
    for _ in range(56):
        mid = .5*(lo + hi)
        if choice(mid, floor)[2] >= wanted:
            hi = mid
        else:
            lo = mid
    return hi

def table():
    for label, floor in [('unconstrained', 0.), ('218 minimum', 2.361344975/CAP),
                         ('7269 minimum', 2.511459652/CAP)]:
        for e in TARIFFS:
            for eta, reserve in ((1.,0.), (.80,1.)):
                c = K * e / (1000 * eta)
                for price in (.30, 1.):
                    b = 1000 * price / (MC * LIFE * CAP)
                    for n in (1, 2, 4, 8):
                        lam = solve(n*b/c, floor)
                        x, z, value = choice(lam, floor)
                        assert abs(value*c/n - b) < 1.e-9 and x > z > 0.
                        u = FULL - (B - reserve)/c + lam/n
                        dh = R*u/(1/T - 1/HOT)
                        p50 = P0 * ((1-x)/x)**(1/n)
                        minus_s = dh/T + R * log(p50/1.e5)
                        yield dict(cold_constraint=label, USD_MWh=e, efficiency=eta, reserve_t=reserve,
                                   life_cycles=LIFE, USD_kg=price, Hill_n=n, capacity_mol_kg=CAP,
                                   cold_mol_kg=x*CAP, cutoff_mol_kg=z*CAP, Y_mol_kg=(x-z)*CAP,
                                   min_binding_kJ_mol=dh/1000, half_Pa=p50, onset_log_lift=u,
                                   cutoff_log_lift=u-lam/n, within_delivery=int(u<=FULL),
                                   minus_dS_J_mol_K=minus_s,
                                   excess_over_gas_J_mol_K=minus_s-NIST_CO2,
                                   heat_only_kWh_t=dh/(3600*MC))

def check_margin(rows):
    # Independently integrate the dollar margin over a physical loading range.
    row = next(d for d in rows if d['cold_constraint'] == '218 minimum' and d['Hill_n']==4
               and d['USD_MWh']==85.10 and d['efficiency']==.8 and d['USD_kg']==.30)
    lo, hi = row['cutoff_mol_kg'], row['cold_mol_kg']
    p50 = row['half_Pa'] * exp(row['min_binding_kJ_mol']*1000/R*(1/T-1/HOT))
    dq = (hi-lo)/512
    value = 0.
    for i in range(512):
        q = lo + (i+.5)*dq
        p = p50 * (q/(CAP-q))**.25
        value += (4. - .0851/.8 * (G + K*log(P_ATM/p))) * dq * MC/1000
    assert abs(value*LIFE - .30) < 1.e-5

if __name__ == '__main__':
    rows = list(table())
    check_margin(rows)
    write('affinity.csv', rows)
