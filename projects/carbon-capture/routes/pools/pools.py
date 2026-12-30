#!/usr/bin/env python3
"""Waste acetylene-lime slurry in shallow open pools: uptake, water and cost per net tonne.
Stdlib only, deterministic. Run from this folder: python3 -B pools.py
Writes cases.csv (every case, line by line) and ledger.csv. sources.csv is kept by hand.
Tags in comments: S opened source, N sibling note, D derived, A assumed, U unverified."""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
YR, M, CRF = 3.156e7, 0.04401, 0.075

# ---------------------------------------------------------------- uptake
OH, K, D_CO2, CSTAR = 0.042, 4460., 1.49e-9, 0.0190   # mol/L, L/mol/s, m2/s, mol/m3 at 15 C, N (../minerals/leachate check; constants recalled there)
C_AIR = 420e-6 * 101325 / (8.314 * 288.15)            # mol/m3
V_AIR = 0.003                                          # m/s air-side transfer, A (light wind over open water)
film = CSTAR * math.sqrt(K * OH * D_CO2)               # mol/m2/s, water side only
both = 1 / (1 / film + 1 / (V_AIR * C_AIR))            # with air-side resistance in series
t_ha = lambda f: f * M * YR / 1000 * 1e4
FILM, FAV = t_ha(film), t_ha(both)
RACEWAY = 10 * 365.25 * 44.01 / 12.011 / 1e6 * 1e4     # S osti: "approaching 10 g C/m2-day at pH 12", no calcite, 1 acre
FLAT = 6.                                              # N Hownsgill flat calcite-forming wetland 0.6 kg/m2/y, water weaker than lime water
SEASON, SKIN = .75, .60                                # A frost and cold; calcite skin and blanket between rakings
CEN = FAV * SEASON * SKIN
# the bed: hydroxide must diffuse up through settled calcite
D_OH, POR = 1.8e-9, 0.60                               # A diffusivity of dissolved lime; porosity of settled calcite
DEFF, OHM = D_OH * POR ** 1.5, OH * 1000
delta_water = D_OH * OHM / (2 * both)                  # still water depth that can just feed the surface
L_calcite = DEFF * OHM / (2 * both)                    # calcite blanket that can just feed it
days_blanket = L_calcite * 2710 * (1 - POR) / .10009 / both / 86400
B = 2 * (DEFF * OHM / 2) * .10009 / (2710 * (1 - POR)) # L^2 = B t
first_year = math.sqrt(B * YR) * 2710 * (1 - POR) * .4397 * 10        # t CO2/ha in one unstirred year
WIND = .05 / 3600 * OHM / (2 * both)                   # S osti kL 0.05-0.10 m/h; hydroxide supply over need when stirred

# ---------------------------------------------------------------- lime, solids, water
CAP, CONV = .45, .88                                   # t CO2 per dry t (N 0.42-0.48); conversion U (Morales abstract, "up to")
LIME = 1 / (CAP * CONV)                                # dry t per t CO2
SOLIDS = LIME + 1 * (1 - 18.015 / 44.01)               # solid left per t CO2: CO2 taken up, water of Ca(OH)2 released
RHO = 2710 * (1 - POR) / 1000                          # t/m3 settled product
EVAP = .7 * 3.0251 - .161                              # m/y: pan 3,025 mm and rain 161 mm N (../evidence/carbide_sites); 0.7 pan factor A
def slurry_water(s): return LIME * (1 - s) / s         # m3 per t CO2 at solids fraction s

# ---------------------------------------------------------------- cost
def puro(q): return 1.13 * 4 * (.9 / 4) ** min(1, max(0, math.log10(q / 1e5)))      # N
# Plant-cost index to 2025 (../basis/README.md, ../basis/indices.csv): CEPCI 807.7 (2025) / 541.7 (2016), chained before 2016 with
# the machinery producer price index WPU114 (2016 = 228.0) [N; chaining A]
WPU = {2004: 160.1, 2005: 168.6, 2014: 222.8}
def to2025(year): return 807.7 / 541.7 * 228.0 / WPU[year]
ACRE = 4046.86
LINED_DOC = 1e5 / ACRE * to2025(2004)                  # S waterworld, low end of $100,000-200,000 an acre, no land; source year 2004, x2.12 (../basis/README.md)
LINED_MIN = 32000 / ACRE * to2025(2014)                # N ../inplace (DOE algae pond slides); source year 2014 (A, from the slides' cost tables), x1.53 (../basis/README.md)
LINED_FULL = 114000 / ACRE * to2025(2014)              # N same slides, fully lined; source year 2014 (A), x1.53 (../basis/README.md)
CASES = {}
def case(name, **p):
    """per hectare and year, then per net tonne"""
    q = dict(area=5000); q.update(p); up, A = q["up"], q["area"]
    net = up * (1 - q["base"]) * (1 - q["em"])
    life = 1.0 / (up / 1e4 * SOLIDS / RHO); life = min(life, 25)      # A 1 m usable depth, at most 25 years
    sink = CRF / ((1 + CRF) ** life - 1)
    pump_kwh = LIME / q["solids"] * 9.81 * q["head"] / 3.6 / .6 / 1000
    rows = {
        "pond: earthworks and any liner": q["pond"] * 1e4 * CRF,
        "slurry distribution pipes": q["pipe"] * 1e4 * CRF,
        "upkeep of pond and pipes": q["upkeep"] * (q["pond"] + q["pipe"]) * 1e4,
        "land": q["rent"],
        "pumping power": pump_kwh * q["kwh"] * up,
        "crust breaking and raking": q["passes"] * q["pass_usd"],
        "make-up water": max(0, q["evap"] * 1e4 - q["credit"] * slurry_water(q["solids"]) * up) * q["water"],
        "closure and cover, sinking fund": q["cover"] * 1e4 * sink,
        "staff, site monitoring, sampling": q["staff"] / A + q["per_ha"]}
    sub = sum(rows.values()); rows["overhead and insurance"] = q["ovh"] * sub
    line = {k: v / net for k, v in rows.items()}; line["registry fee"] = puro(net * A)
    tot = sum(line.values())
    CASES[name] = dict(lines=line, total=tot, up=up, net=net, factor=net / up, scale=net * A / 1e6, life=life, area=A,
        ha_per_kt=1000 / net, evap_m3=q["evap"] * 1e4 / up, p=q, perha=sum(rows.values()))
    return CASES[name]
FAVP = dict(up=FAV, base=.05, em=.03, pond=.5, pipe=.30, upkeep=.01, rent=40, solids=.12, head=10, kwh=.05, passes=4, pass_usd=38,
    evap=0, credit=1, water=.05, cover=.5, staff=.65e6, per_ha=90, ovh=.10)
# A unless said: pond $0.5/m2 (U: undated $2,100/acre excavated fish pond); pipe N ../minerals/leachate low; rent, pass, staff N reconcile_lime
CENP = dict(up=CEN, base=.12, em=.05, pond=LINED_MIN, pipe=.92, upkeep=.02, rent=400, solids=.10, head=20, kwh=.08, passes=12, pass_usd=93,
    evap=0, credit=0, water=.30, cover=5., staff=1.5e6, per_ha=270, ovh=.15)
ARID = dict(evap=EVAP)
DOCP = dict(CENP, **ARID, up=FLAT, base=.25, pond=LINED_DOC, rent=50, water=.30, pass_usd=66)
case("documented-worst, arid", **DOCP)
case("documented liner price at central uptake, arid", **dict(DOCP, up=CEN, base=.12))
case("central, humid", **CENP)
case("central, arid", **dict(CENP, **ARID, rent=50))
case("central, arid, full liner", **dict(CENP, **ARID, rent=50, pond=LINED_FULL))
case("favorable, humid, unlined", **FAVP)
case("favorable, arid, unlined", **dict(FAVP, **ARID))
case("favorable, humid, minimal liner", **dict(FAVP, pond=LINED_MIN))
case("favorable, humid, liner to the Chinese Class II rule at $5/m2", **dict(FAVP, pond=5.))
case("favorable, humid, 25,000 ha", **dict(FAVP, area=25000))
case("favorable, humid, 1,000 ha (about 0.1 Mt/y)", **dict(FAVP, area=1000))
case("favorable, humid, no crust breaking", **dict(FAVP, passes=0))
case("favorable, humid, pond and pipes free", **dict(FAVP, pond=0, pipe=0))
case("favorable, humid, half the uptake", **dict(FAVP, up=FAV / 2))
case("PAPER CASE: favorable, 25,000 ha, pond and pipes free", **dict(FAVP, area=25000, pond=0, pipe=0))
case("central, humid, unlined at $1/m2", **dict(CENP, pond=1.))
F = CASES["favorable, humid, unlined"]
# a deep pond the plant would otherwise build: 3 m deep (A), 0.5 t dry lime per m3 settled (A); pools take lime for 25 years
CREDIT = FAV / 1e4 * LIME * 25 / (3 * .5)              # m2 of deep pond avoided per m2 of pool, ignoring its later date
case("favorable, humid, unlined, avoided deep pond credited", **dict(FAVP, pond=.5 * (1 - CREDIT), cover=.5 * (1 - CREDIT)))
case("favorable, humid, $5/m2 liner, avoided deep pond credited", **dict(FAVP, pond=5 * (1 - CREDIT), cover=.5 * (1 - CREDIT)))

# earlier paper case, rebuilt from ../challenge, then corrected one group at a time
v_old = 159.1
def old(up, cap, handling, mrv, ov, net): return ((cap * CRF * 1e4 / up + handling + mrv) * (1 + ov)) / net
OLD = old(v_old, .25, .3, .52, .10, .97 * .85)
steps = [("earlier paper case, no published fee", OLD)]
cur = dict(FAVP, up=v_old, base=.15, pond=.25, pipe=0, upkeep=0, rent=0, passes=0, cover=0, staff=0, per_ha=0)
def step(label, **ch):
    cur.update(ch); c = case("_", **cur); CASES.pop("_"); steps.append((label, c["total"] + extra[0])); return c
adj = .3 * 1.1 / (.97 * .85)
extra = [adj]                                          # old lump for labor, pumping and crust breaking, kept until replaced
cur_mrv = .52 * v_old; step("published registry fee (0.67 Mt/y)", per_ha=cur_mrv)
step("uptake with air-side resistance at 15 C, baseline 5%", up=FAV, base=.05, per_ha=.52 * FAV)
step("dikes and grading at $0.5 instead of $0.25/m2, upkeep", pond=.5, upkeep=.01)
step("pipes to spread the slurry over the pools", pipe=.30)
extra[0] = 0; step("crust breaking four times a year instead of a $0.3 lump", passes=4)
step("land", rent=40); step("closure cover", cover=.5)
step("staff, monitoring and sampling at the reconciled lime rate", staff=.65e6, per_ha=90)
assert abs(steps[-1][1] - F["total"]) < 1e-9

# thresholds at favorable inputs
def need_up(target, **ch):
    lo, hi = 10., 5000.
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if case("_", **dict(FAVP, up=mid, **ch))["total"] > target else (lo, mid)
    CASES.pop("_"); return hi
def max_pond(target):
    lo, hi = -5., 50.
    for _ in range(80):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if case("_", **dict(FAVP, pond=mid))["total"] < target else (lo, mid)
    CASES.pop("_"); return lo
N10C = need_up(10, pond=.5 * (1 - CREDIT), cover=.5 * (1 - CREDIT))    # credit held at its value for the film uptake
N5, N10, P5, P10 = need_up(5), need_up(10), max_pond(5), max_pond(10)

# ---- second-session check: flux into flat clean lime water, derived separately; all constants recalled [U]
def flux(T_C, kh, d_w, oh, kg):                        # kh mol/L/atm, d_w m2/s, oh mol/L, kg m/s air side (None = no air resistance)
    T = 273.15 + T_C; k = 10 ** (11.895 - 2382 / T) * 1.06      # CO2 + OH-, Pohorecki-Moniuk form, with ionic correction
    water = kh * 1000 * 420e-6 * math.sqrt(k * oh * d_w)
    air = 101325 * 420e-6 / (8.314 * T)
    return t_ha(water if kg is None else 1 / (1 / water + 1 / (kg * air)))
TEMPS = {10: (.0524, 1.27e-9, .043), 15: (.0455, 1.49e-9, .042), 25: (.0340, 1.91e-9, .041), 30: (.0299, 2.17e-9, .039)}
FLUX = {t: [flux(t, *v, kg) for kg in (.003, .006, None)] for t, v in TEMPS.items()}
def gC(g): return g * 365.25 * 44.01 / 12.011 / 100     # g C/m2/day to t CO2/ha/y
POND = (gC(9), gC(13), gC(21))                          # S osti slide 11, 1-acre pond points at pH 12.3-12.6, read off the chart
CASCADE = 147 * .4397 * 365.25 / 100                    # S Mayes 2018 Table 1, Howden Burn median 147 g CaCO3/m2/day
# published pond cost formula: S TWDB report (Mickley 2006), 100 acres, 3 ft dike, contingency 1 (A); source year 2005 (A), x2.02 to 2025 (../basis/README.md)
def mickley(mil): return (5406 + 465 * mil + .931 * 1000 + 217.5 * 3) * (1 + .155 * 3 / 10) / ACRE * to2025(2005)
EARTH, GEO = mickley(0), mickley(60)
case("check: documented, humid, lined", **dict(DOCP, evap=0))
case("check: documented, humid, unlined at published earthworks", **dict(DOCP, evap=0, pond=EARTH))
case("check: documented, arid, unlined at published earthworks", **dict(DOCP, pond=EARTH))
case("check: central, arid, unlined at $1/m2", **dict(CENP, **ARID, rent=50, pond=1.))
case("check: favorable, humid, unlined, published earthworks", **dict(FAVP, pond=EARTH))
case("check: favorable, arid, unlined, published earthworks", **dict(FAVP, **ARID, pond=EARTH))
case("check: favorable, arid, cheapest lined pond", **dict(FAVP, **ARID, pond=LINED_MIN))
case("check: favorable, humid, published geomembrane pond", **dict(FAVP, pond=GEO))
case("check: favorable, arid, published geomembrane pond", **dict(FAVP, **ARID, pond=GEO))
CEIL = 5000 * .22 / CASES["favorable, humid, unlined"]["scale"]
case("check: favorable, humid, unlined, at the 0.22 Mt ceiling", **dict(FAVP, area=CEIL))
case("check: favorable, humid, unlined, uptake 174 (pond mean at pH 12.5)", **dict(FAVP, up=POND[1]))
case("check: favorable, humid, unlined, uptake 281 (highest single pond point)", **dict(FAVP, up=POND[2]))
# spray: extra surface bought with pumping energy; drop size, fall time and head are A
def spray(d, t, head):
    m3_per_t = 1e6 / 44.01 / (both * 6 / d * t)
    return m3_per_t * 1000 * 9.81 * head / .6 / 3.6e6
SPRAY = (spray(1e-3, 1.5, 10), spray(2e-4, 3, 30))     # kWh per t CO2
NEED_EARTH = need_up(10, pond=EARTH)

# ---------------------------------------------------------------- output
def w(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        c = csv.writer(f, lineterminator="\n"); c.writerow(head); c.writerows(rows)
if __name__ == "__main__":
    print(f"film, water side only {FILM:.0f}; with air side {FAV:.0f}; central {CEN:.0f}; raceway pH 12 {RACEWAY:.0f}; flat wetland {FLAT:.0f} t CO2/ha/y")
    print(f"hydroxide feed: still water up to {delta_water*1000:.1f} mm; calcite blanket up to {L_calcite*1000:.1f} mm, reached in {days_blanket:.0f} days; stirred water supplies {WIND:.0f} times the need")
    print(f"unstirred bed: {first_year:.0f} t/ha in year 1, average {first_year/math.sqrt(5):.0f} over 5 years")
    for d in (.1, 1.):
        c = d * .5 * CAP * CONV * 1e4        # 0.5 t dry lime per m3 settled, A
        print(f"{d} m settled lime holds {c:.0f} t CO2/ha: {c/FAV:.1f} y favorable, {c/CEN:.1f} central, {(c/first_year)**2:.0f} unstirred")
    print(f"lime {LIME:.2f} dry t and product {SOLIDS:.2f} t per t CO2; product layer {FAV/1e4*SOLIDS/RHO*1000:.0f} / {CEN/1e4*SOLIDS/RHO*1000:.0f} mm/y")
    print(f"net evaporation {EVAP:.2f} m/y = {EVAP*1e4/FAV:.0f} / {EVAP*1e4/CEN:.0f} m3/t; slurry brings {slurry_water(.12):.0f} at 12%, {slurry_water(.06):.0f} at 6% solids")
    print(f"slow stirring at 0.1 W/m2 (A): {.1*8.766/FAV*1e4:.0f} kWh/t = ${.1*8.766/FAV*1e4*.05:.1f}/t")
    print(f"deep-pond baseline: 15% less 2% CaCO3 by weight = {.13*.4397*1000:.0f} kg CO2/t = {.13*.4397/(CAP*CONV):.0%} of usable uptake")
    print(f"Wuhai landfill flow 0.56 Mt/y: {0.56/LIME:.2f} Mt CO2/y gross, {0.56/LIME*1e6/FAV:.0f}-{0.56/LIME*1e6/CEN:.0f} ha")
    print(f"California plant, 2,300 gal/day at 10% solids (A): {2300*3.785e-3*365*.1:.0f} t dry lime = {2300*3.785e-3*365*.1/LIME:.0f} t CO2/y")
    print(f"needed uptake at favorable costs: $5 {N5:.0f}, $10 {N10:.0f} t/ha/y; pond allowance at $5 {P5:.2f}, at $10 {P10:.2f} $/m2")
    print(f"uptake needed for $10 with that credit: {N10C:.0f} t/ha/y")
    print(f"deep pond avoided per m2 of pool over 25 years: {CREDIT:.2f} m2")
    print("\nCheck: flat clean lime water, t/ha/y at air-side 3 mm/s, 6 mm/s, none")
    for t, v in FLUX.items(): print(f"  {t} C  " + "  ".join(f"{x:.0f}" for x in v))
    print(f"measured 1-acre pond at pH 12.3-12.6: {POND[0]:.0f}-{POND[2]:.0f}, middle {POND[1]:.0f}; cascading slag stream median {CASCADE:.0f}")
    print(f"published pond formula: unlined ${EARTH:.2f}/m2, 60 mil geomembrane ${GEO:.2f}/m2; $10 uptake at that earthworks {NEED_EARTH:.0f}")
    print(f"area at 0.22 Mt/y: {CEIL:.0f} ha; spray pumping {SPRAY[1]:.0f}-{SPRAY[0]:.0f} kWh/t = ${SPRAY[1]*.05:.0f}-{SPRAY[0]*.05:.0f}/t in power alone")
    print("\nBridge from the earlier figure")
    for a, b in steps: print(f"  {a:<62}{b:6.2f}")
    print("\nCases")
    for n, c in CASES.items(): print(f"  {n:<62}{c['total']:9.1f}  net {c['net']:.0f} t/ha  factor {c['factor']:.2f}  {c['scale']:.2f} Mt/y  life {c['life']:.0f} y")
    for n in ("favorable, humid, unlined", "favorable, arid, unlined", "central, humid", "central, arid"):
        print("\n " + n)
        for k, v in CASES[n]["lines"].items(): print(f"    {k:<40}{v:8.2f}")
    keys = list(F["lines"])
    w("cases.csv", ["case", "area_ha", "gross_t_co2_ha_y", "net_factor", "net_mt_per_y", "fill_life_y", "net_evaporation_m3_per_gross_t"] + [k + " $/net t" for k in keys] + ["total_usd_per_net_t"],
      [[n, c["area"], f"{c['up']:.1f}", f"{c['factor']:.3f}", f"{c['scale']:.3f}", f"{c['life']:.1f}", f"{c['evap_m3']:.0f}"] + [f"{c['lines'][k]:.2f}" for k in keys] + [f"{c['total']:.2f}"] for n, c in CASES.items()]
      + [["bridge: " + a, "", "", "", "", "", ""] + [""] * len(keys) + [f"{b:.2f}"] for a, b in steps])
    HEAD = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    INC = "earthworks; liner where named; slurry pipes; upkeep; land; pumping; crust breaking; make-up water in arid cases; closure; staff and sampling; overhead; published registry fee; baseline; energy emissions"
    MISS = "no site; uptake on lime slurry unmeasured; overflow treatment and storm storage; dust when dry; wildlife deterrence; permits; loss of any cement or desulfurization use; freezing"
    YEAR = "2025 (undated $0.5/m2 earthworks and study assumptions read as 2025)"
    led = []
    for n in ("documented-worst, arid", "central, humid", "central, arid", "favorable, humid, unlined", "favorable, arid, unlined", "favorable, humid, minimal liner"):
        c = CASES[n]; un = "unlined" in n
        led.append(["pools", "lime slurry in shallow pools, " + n, "AI calculation", YEAR, f"{c['total']*c['factor']:.1f}", f"{c['factor']:.2f}", f"{c['total']:.1f}", f"{c['total']:.1f}", "A", f"{c['scale']:.2f}", INC,
            ("liner (Chinese Class II rule requires one); " if un else "") + MISS, "area cost against a surface-limited uptake; no verified idle slurry supply", "osti_pond;miit2010;gb18599;waterworld;patent6310129;n_leachate;n_reconcile_lime;n_sites", "D on A"])
    c = CASES["PAPER CASE: favorable, 25,000 ha, pond and pipes free"]
    led.append(["pools", "PAPER CASE: favorable, humid, 25,000 ha, pond and pipes paid by others", "PAPER CASE; AI calculation", YEAR, f"{c['total']*c['factor']:.1f}", f"{c['factor']:.2f}", f"{c['total']:.1f}", "", "A", f"{c['scale']:.2f}",
        "land; pumping power; crust breaking; closure; staff and sampling; overhead; published registry fee; baseline", "earthworks; liner; slurry pipes; upkeep; site; about 7 Mt of dry lime a year; " + MISS, "paper only: no plant would build 250 km2 of pools for its own use", "n_reconcile_lime", "D on A"])
    led.append(["pools", "PAPER CASE (superseded): earlier shallow-pool figure rebuilt", "PAPER CASE; AI calculation", "2025 (nominal: superseded figure on assumed prices, not restated)", f"{OLD*.8245:.1f}", "0.82", f"{OLD:.1f}", "", "A", "1 (assumed)",
        "dikes at $0.25/m2; $0.3 lump for labor, pumping and crust; lean monitoring; overhead",
        "liner; slurry pipes; land; closure cover; published registry fee; crust breaking; upkeep; site staff; air-side resistance; make-up water; permits; overflow treatment; site; measured uptake", "paper only", "n_challenge", "D on A"])
    for n in ("check: favorable, humid, unlined, published earthworks", "check: favorable, humid, unlined, uptake 174 (pond mean at pH 12.5)"):
        c = CASES[n]
        led.append(["pools", "lime slurry in shallow pools, " + n, "AI calculation", YEAR, f"{c['total']*c['factor']:.1f}", f"{c['factor']:.2f}", f"{c['total']:.1f}", "", "A", f"{c['scale']:.2f}", INC,
            "liner (Chinese Class II rule requires one); " + MISS, "paper only" if c['total'] < 10 else "earthworks price", "osti_pond;twdb_ponds", "D on A"])
    for r in led:
        if float(r[6]) <= 5 or "superseded" in r[1]: r[11] = "PAPER CASE, missing: " + r[11]
    w("ledger.csv", HEAD, led)
