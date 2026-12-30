#!/usr/bin/env python3
"""Cost law, kinetics and supply curve for land-based once-through alkalinity.

Standard library only, no network, deterministic. Prints every derived number used in
README.md and writes ledger.csv, supply_curve.csv, sources.csv and results.csv here.
Tags: S = read in an opened source (key in sources.csv), D = derived, A = assumed,
U = unverified. All money is nominal 2023-2026 USD treated as 2025 USD.
"""
import csv
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
SEC = 3.156e7            # s per year
M_CO2 = 0.04401          # kg/mol
C_AIR = 0.0172           # mol CO2 per m3 of air, 420 ppm, 25 C, 1 atm (D: 420e-6*101325/8.314/298)
ACRE = 2.4711            # acres per ha
OUT = []


def say(key, value, unit, tag, note=""):
    OUT.append([key, f"{value:.4g}" if isinstance(value, float) else value, unit, tag, note])
    print(f"{key:<52} {OUT[-1][1]:>12} {unit:<24} [{tag}] {note}")


def head(t):
    print("\n== " + t)


# ---------------------------------------------------------------- 1. capacities
head("1. Capacity, t CO2 per t material")
CAP = {
    "brucite Mg(OH)2 -> MgCO3 (1 C per Mg)": 44.01 / 58.32,
    "forsterite, carbonate": 2 * 44.01 / 140.69,
    "forsterite, bicarbonate x1.5": 1.5 * 2 * 44.01 / 140.69,
    "wollastonite, carbonate": 44.01 / 116.16,
}
for k, v in CAP.items():
    say(k, v, "t/t", "D", "stoichiometry")
SLAG_C, SLAG_E = (0.296, 0.337), (0.513, 0.584)      # S pullin19 Table 3
say("slag, carbonate (Consett)", "0.296-0.337", "t/t", "S", "pullin19")
say("slag, bicarbonate x1.7 (Consett)", "0.513-0.584", "t/t", "S", "pullin19")
say("red mud, theoretical / realistic mineralised", "0.128 / 0.012", "t/t", "S", "renforth19 / icsoba25")
br = {"Mount Keith 2.5 wt% (U)": 0.025, "King City 7.5 wt%": 0.075, "Baptiste 0.6 wt%, low end of 0.6-12.6 (U)": 0.006}
for k, v in br.items():
    say("labile (brucite only) " + k, 1000 * v * CAP["brucite Mg(OH)2 -> MgCO3 (1 C per Mg)"], "kg/t", "D",
        "brucite grade: King City S llnl24, others U")

# ---------------------------------------------------------------- 2. kinetics
head("2. Shrinking-sphere conversion at 25 C, pH 7 (well-wetted, CO2 not limiting)")
MIN = {  # log10 rate mol/m2/s, molar volume m3/mol
    "dunite (olivine)": (-9.86, 43.7e-6),   # S strefler18; volume A (textbook forsterite)
    "basalt": (-10.53, 100e-6),             # S strefler18; volume A (anorthite-like formula unit)
}


def conv(logk, vm, d_um, years):
    x = 2 * 10 ** logk * vm * SEC * years / (d_um * 1e-6)
    return 1 - (1 - min(x, 1.0)) ** 3


for m, (lk, vm) in MIN.items():
    for d in (20, 100, 1000):
        xs = [conv(lk, vm, d, t) for t in (1, 10, 100)]
        say(f"{m} {d} um, 1/10/100 y", "/".join(f"{100*x:.2g}" for x in xs), "% reacted", "D")
say("check: olivine 75 um, 1 y (Bullock table: 1.0)", 100 * conv(-9.86, 43.7e-6, 75, 1), "%", "D")
say("check: olivine 75 um, 70 y (Bullock table: 54.7)", 100 * conv(-9.86, 43.7e-6, 75, 70), "%", "D")

# ---------------------------------------------------------------- 3. comminution
head("3. Bond comminution energy")
WI = 18.9   # S bond911, basalt kWh/t
for p80 in (100, 50, 20):
    w = 10 * WI * (1 / math.sqrt(p80) - 1 / math.sqrt(5000))
    say(f"5 mm -> {p80} um", w, "kWh/t rock", "D", f"= ${0.07*w:.2f}/t rock at $0.07/kWh (A)")

# ---------------------------------------------------------------- 4. handling floor
head("4. Handling floor: $ per t rock / t CO2 per t rock")
HAUL = 0.22 + 1.09 + 0.19 + 0.14   # S baptpfs Table 21-17: load, haul, aux/road, supervision
LOAD = 0.22                        # S same table, loading only
SPREAD = 7.00                      # S ky24 lowest lime application charge, $/t
say("load + haul + road + supervision, large mine", HAUL, "$/t rock", "S", "baptpfs, LOM average")
say("CO2 yield needed for $5/t at that handling cost", 1000 * HAUL / 5, "kg/t rock", "D")
FLOOR = [
    ("tailings, all brucite, 2.5 wt%", HAUL, 0.025 * 0.7546),
    ("tailings, all brucite, 7.5 wt%", HAUL, 0.075 * 0.7546),
    ("slag, 100% carbonated", HAUL, 0.317),
    ("slag, 100% as bicarbonate", HAUL, 0.549),
    ("red mud, realistic mineralised", HAUL, 0.012),
    ("basalt, FREE rock, spread only, 100% of 0.3 t/t", SPREAD, 0.30),
    ("dunite, FREE rock, spread only, 100% of 0.94 t/t", SPREAD, 0.94),
    ("returned concrete, spread only, 10-month field yield", SPREAD, 0.069),
]
for n, c, y in FLOOR:
    say(n, c / y, "$/t CO2 (one line only)", "D", f"${c:.2f}/t over {1000*y:.0f} kg/t")

say("basalt, FREE rock, spread only, carbonate only (CaO 10%, MgO 7%, A)", SPREAD / (44.01 * (10 / 56.08 + 7 / 40.30) / 100),
    "$/t CO2 (one line only)", "D", "0.155 t/t; the 0.3 t/t above includes bicarbonate")
# coal ash and kiln dust, measured carbonation from renforth19 Table 1 (kg CO2/t)
for n, lo_, hi_ in (("cement kiln dust", 82, 260), ("hard coal ash", 20, 30), ("lignite ash", 230, 264)):
    say(f"{n}: haul only / farm spread only", f"{HAUL*1000/hi_:.0f}-{HAUL*1000/lo_:.0f} / {SPREAD*1000/hi_:.0f}-{SPREAD*1000/lo_:.0f}",
        "$/t CO2 (one line only)", "D", f"{lo_}-{hi_} kg/t, S renforth19")

# ---------------------------------------------------------------- 5. cropland ERW
head("5. Cropland rock weathering, quarry fines, 100 km by road")
rock = 5.0 + 0.05 * 100 + SPREAD    # A(upper gate price in beerling20 '<$5') + S strefler18 + S ky24
say("delivered and spread", rock, "$/t rock", "D")
ERW = {   # kg CO2 per t rock after 20 years, extrapolated linearly from field rates
    "Scotland, 2.1 kg/t/y": 2.1 * 20,
    "Swiss vineyards, 0.1 t/ha/y on 20 t/ha": 100 / 20 * 20,
    "US Corn Belt, 10.5 t/ha potential on ~200 t/ha, x5 for 20 y, cap 300": min(300, 10.5 / 200 * 1000 * 5),
}
for k, y in ERW.items():
    say("20-year cost, " + k, rock / (y / 1000) / 0.89, "$/net t before MRV", "D", f"{y:.0f} kg/t; net 0.89 (S mcdermott24)")

# ---------------------------------------------------------------- 6. air-side limits
head("6. Forced air and purpose-built area")
air = 1e6 / (C_AIR * 44.01 * 0.5)
say("air per t CO2 at 50% capture", air, "m3", "D")
say("pressure drop that alone costs $5/t ($0.05/kWh, eff 0.6)", 5 / 0.05 * 3.6e6 * 0.6 / air, "Pa", "D")
say("blower cost at 10 kPa (sparging ~1 m wet tailings)", air * 1e4 / 0.6 / 3.6e6 * 0.05, "$/t CO2", "D")
for f in (2.4, 19):
    say(f"allowable area capital at {f} kg/m2/y, CRF 7.5%", 5 * f / 1000 / 0.075, "$/m2 for $5/t", "D")
say("Baptiste tailings facility capital per t tailings", 565.6 / 1488, "$/t", "D",
    "565.6 M$ and 1,488 Mt milled, S baptpfs")

# ---------------------------------------------------------------- 7. diffusion front and tilling
head("7. Tilled ultramafic tailings: diffusion front and optimum tilling frequency")


def front(deff, grade, rho=1500.0, t=1.0):
    """CO2 uptake (t/ha) in t years after exposing fresh material; planar front."""
    n = grade * rho / 0.05832                     # mol CO2 capacity per m3 (brucite 1:1)
    return math.sqrt(2 * deff * C_AIR * n * SEC * t) * M_CO2 * 10, math.sqrt(2 * deff * C_AIR * SEC * t / n)


for g in (0.025, 0.075):
    for de in (0.8e-6, 1.6e-6, 2.4e-6):
        u, z = front(de, g)
        say(f"first-year uptake, brucite {100*g:.1f}%, Deff {de:.1e}", u, "t CO2/ha", "D", f"front {100*z:.1f} cm")
say("measured passive, Mount Keith / King City / Woodsreef / Diavik", "24 / 10.3-12.4 / 2.3-4.1 / 4",
    "t CO2/ha/y", "S", "gazz23, llnl24; Woodsreef low end 2.3 is U")
say("sqrt(n) speed-up, weekly / daily passes", f"{math.sqrt(52):.1f} / {math.sqrt(365):.1f}", "x", "D",
    "Arca claims 10 to 25x (e360)")

P = 18.82 * ACRE                 # S wisc25 field cultivating, $/acre -> $/ha
say("one tillage pass at farm rates", P, "$/ha", "D", "wisc25 $18.82/acre")
say("CO2 needed per pass at $3/t field work", P / 3, "t CO2/ha", "D")
fpx = 0.001 * 0.12 * 1500 * 10 / 24
say("Baptiste trial, extra CO2 per daily pass", fpx, "t CO2/ha", "D", "1 g/kg over control, 12 cm, 24 passes")
say("  field work cost at that yield", P / fpx, "$/t CO2", "D")

stir_farm = P / (0.2 * 1.5 * 1e4)
say("cost per tonne stirred: farm tillage / mine loader", f"{stir_farm:.4f} / {LOAD:.2f}", "$/t material", "D", "0.2 m depth")
for share in (.1, .3, 1.0):
    n_s = 0.317 * share / M_CO2 * 1700
    us = math.sqrt(2 * 1.6e-6 * C_AIR * n_s * SEC) * M_CO2 * 10
    say(f"first-year uptake, slag bed, {100*share:.0f}% of capacity reactive", us, "t CO2/ha", "D")
    if share == .3:
        U_SLAG = us
say("loader turning a 2 m slag pile, one turn a year", LOAD * 34000 / U_SLAG, "$/t CO2", "D",
    f"34,000 t/ha turned for {U_SLAG:.0f} t CO2/ha")
say("Consett heap drainage uptake, 2.7-3.5 t C/y over 160 ha", f"{2.7*3.664/160:.2f}-{3.5*3.664/160:.2f}",
    "t CO2/ha/y", "D", "foteinis23")
say("carbon already in the Consett heap, as CO2 per ha per year", 0.0042 * 3.664 * 29e6 / 160 / 100, "t CO2/ha/y", "D",
    "0.42% C on 29 Mt (S pullin19), 160 ha, 100 y; if all from air")
DEPL = 0.86                      # D: mean of sqrt(grade) while labile stock falls from 100% to 50%
say("mean uptake factor while half the labile stock is used", (1 - .5 ** 1.5) / (1.5 * .5), "-", "D")


def stock(grade_kg_t, rho=1.5, depth=0.4, use=0.5):
    return grade_kg_t * rho * depth * 1e4 * use / 1000      # t CO2/ha


say("usable stock, top 40 cm, half reacted: 2.5% / 7.5% brucite", f"{stock(18.87):.0f} / {stock(56.6):.0f}", "t CO2/ha", "D")

SAMPLES_PER_HA = 1000 / 1660     # S stubbs22: nearly 1,000 samples on 16.6 km2


def tilled(u1, base, area, mult, sample, every, fixed, over, net, n=None, p=0.5, nmin=0.25):
    """All-in $/net t; returns (cost, n, extra t/ha/y). n passes/y optimised if None."""
    def cost(k):
        extra = DEPL * u1 * k ** p - base
        if extra <= 0:
            return math.inf, extra
        per_ha = k * P * mult + SAMPLES_PER_HA * sample / every + fixed / area
        return per_ha * (1 + over) / (extra * net), extra
    grid = [n] if n else [nmin * 1.05 ** i for i in range(110)]
    best = min(((*cost(k), k) for k in grid), key=lambda r: r[0])
    return best[0], best[2], best[1]


CASES = {
    # u1, baseline, area ha, cost multiplier, $/sample, survey interval y, fixed $/y, overhead, net
    "optimistic, 1,660 ha, 7.5% brucite": (35, 4, 1660, 1.0, 60, 3, 100e3, .10, .98),
    "central, 1,660 ha, 7.5% brucite": (25, 10.3, 1660, 2.0, 120, 2, 200e3, .15, .97),
    "pessimistic, 1,660 ha, 7.5% brucite": (18, 12.4, 1660, 3.0, 180, 1, 300e3, .20, .95),
    "actual Mount Keith grade, 2.5% brucite": (14.7, 24, 1660, 2.0, 120, 2, 200e3, .15, .97),
    "Mount Keith, first-year uptake set to the measured 24": (24, 24, 1660, 2.0, 120, 2, 200e3, .15, .97),
    "central, 100 ha pile": (25, 10.3, 100, 2.0, 120, 2, 200e3, .15, .97),
    "central, King City 14 ha": (25, 10.3, 14, 2.0, 120, 2, 200e3, .15, .97),
    "legacy slag heap top, 160 ha (Consett size)": (U_SLAG, 0.1, 160, 2.0, 120, 2, 200e3, .15, .97),
    "legacy slag, ten such heaps under one programme": (U_SLAG, 0.1, 1600, 2.0, 120, 2, 200e3, .15, .97),
    "optimistic slag, ten heaps": (50, 0.1, 1600, 1.0, 60, 3, 100e3, .10, .98),
    "pessimistic slag, ten heaps": (5, 0.1, 1600, 3.0, 180, 1, 300e3, .20, .95),
}
RES = {}
for k, a in CASES.items():
    c, n, e = tilled(*a)
    RES[k] = c
    say(k, c, "$/net t", "D", f"n={n:.2f}/y, extra {e:.1f} t/ha/y, {e*a[2]/1e3:.2f} kt/y")
c, n, e = tilled(*CASES["central, 1,660 ha, 7.5% brucite"])
say("years until half the brucite in the top 40 cm is used, central", stock(56.6) / (e + 10.3), "y", "D")
c, n, e = tilled(*CASES["actual Mount Keith grade, 2.5% brucite"])
say("  same at the actual Mount Keith grade", stock(18.87) / (e + 24), "y", "D")
c, n, e = tilled(*CASES["central, 1,660 ha, 7.5% brucite"], n=52)
say("central, but weekly tilling (King City protocol)", c, "$/net t", "D", f"extra {e:.0f} t/ha/y")
say("closed form, field work only: cost = 4 B p / U^2", 4 * 10.3 * P / (DEPL * 25) ** 2, "$/t CO2", "D",
    f"at n* = (2B/U)^2 = {(2*10.3/DEPL/25)**2:.2f} passes/y")



# independent check: how much rests on the square-root exponent and on each input
say("Baptiste lab churning: exponent implied by 2x gain over 24 daily passes", math.log(2) / math.log(24), "-", "D",
    "law assumes 0.5 (would give 4.9x); 2 vs 1 g/kg is U")
T_C = CASES["central, 1,660 ha, 7.5% brucite"]
S_C = CASES["legacy slag, ten such heaps under one programme"]
for p_ in (0.5, 0.35, 0.22, 0.0):
    say(f"exponent {p_}, at least 1 pass/y: tailings / slag central",
        f"{tilled(*T_C, p=p_, nmin=1)[0]:.1f} / {tilled(*S_C, p=p_, nmin=1)[0]:.1f}", "$/net t", "D")
NAMES = ["u1", "baseline", "area", "cost multiplier", "$/sample", "survey interval", "fixed $/y"]
SWAP = [("u1", 14.7, 14.7), ("u1", 35, 50), ("baseline", 24, 2), ("cost multiplier", 1.0, 1.0), ("$/sample", 60, 60), ("fixed $/y", 100e3, 100e3)]
for name, vt, vs in SWAP:
    i = NAMES.index(name)
    a, b = list(T_C), list(S_C)
    a[i], b[i] = vt, vs
    say(f"one input changed, {name} = {vt:g} (tailings) / {vs:g} (slag)",
        f"{tilled(*a)[0]:.1f} / {tilled(*b)[0]:.1f}", "$/net t", "D", "all else central")


def monte(label, ulo, uhi, blo, bhi, area, seed):
    random.seed(seed)
    n_, v = 20000, []
    f = random.uniform
    for _ in range(n_):
        a = (f(ulo, uhi), f(blo, bhi), area, f(1, 3), f(50, 180), f(1, 3), f(100e3, 300e3), f(.10, .20), f(.95, .98))
        v.append(tilled(*a)[0])
    v.sort()
    say(f"Monte Carlo {label}, 5th/50th/95th percentile", "/".join(f"{v[int(q*n_)]:.0f}" for q in (.05, .5, .95)),
        "$/net t", "D", "20,000 draws; ranges A")
    say("  share of draws <= $5 / 10 / 20 / 50", "/".join(f"{100*sum(x <= y for x in v)/n_:.1f}" for y in (5, 10, 20, 50)), "%", "D",
        "share of assumed ranges, not a probability")


monte("tailings, 1,660 ha", 8, 35, 2.3, 12.4, 1660, 5)
monte("slag heaps, 1,600 ha", 2, 50, 0, 1, 1600, 6)

# ---------------------------------------------------------------- 8. supply curve
head("8. How much: area, not tonnage, limits passive beds")
say("area for 1 Mt/y at 15 t/ha/y additional", 1e6 / 15 / 100, "km2", "D")
que = 800e6 / 1.5 / 30 / 1e6
can = 2e9 / 1.5 / 30 / 1e6
say("surface of 800 Mt Quebec piles, 30 m mean height (A)", que, "km2", "D", "tonnage S mrnf")
say("surface of 2 Gt Canadian chrysotile waste, same height", can, "km2", "D", "tonnage S icef21")
flat = (107e6 + 231e6) / 1.5 / 0.5 / 1e6
say("active area of Ni-sulphide + kimberlite tailings", flat, "km2", "D", "338 Mt/y S bullock22; 0.5 m/y rise, U")


def mt(km2, tha):
    return km2 * 100 * tha / 1e6


TR = []  # tranche, cost low, high, Mt low, high, class, basis
t1 = (mt(flat * .1, 10), mt(flat * .3, 20))
TR.append(["annual tilling, large flat brucite-bearing nickel/kimberlite tailings", 5, 56, *t1,
           "hypothesis", "10-30% of active area is brucite-bearing and trafficable (A); 10-20 t/ha/y extra (D)"])
t2 = (mt(can * .3, 10), mt(can, 20))
TR.append(["regrade and till chrysotile piles (asbestos controls)", 20, 100, *t2, "hypothesis",
           "30-100% of pile surface (A); 10-20 t/ha/y extra (D)"])
sl = (190e6 * .10 * 40 / 125e3 / 100, 290e6 * .30 * 40 / 125e3 / 100)
say("surface of 40 years of dumped steel slag", f"{sl[0]:.0f}-{sl[1]:.0f}", "km2", "D",
    "10-30% dumped (A); 125 kt/ha as at Consett (S foteinis23)")
t3 = (mt(sl[0], 15), mt(sl[1], 30))
TR.append(["rip and till steel-slag heap tops", 3, 180, *t3, "hypothesis", "15-30 t/ha/y (D, 10-30% of capacity reactive)"])
t4 = (150 * .005, 150 * .012)
TR.append(["thin re-spreading of red mud", 137, 400, *t4, "model", "5-12 kg/t, 150 Mt/y"])
t5 = (300 * .010, 300 * .030)
TR.append(["crushed demolition fines, extra exposure", 55, 200, *t5, "lab/pilot",
           "10-30 kg/t additional (A) on 300 Mt/y; large passive baseline"])
TR.append(["basalt or dunite on cropland", 60, 500, 500, 2000, "model; field results mostly lower",
           "beerling20 model: $55-190/t, 0.5-2 Gt/y"])
for r in TR:
    say(r[0], f"{r[3]:.2g}-{r[4]:.2g}", "Mt CO2/y", "D", f"${r[1]}-{r[2]}/net t; {r[5]}")

SUPPLY = [["price_ceiling_usd_per_net_t", "demonstrated_mt_per_yr", "conditional_low_mt_per_yr",
           "conditional_high_mt_per_yr", "evidence_class", "what_it_is"]]
SUPPLY += [
    [5, 0, 0, 0.1, "hypothesis",
     "one tailings site plus ten slag heaps, only if every optimistic input holds together (A); non-additional passive uptake (about 0.04 Mt/y at Mount Keith) excluded"],
    [10, 0, 0, round(.3 * (t1[1] + t3[1]), 2), "hypothesis", "best 30% (A) of the tilled tailings and slag tranches"],
    [20, 0, 0, round(.7 * (t1[1] + t3[1]), 1), "hypothesis", "best 70% (A) of the same two tranches"],
    [50, 0, 0, round(t1[1] + t2[1] + t3[1], 1), "hypothesis",
     "all tailings and slag tranches; still no cropland rock"],
]
for r in SUPPLY[1:]:
    say(f"cumulative at <= ${r[0]}", f"{r[2]}-{r[3]}", "Mt CO2/y", "D", "demonstrated: 0")

# ---------------------------------------------------------------- 9. looping
head("9. Looping with calcination")
say("minimum heat, CaCO3 / MgCO3", f"{178/44.01:.2f} / {118/44.01:.2f}", "GJ/t CO2", "D", "178 and 118 kJ/mol (A, textbook)")
say("MgO loop kiln fuel at $3.5/GJ, 5.89-7.97 GJ/t", f"{5.89*3.5:.1f}-{7.97*3.5:.1f}", "$/t CO2 captured", "D", "S mcqueen20 Tables 1 and 3")

# ---------------------------------------------------------------- 10. files
LEDGER_H = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
            "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,"
            "items_missing,binding_constraint,source_keys,tag").split(",")
R = RES
lo, ce, hi = (R[k + ", 1,660 ha, 7.5% brucite"] for k in ("optimistic", "central", "pessimistic"))
weekly = tilled(*CASES["central, 1,660 ha, 7.5% brucite"], n=52)[0]
L = [
    ["minerals", "passive uptake in existing ultramafic tailings", "measured field", 2014, "0", "", "", "", "A",
     "", "none", "additionality is zero: it happens anyway", "baseline, not removal", "gazz23;icef21;llnl24", "S"],
    ["minerals", "annual tilling of large flat brucite-bearing tailings", "AI calculation on measured passive rates", 2025,
     "", "0.95-0.98", f"{lo:.0f}-{hi:.0f}", "10", "A", f"0-{SUPPLY[2][3]}",
     "tillage; sampling; site staff; overhead", "dust and asbestos control; water; tailings-surface access works; liability",
     "extra CO2 per pass; site area over which MRV is spread", "gazz23;icef21;llnl24;wisc25;csu26", "D/A"],
    ["minerals", "frequent churning (weekly) of the same tailings", "AI calculation", 2025, "", "0.97", f"{weekly:.0f}", "", "A",
     "", "as above", "as above", "uptake grows only with the square root of passes", "llnl24;wisc25", "D/A"],
    ["minerals", "microwave/thermal activation of asbestos tailings (Arca, Thetford)", "developer contract", 2026, "", "",
     "", "", "A", "0.024 (design)", "contract value about $490 per tonne", "actual cost undisclosed",
     "reactor energy and capital", "betakit26", "S/D"],
    ["minerals", "rip and till steel-slag heap tops", "AI calculation", 2025, "", "0.97",
     f"{R['optimistic slag, ten heaps']:.0f}-{R['pessimistic slag, ten heaps']:.0f}",
     "6", "A", f"0-{t3[1]:.1f}",
     "tillage; sampling; site staff; overhead", "cover removal; leachate; land; coarse or crusted slag",
     "reactive share of slag near the surface; heap area", "foteinis23;pullin19;usgs25;wisc25", "D/A"],
    ["minerals", "re-excavate and spread legacy slag heap", "AI calculation", 2025, f"{HAUL/.317:.1f}+", "", "10-100",
     f"{HAUL/.317:.1f}", "A", "", "load, haul", "crushing; land; MRV; leachate",
     "haulage costs $5 per t CO2 even at 100% carbonation", "baptpfs;pullin19;foteinis23", "D"],
    ["minerals", "red mud, ambient", "review + AI calculation", 2025, "137+", "", "137-400", "137", "A", "0.8-1.8",
     "load, haul", "everything else", "about 12 kg CO2 per t", "icsoba25;baptpfs", "D"],
    ["minerals", "crushed returned or demolition concrete on fields", "measured field (10 months)", 2024, "101+", "0.89",
     "115-500", "115", "A/B", "3-9", "spreading only", "crushing; transport; MRV", "69 kg/t at best; zero at high nitrate",
     "mcdermott24;ky24", "S/D"],
    ["minerals", "basalt quarry fines on cropland", "measured field, 20-year extrapolation", 2025, "", "0.89",
     "73-450", "73", "A", "", "gate price; 100 km road; spreading", "MRV; strong-acid and ocean losses",
     "slow release and cation retention in soil", "scot25;vineyard25;beer24;ky24;strefler18", "D/A"],
    ["minerals", "basalt on cropland, national models", "model", 2020, "", "", "55-190", "55", "A", "500-2000",
     "mining, grinding, transport, spreading", "MRV (not found in cost list)", "field rates mostly below model", "beer20", "S"],
    ["minerals", "dunite on cropland", "model", 2018, "", "", "60", "60", "A", "", "full chain", "MRV; nickel and chromium limits",
     "spreading alone is $7.4/t CO2 at 100% reaction", "strefler18;ky24", "S/D"],
    ["minerals", "MgO looping with calcination (comparison)", "model", 2020, "", "", "46-159", "43", "A", "",
     "full loop", "CO2 compression and storage (about +$8 or more)", "kiln fuel alone $21-28/t", "mcqueen20", "S/D"],
]
SRC = [
    ("power20", "https://doi.org/10.1016/j.ijggc.2019.102895", "Publisher page returned 403; title and DOI checked in Crossref. Mount Keith 2.4 and Diavik 0.4 confirmed via gazz23, 40,000 t/y via icef21; Woodsreef 0.23, Baptiste brucite and lab rates are unverified", "could_not_open"),
    ("stubbs22", "https://doi.org/10.1016/j.ijggc.2021.103554", "No legitimate full copy opened; sampling density and tilled-versus-flat result are unverified. Same authors' conference abstract is stubbs21", "could_not_open"),
    ("wilson14", "https://researchcommons.waikato.ac.nz/handle/10289/8967", "Repository offline or 403; figures taken from icef21, llnl24 and gazz23", "could_not_open"),
    ("kelemen20", "https://doi.org/10.1016/j.chemgeo.2020.119628", "Only search-result abstract seen, not used for numbers", "could_not_open"),
    ("icef21", "https://www.osti.gov/servlets/purl/1829577", "Carbon Mineralization Roadmap draft (Sandalow, Kelemen, Power, Wilson et al.), chapter 5 and Table 1", "opened"),
    ("llnl24", "https://netl.doe.gov/sites/default/files/netl-file/24CM/24CM_CTS2_8_Schmidt.pdf", "King City project slides: fluxes, area, brucite, tilling plan", "opened"),
    ("gsa25", "https://studio.m-anage.com/gsa/2025CD/webprogram/Paper409758.html", "Abstract 35-3: 1.03 and 1.24 kg CO2/m2/y; no tilling result", "opened"),
    ("bullock21", "https://www.frontiersin.org/articles/10.3389/fclim.2021.694175/pdf", "Abstract, results, discussion", "opened"),
    ("bullock22", "https://ora.ox.ac.uk/objects/uuid:eab60094-29ff-41f9-8002-048496b646ce/files/rdb78tc58f", "Accepted manuscript: abstract, section 3.4, Tables 3 and 4", "opened"),
    ("e360", "https://e360.yale.edu/features/asbestos-mine-tailings-carbon-removal-baie-verte", "Arca claims, North American capacity estimate", "opened"),
    ("sbiz25", "https://sustainablebiz.ca/arca-microsoft-inks-deal-to-remove-300000-tonnes-of-co2", "Arca: 25 t CO2/ha/y claim; cost not disclosed", "opened"),
    ("betakit26", "https://betakit.com/arca-secures-84-million-usd-carbon-removal-deal-for-its-first-quebec-project/", "US$84M, about 171,000 t, 24,000 t/y design", "opened"),
    ("fpx21", "https://canadianminingjournal.com/news/fpx-nickel-tests-potential-carbon-neutral-operation-at-baptiste", "5.8 g/kg over 83 days, 12 cm churning. The 24-day 2 vs 1 g/kg split was seen only in a search excerpt", "opened"),
    ("baptpfs", "https://minedocs.com/25/Baptiste-PFS-10182023.pdf", "NI 43-101 prefeasibility study, Tables 21-5 and 21-17", "opened"),
    ("mrnf", "https://mrnf.gouv.qc.ca/en/quebec-mines/program/asbestos-mine-tailings-former-sites-perspectives/", "Over 800 Mt of tailings, 15-25% Mg", "opened"),
    ("renforth19", "https://www.nature.com/articles/s41467-019-09475-5.pdf", "Capacities, production, cost discussion", "opened"),
    ("pullin19", "https://eprints.whiterose.ac.uk/id/eprint/148854/16/acs.est.9b01265.pdf", "Abstract, Table 3, 3.6% carbonated", "opened"),
    ("mayes18", "https://eprints.whiterose.ac.uk/132184/1/Mayesetal%202018%20EST%20-%20Atmospheric%20CO2%20sequestration%20in%20iron%20and%20steel%20slag%20%281%29.pdf", "281-2,890 t CO2 since 1980; capacity", "opened"),
    ("foteinis23", "https://doi.org/10.1021/acs.est.3c03757", "Consett multiproxy paper, PubMed Central PMC10324310: 2.7-3.5 t C/y, 80% atmospheric", "opened"),
    ("riley20", "https://ore.exeter.ac.uk/repository/handle/10871/122667", "UK legacy slag stock; not used for numbers", "could_not_open"),
    ("usgs25", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-iron-steel-slag.pdf", "Slag production, prices", "opened"),
    ("usgsstone", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-stone-crushed.pdf", "Crushed stone $17.50/t", "opened"),
    ("icsoba25", "https://icsoba.org/assets/files/publications/2025/Papers/BR01%20-%20Bauxite%20Residue%20CO2%20Mineral%20Sequestration%20Assessment.pdf", "12 kg/t; passive rate close to negligible", "opened"),
    ("niu25", "https://essd.copernicus.org/articles/17/2231/2025/essd-17-2231-2025.pdf", "Cement uptake 0.83-0.84 Gt in 2023, demolition and kiln dust included", "opened"),
    ("xi16", "https://doi.org/10.1038/ngeo2840", "Not opened; niu25 is the later update by the same approach", "could_not_open"),
    ("mcdermott24", "https://groups.google.com/g/CarbonDioxideRemoval/c/ry-C59UTvDg", "Posted abstract of doi 10.1016/j.apgeochem.2024.106056", "opened"),
    ("scot25", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2025.1606574/full", "Field removal and Table 5 of other trials (read through a page-summary tool)", "opened"),
    ("vineyard25", "https://api.unil.ch/iris/server/api/core/bitstreams/39e2c765-969a-4087-ae0a-698fc7c763dd/content", "doi 10.1021/acs.est.5c09820: 100 +/- 30 kg CO2/ha/y", "opened"),
    ("soil26", "https://soil.copernicus.org/articles/12/421/2026/soil-12-421-2026.pdf", "Abstract: no significant realised removal", "opened"),
    ("maxbauer26", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2025.1657058/full", "Slag signal on acid soil, none for basalt (page-summary tool)", "opened"),
    ("buck22", "https://ora.ox.ac.uk/objects/uuid:1fd3be9d-9760-49dd-9058-90e566572dce/files/rp8418n968", "5- to 25-fold slower than models", "opened"),
    ("beer24", "https://arxiv.org/pdf/2307.05343", "Preprint: 15.4 +/- 4.1 t/ha over 4 y. The published 10.5 t/ha potential figure was seen only in a search excerpt", "opened"),
    ("beer20", "https://eprints.whiterose.ac.uk/id/eprint/163140/8/Beerling", "Accepted manuscript: cost ranges", "opened"),
    ("strefler18", "https://iopscience.iop.org/article/10.1088/1748-9326/aaa9c4/pdf", "Rates, $60 and $200/t, transport $0.05/t-km, grinding energy", "opened"),
    ("mcqueen20", "https://www.nature.com/articles/s41467-020-16510-3.pdf", "Abstract, Tables 1-5", "opened"),
    ("wisc25", "https://farms.extension.wisc.edu/files/2026/08/Custom-Rates-for-2025-Wisconsin-Farm-Operations.pdf", "Table 1: field cultivating $18.82/acre", "opened"),
    ("ky24", "https://agecon.ca.uky.edu/sites/agecon.ca.uky.edu/files/CustomMachineryRatesApplicableKentucky%282024%29.pdf", "Lime application $7.00-10.50/t; with lime and delivery $24.50-37.50/t", "opened"),
    ("csu26", "https://agsci.colostate.edu/soiltestinglab/price-list/", "Total, organic and inorganic carbon $27.50 per sample", "opened"),
    ("gazz23", "https://papers.acg.uwa.edu.au/d/2315_094_Gazzetti/094_Gazzetti.pdf", "Table of field rates: Mount Keith 2.4, Diavik about 0.4 kg CO2/m2/y", "opened"),
    ("stubbs21", "https://goldschmidtabstracts.info/2021/4858.pdf", "Lab fluxes: kimberlite 0.87, 10% brucite in sand 2.94 kg CO2/m2/y", "opened"),
    ("frontier26", "https://carboncredits.com/frontier-signs-84m-carbon-removal-deal-with-canadian-climate-tech-company-arca/", "Frontier estimate $80-120/t eventual; 10-20x at BHP demonstration (company claim)", "opened"),
    ("trellis", "https://trellis.net/article/mining-waste-carbon-removal/", "Arca estimate: churning adds 60 t CO2/acre/y at Mount Keith", "opened"),
    ("bond911", "https://www.911metallurgist.com/blog/table-of-bond-work-index-by-minerals", "Basalt 18.9 kWh/t", "opened"),
]


def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        csv.writer(f).writerows(rows)


write("ledger.csv", [LEDGER_H] + L)
write("supply_curve.csv", SUPPLY)
write("tranches.csv", [["tranche", "usd_low", "usd_high", "mt_low", "mt_high", "evidence_class", "basis"]]
      + [[r[0], r[1], r[2], round(r[3], 3), round(r[4], 3), r[5], r[6]] for r in TR])
write("sources.csv", [["key", "url", "what_was_read", "date_opened", "status"]]
      + [[k, u, w, "2026-12-31", s] for k, u, w, s in SRC])
write("results.csv", [["quantity", "value", "unit", "tag", "note"]] + OUT)
