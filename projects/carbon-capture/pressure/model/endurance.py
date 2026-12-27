"""66 bar endurance scenarios. November 2022 USD per tonne of original kiln CO2 delivered.

Independent implementation using the 66 bar row in humid/results/margin.csv,
the first rate term of humid/model/front.py and the financial factors in humid/COST.md.
Standard library only. Running prints CSV to stdout. No measured life inferred.
"""
import csv
import math
import sys

HOURS = 8760 * .85
TONNES = 1181467 * .95 * .85
CYCLES = 210000
PRICE = 6.0
RATE = .0656
CRF = RATE/(1 - (1 + RATE)**-30)
BURDEN = .0884 + (11089624 + 3548680 * 1.25 + 5323019)/671212000
SECS = HOURS * 3600 * 10 / 231913.82764363
MASS = 387145.16440709
FLOW = MASS / SECS
BASE = 5.53729385 - .18761095 - .15203095  # excludes all sorbent and unallocated items
Q, MAX_Q = 2.42, 3.0
TARGET = 5.84


def tau(t):
    """Seconds. Low-pressure single branch borrowed from Hughes et al. as a proxy."""
    pore = (.000525/2)**2 / (15 * .5 * 4.11e-12 * math.sqrt(t))
    site = math.exp(23.21 * (1/t - 1/318) / .008314462618) / .0136
    return pore + site


COLD = tau(307.15)
HOT = tau(418.15)


def contacts(loss, slowdown=0.0):
    """Optimize two first-order contact durations at a specified terminal capacity loss.

    The two cyclic loading deficits x,y sum to the available equilibrium headroom.
    The unconstrained optimum exceeds each thermal minimum in all priced cases.
    """
    headroom = MAX_Q * (1 - loss) / Q - 1
    if headroom <= 0:
        raise ValueError("Required swing is unattainable in finite time")
    lo, hi = 0., headroom
    for _ in range(70):
        x = (lo + hi) / 2
        y = headroom - x
        if COLD*y*(1+y) > HOT*x*(1+x):
            lo = x
        else:
            hi = x
    ta = COLD * math.log1p(1/x) * (1 + slowdown)
    td = HOT * math.log1p(1/y) * (1 + slowdown)
    assert ta >= 268.51 and td >= 177.82
    # Independent endpoint recurrence at periodic operation, normalized lean equilibrium = 0.
    a = math.exp(-ta/(COLD * (1 + slowdown)))
    d = math.exp(-td/(HOT * (1 + slowdown)))
    swing = MAX_Q*(1-loss)*(1-a)*(1-d)/(1-a*d)
    assert math.isclose(swing, Q, abs_tol=1e-9)
    return ta, td


FIXED_SECONDS = SECS - sum(contacts(0.))


def budget(seconds, cycles=CYCLES, years_limit=30.):
    """Charge dated whole fills before year 30. No partial-lot salvage credit."""
    life = min(seconds*cycles/(3600*HOURS), years_limit)
    lots = math.ceil(30/life - 1e-11)
    kg = FLOW * seconds
    media = kg*PRICE * CRF / TONNES * sum((1+RATE)**(-life*j) for j in range(lots))
    subtotal = BASE + media
    left = TARGET - subtotal
    installed = left*TONNES/BURDEN
    return dict(seconds=seconds, years=life, lots=lots, tonnes=kg/1000,
                media=media, subtotal=subtotal, left=left,
                installed_USD=installed, USD_per_m3=installed*320/kg)


def limit(seconds):
    lo, hi = 0., 1-Q/MAX_Q
    for _ in range(50):
        loss = (lo+hi)/2
        if sum(contacts(loss)) + FIXED_SECONDS > seconds:
            hi = loss
        else:
            lo = loss
    return lo


def cases():
    yield "ten_year_reference", 0., 0., budget(SECS, 231913.82764363)
    for loss, delay in ((0., 0.), (.01, 0.), (.05, 0.), (.10, 0.), (.15, 0.),
                        (.05, .10), (0., .10)):
        s = FIXED_SECONDS + sum(contacts(loss, delay))
        yield "cycle_limit", loss, delay, budget(s)
        yield "cycle_or_nine_years", loss, delay, budget(s, years_limit=9.)
    for years in (10, 15):
        s = years*HOURS*3600/CYCLES
        yield "aligned", limit(s), 0., budget(s)


def main():
    assert math.isclose(budget(SECS, 231913.82764363)['media'], .3396419, abs_tol=1e-7)
    assert math.isclose(budget(SECS)['years'], 9.055087, abs_tol=1e-6)
    assert math.isclose(contacts(0.)[1], 300.91409, abs_tol=.00001)
    assert math.isclose(limit(10*3600*HOURS/CYCLES), .061917, abs_tol=1e-6)
    assert math.isclose(SECS*CYCLES/3600, 67424.1815, abs_tol=.001)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['scenario', 'terminal_loss', 'tau_increase', *budget(SECS)])
    for name, loss, delay, prices in cases():
        writer.writerow([name, round(loss, 8), delay, *(round(x, 7) for x in prices.values())])


if __name__ == '__main__':
    main()
