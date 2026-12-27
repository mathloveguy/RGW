"""Split a kiln's CO2 between direct calcination and a nine-module bed.

The calciner cost is deliberately left unknown. All dollar results concern
one tonne of original kiln CO2 delivered, at the comparison in CEMENT.md.
Requires the adjacent humid and pressure projects and only the Python stdlib.
"""
from math import ceil, expm1, log10
from pathlib import Path
from unittest.mock import patch
import argparse
import csv
import sys

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--root", type=Path, default=HERE.parent, help="Carbon capture project path")
parser.add_argument("--cells", type=int, default=20, help="Cells per section")
args = parser.parse_args() if __name__ == "__main__" else parser.parse_args([])
sys.path.insert(0, str(args.root.resolve() / "pressure/model"))
import bed
import tandem
from burden import MEMBRANE, MODULE
from common import ANNUAL, ELEC, FLOW, HEAT, HOURS, K, OWN, STEAM, read
from cost import LOW, POWER, PPI_COMP
from plant import COOL
from qualified import FACTOR, HENRY, HOT
from retune import config

CO2, C, I, Z = tandem.CO2, tandem.C, tandem.INERT, bed.Z
KILN = 1_181_467
CLINKER = 1_371_000
TARGET = .95 * KILN
GOAL = 98.9 * 1_325_543 / TARGET / 20
FULL = .49 * CLINKER / TARGET
# Power plus annualized installed $/kW, excluding dryer and auxiliary cooling.
PACKAGE = ELEC + LOW.compressor * PPI_COMP * LOW.package * 1.1 * OWN * ANNUAL / HOURS
BASE = {row["item"]: float(row["usd_t"]) for row in read("ledger")}
PULSE = {k: float(v) for k, v in read("pulse")[-1].items()}
BASE10 = float(read("calendar")[-1]["cap_10y"])
SEC = PULSE["seconds"]
TA, TD = SEC * (5/9 + .0001), SEC * (2/9 + .0001)
PENALTY = .20  # test GJ/t clinker at full diversion, rounded preheater-reuse difference


def equilibrium(p):
    """Baker Table 1 fit, kelvins and atm. Skip the 1 bar point below 1 atm."""
    if not 1 <= p/1.01325 <= 39.5:
        return None
    return 38000 / (4.574 * (7.079 - log10(p/1.01325))) - 273.15


def full_route(p):
    """Full direct split, residual 6 bar amine, zero cost to capture either stream."""
    power = FULL * POWER[p] + (1-FULL) * POWER[6]
    # Additional transfers for comparison. No new duty assigned to the calciner.
    aux = (1-FULL) * 4100 * 8760 / 1_325_543 * ELEC
    dry = LOW.dryer * LOW.package * OWN + LOW.glycol
    return dict(compressor_kWh_t=power, power_usd_t=power*ELEC,
                compressor_usd_t=power*PACKAGE,
                with_staff_aux_drying_usd_t=power*PACKAGE+BASE["labor"]+aux+dry)


def membranes(share):
    """Reuse the two dryers. Inject pure CO2 before the high-pressure drain.

    Fractions are absolute moles per mole of original wet kiln gas. The
    direct branch is assumed free of inerts and water at this junction.
    """
    direct = C * share
    raw_co2 = CO2 - direct
    dry_feed = tandem.D - direct
    ps = tandem.saturation(303.15)
    yw = ps * FACTOR / 66
    sf = tandem.saturation(293.15)
    product_water = C * 200 / (1e6 - 200)
    film = tandem.Film(thickness=5.)
    # a and b are CO2 crossover on the feed and product membranes.
    feed_drain = product_drain = a = b = 0.
    for _ in range(30):
        inlet = sf / (1-sf) * (dry_feed - feed_drain)
        feed_drain = (tandem.H2O-inlet) * tandem.WATER_MASS * tandem.henry(20.) * (
            raw_co2-feed_drain) / (dry_feed-feed_drain+inlet)
        rich = C + b + product_drain - direct
        shell = raw_co2 - feed_drain - a - rich
        tail = (I+shell) * 2000 / (1e6-2000)
        pw = yw / (1-yw) * (C+b) - product_water
        fw = inlet - Z*rich - tail
        drain = Z*rich - pw - product_water
        assert min(shell, pw, fw, drain) > 0

        def product_drop(x, leak):
            water = (product_water+x) / (C+product_water+x+leak)
            total = I+shell+leak+x+tail
            return (66*water/FACTOR-(x+tail)/total, 66*(1-water)-(shell+leak)/total,
                    66*water/FACTOR/ps)

        def feed_drop(x, leak):
            process = dry_feed-feed_drain-leak+Z*rich+x+tail
            sweep = tandem.D-feed_drain-leak-C-product_drain+pw+x+tail
            return ((Z*rich+x+tail)/process-(pw+x+tail)/sweep,
                    (raw_co2-feed_drain-leak)/process-(CO2-feed_drain-leak-C-product_drain)/sweep,
                    (Z*rich+x+tail)/process/ps)

        pa, nb = tandem.integrate(product_drop, pw, film, 1024)
        fa, na = tandem.integrate(feed_drop, fw, film, 1024, reverse=True)
        nd = drain * tandem.WATER_MASS * HENRY * 66 * (1-yw)
        error = max(abs(nd-product_drain), abs(na-a), abs(nb-b))
        product_drain, a, b = nd, na, nb
        if error < 1e-12:
            break
    else:
        raise ArithmeticError("Gas/water transfer did not close")
    assert abs(C+shell+a+b+feed_drain+product_drain-CO2) < 1e-10
    assert abs(pw+fw+tail+drain+product_water-inlet) < 1e-10
    return dict(inlet=raw_co2-feed_drain-a, uptake=rich, tail_water=tail,
                membrane_usd_t=(pa+fa)*MEMBRANE+(MODULE*fa+200*pa)*OWN,
                feed_m2=fa, product_m2=pa, vent=shell+a+b, drains=feed_drain+product_drain)


def inert_fraction(cfg, loaded, flow, f, v, w, dt):
    """Estimate cold void composition by a further step, as in pressure/PURITY.md."""
    feed, inert = f, 0.
    width = -expm1(-dt/bed.COLD)
    for (mass, onset, _, limit, _), initial in zip(cfg, loaded):
        lo, hi = 0., min(feed + initial*mass/flow, 1.)
        for _ in range(36):
            x = (lo+hi)/2
            total = I+x+w+Z*(x-f+v)
            eq = 3/(1+(onset*total/x)**30)
            if x + min(dt*limit, width*(eq-initial))*mass/flow > feed:
                hi = x
            else:
                lo = x
        inert += mass*I/total
        feed = x
    return inert


def column(share, m):
    """Change the residual feed, holding the original nine-bed material and cycle."""
    wet = membranes(share)
    f, v, w = wet["inlet"], wet["uptake"], wet["tail_water"]
    cfg = config(m, -.2875, 0., .08, .7)
    ticks = 80*m
    spec = [(i, *r) for i, r in enumerate(cfg)]

    def run(q):
        with patch.multiple(bed, F=f, TARGET=v, W=w):
            return bed.simulate(m, ticks, time=TA/bed.TA, extra_hot=TD/bed.TD, variable=True,
                                feed=q/bed.Q, detail=True, units=9, period=SEC, spec=spec)

    # A local secant solution for the feed per kg at fixed overall throughput.
    q0, q = PULSE["q"]*.97, PULSE["q"]
    y0 = run(q0)[3]-q0
    for _ in range(10):
        trace, loaded, initial, swing = run(q)
        error = swing-q
        if 0 <= error < 5e-6:
            break
        trial = q - (error-1e-6)*(q-q0)/(error-y0)
        q0, y0, q = q, error, trial
        assert 1.5 < q < 2.6
    else:
        raise ArithmeticError("No residual service point")
    kg = K / C * v * SEC / q
    reaction = kg / SEC * sum(r[0]*r[2]*(end-start+bed.R)
                              for r, end, start in zip(cfg, loaded, initial)) / 1e3
    sensible = (PULSE["service_GJ"]-PULSE["average_MW"]*3.6/FLOW) * kg/PULSE["kg"]
    duty = reaction * 3.6/FLOW + sensible
    molar = K/C * tandem.R_GAS*307.15/tandem.PRESS

    def outflow(row):
        p = row["co2_out_bar"]
        gas = (I+w+Z*(v-f))/(1-p*(1+Z))
        return gas*molar*row["relative_feed"]*SEC/(9*TA)

    # The instantaneous hot rate is nonincreasing. Use t=0 before void filling
    # for a conservative upper bound on the downstream gas and steam peaks.
    lean = 3/(1+bed.B**(-30))
    rates = [r[0]*min(r[4], (end-lean)/bed.HOT) for r, end in zip(cfg, loaded)]
    gas = kg/9*sum(rates)/(HOT*1000)
    steam = kg/9*sum(r[2]*rate for r, rate in zip(cfg, rates))
    cold = kg/9*max(y["instantaneous_kW_kg"] for y in trace)
    spacing = SEC/9

    def integral(t):
        return kg/9 * sum(r[0]*r[2]*(end-bed.unload(end, lean, min(t, TD), bed.HOT, r[4]))
                          for r, end in zip(cfg, loaded))

    def above_mean(t):
        return sum(integral(i*spacing+t)-integral(i*spacing)
                   for i in range(ceil(TD/spacing))) - 1000*reaction*t

    assert abs(above_mean(spacing)) < 0.1  # kJ
    buffer = max(above_mean(j*spacing/64) for j in range(65)) * 1e-6
    inert = inert_fraction(cfg, loaded, q/v*trace[-1]["relative_feed"]/ticks, f, v, w, TA/ticks)
    inert_ratio = .020 * 100/(8.314462618*307.15) * inert * v/(C*q)
    room = .0003/.9995 - inert_ratio
    direct_min = share/(share+room)
    return dict(share=share, residual_recovery=(C-C*share)/(CO2-C*share),
                inlet_bar=f/(I+f+w+Z*v), cells=m, q_mol_kg=q, active_t=kg/1e3,
                recovery=(C+v*error/q)/CO2, reaction_MW=reaction, duty_GJ_t=duty,
                paid_usd_t=max(0.,duty-STEAM)*HEAT, peak_tail_m3_s=max(map(outflow, trace)),
                product_bound_m3_s=gas, steam_bound_kW=steam, peak_cold_kW=cold,
                buffer_GJ=buffer, cold_inert=inert, direct_min_dry_CO2=direct_min,
                direct_min_inert_rejection=1-room/(share*(1/.99-1)), **wet)


def compare(p, result):
    d = result["share"]
    # Existing final compressor and common dryer remain in service. Only the
    # additional direct pressure rise up to the common header is incremental.
    additional = d * (POWER[p]-POWER[66])
    boost = additional * (PACKAGE + .0036*COOL)
    extra_heat = d * PENALTY/.49 * HEAT
    delta = (result["paid_usd_t"]-BASE["purchased_heat"] +
             result["membrane_usd_t"]-BASE["drying_membranes"] + boost + extra_heat)
    subtotal = BASE10 + delta
    return dict(bar_abs=p, equilibrium_C=equilibrium(p), **full_route(p),
                extra_compression_kWh_t=additional, extra_package_cooling_usd_t=boost,
                extra_heat_usd_t=extra_heat, partial_10y_usd_t=subtotal,
                partial_210k_usd_t=BASE["total"]+delta,
                room_to_target_10y_usd=(GOAL-subtotal)/OWN,
                room_to_beat_base_usd= -delta/OWN,
                max_full_penalty_10y_GJ_tclinker=PENALTY+(GOAL-subtotal)*.49/(d*HEAT))


def save(name, rows):
    with (HERE / name).open("w", newline="") as f:
        table = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        table.writeheader()
        for row in rows:
            table.writerow({k: round(x, 9) if isinstance(x, float) else x for k, x in row.items()})


if __name__ == "__main__":
    assert abs(membranes(0)["membrane_usd_t"] - BASE["drying_membranes"]) < 1e-8
    assert abs(POWER[66]*PACKAGE-BASE["compression_package_power"]) < 1e-7
    assert abs(equilibrium(20*1.01325)-1164) < 2.
    assert abs(9966*.3075*44.0095*8760/1000 - KILN) < 20
    print("Full diversion, delivered share and required residual capture:",
          FULL, (.95-.95*FULL)/(1-.95*FULL))
    print("Proportional split at steam limit:", 1-STEAM/PULSE["service_GJ"])
    result = column(.108, args.cells)
    print("Repriced service", result)
    free_direct = (BASE10 - BASE["purchased_heat"] - BASE["drying_membranes"]
                   + result["paid_usd_t"] + result["membrane_usd_t"])
    print("Remaining USD with free direct heat and compression:", (GOAL-free_direct)/OWN)
    prices = [compare(p, result) for p in range(1, 41)]
    save("residual.csv", [result])
    save("pressures.csv", prices)
    print("First bar under target before calciner hardware:",
          next((row["bar_abs"] for row in prices if row["room_to_target_10y_usd"] > 0), None))
