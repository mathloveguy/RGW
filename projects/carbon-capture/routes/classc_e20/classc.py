#!/usr/bin/env python3
"""Short-lived storage (CLASS C, decades only) on land that keeps producing or has no production.

Standard library, no network, deterministic (seed 20261231, 200,000 draws per route), about a minute.
Writes routes.csv, inputs.csv, levers.csv, needs.csv, programmes.csv, supply.csv, renewal.csv, ledger.csv
and, added by the independent check, floor.csv, swings.csv and decisions.csv. sources.csv is by hand.
Tags: [S] read in source, [D] derived, [A] assumed, [N] sibling note, [U] recalled or search extract only.
Same accounting convention as ../forest_design: costs and tonnes discounted at 7.5 %, 30 years, only
carbon still standing at year 30 counts. 2025 US dollars per net tonne of CO2.
"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
exp, log, INF = math.exp, math.log, math.inf
N, SEED, R, LEVY = 200_000, 20261231, 0.075, 0.23
CO2 = 44 / 12
V = 1 / (1 + R)

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    return "0" if x == 0 else format(float(f"{x:.{n}g}"), "g")
def write(name, head, rs):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rs)

# growth timing: forest note's tree shape (slow start, slower after year 20); soil stops after year 20 [A]
_s = [.5, .7, .9] + [1.15] * 17 + [.85] * 10
TREE = [s * 30 / sum(_s) for s in _s]
SOIL = [1.0] * 20 + [0.0] * 10
PV_G = {k: sum(q * V ** y for y, q in enumerate(s, 1)) for k, s in (("tree", TREE), ("soil", SOIL))}
TOT_G = {"tree": sum(TREE), "soil": sum(SOIL)}

def annuity(h, col):
    """Sum over years 1-30 of (share still enrolled) x discount, and share still standing at year 30."""
    keep = 1 - h
    def geo(k, a, b):                       # sum_{y=a..b} k^(y-a) V^y
        q = k * V
        return V ** a * (b - a + 1) if abs(1 - q) < 1e-12 else V ** a * (1 - q ** (b - a + 1)) / (1 - q)
    if not col: return geo(keep, 1, 30), keep ** 30
    k2 = 1 - min(.5, h + .10)
    head = geo(keep, 1, col - 1) if col > 1 else 0.0
    return head + keep ** (col - 1) * geo(k2, col, 30), keep ** (col - 1) * k2 ** (31 - col)

# ---------------------------------------------------------------- one route, one draw
# prog_* = paid by the programme on ALL enrolled land; farm_* = farmers' own costs, charged only on the
# share that would not have happened anyway (they would bear the rest without the programme).
def hectare(p, shape):
    """(present value of cost, discounted net tonnes standing at year 30, undiscounted tonnes) per ha enrolled."""
    once = p["prog_once"] * (1 + p["ovh"])
    if p["refused"]: return once * .25, 0.0, 0.0
    add = 1 - p["s"]
    a, end = annuity(p["h"], p["col"])
    first10 = sum(V ** y for y in range(1, 11))
    cost = once * V + add * p["farm_once"] * V
    cost += (p["prog_year"] * (1 + p["ovh"]) + p["mrv"]) * a + p["prog_early"] * (1 + p["ovh"]) * first10
    cost += add * (p["days"] * p["wage"] + p["farm_year"]) * a
    rate = 0.0 if p["zero"] else p["rate"]
    net_rate = CO2 * rate * p["success"] - p["ch4"] * p["success"]
    nf = add * (1 - p["leak"]) * (1 - p["life"])
    t = net_rate * end * nf
    tons = t * PV_G[shape]
    cost += LEVY * max(tons, 0.0)
    return cost, tons, t * TOT_G[shape]

# ---------------------------------------------------------------- inputs
# spec: ("tri", low, high, mode) or ("ln", median, ratio of 95th to 5th percentile, cap) or ("fix", v)
T = lambda lo, mode, hi: ("tri", lo, hi, mode)
L = lambda med, ratio, cap: ("ln", med, ratio, cap)
Z = ("fix", 0.0); ONE = ("fix", 1.0)
BASE = dict(prog_once=Z, prog_year=Z, prog_early=Z, farm_once=Z, farm_year=Z, days=Z, wage=Z, mrv=Z,
            ovh=Z, success=ONE, ch4=Z, life=("fix", .02))
def route(**k): d = dict(BASE); d.update(k); return d
# good = which end of each range is favourable: +1 high is good, -1 low is good
GOOD = dict(rate=1, success=1, s=-1, leak=-1, h=-1, prog_once=-1, prog_year=-1, prog_early=-1, farm_once=-1,
            farm_year=-1, days=-1, wage=-1, mrv=-1, ovh=-1, ch4=-1, life=-1)

ROUTES = {
 "fmnr": dict(name="farmer-managed regeneration on cropland, Sahel (class C, decades only)",
   deploy="Both Ends and partners, 140,000 ha in Niger, Burkina Faso, Senegal, 2018-2024 [S]", ha=140_000, shape="tree",
   zero=.10, refuse=.05, collapse=.15, doc=True,      # wage: FEWS NET Niger 1,500-2,000 CFA a day [S] at 600 CFA/USD [U]
   p=route(rate=L(.35, 10, 1.5), s=T(.2, .5, .85), leak=T(0, .05, .2), h=L(.02, 9, .25), prog_once=T(45, 57, 120),
           prog_year=T(0, 1, 4), mrv=T(1, 3, 8), days=T(10, 14, 20), wage=T(2.0, 2.9, 3.5))),
 "silvo": dict(name="trees in grazed pasture, Colombia silvopastoral project (class C, decades only)",
   deploy="World Bank / UK cattle ranching project, 38,390 ha of silvopastoral systems [S]; 27,975 ha UK plan [S]", ha=38_390, shape="tree",
   zero=.05, refuse=.10, collapse=.10, doc=True,      # ch4: extra CH4 and N2O, UK plan annex 1.32 t CO2e/ha/y at tripled stocking [S]; about 0.1 at the +15 % reported [D]
   p=route(rate=L(1.2, 9, 4.0), s=T(.05, .2, .45), leak=T(0, .05, .2), h=L(.02, 9, .25), prog_once=T(700, 1300, 2500),
           farm_year=T(10, 30, 70), mrv=T(2, 5, 10),
           ch4=T(0, .1, 1.32))),
 "agrof": dict(name="trees among crops and on boundaries, Uganda (class C, decades only)",
   deploy="Trees for Global Benefits, Uganda: 894 ha of interplanting and boundary trees monitored in 2023 [S]; the other plots are woodlots", ha=894, shape="tree",
   zero=.05, refuse=.05, collapse=.10, doc=True,
   p=route(rate=L(1.0, 9, 3.0), s=T(.2, .45, .7), leak=T(0, .08, .25), h=L(.03, 8, .25), prog_once=T(20, 50, 150),
           farm_once=T(50, 120, 250), prog_early=T(8, 35, 70), mrv=T(3, 8, 15), days=T(3, 8, 15), wage=T(1.5, 2.5, 4),
           farm_year=T(0, 15, 50))),
 "kenya": dict(name="improved cropping with trees, Kenya project at its own planned gain (class C, decades only)",
   deploy="Kenya Agricultural Carbon Project, about 45,000 ha planned [S]; 1.37 t CO2e/ha/y, trees and soil, modeled [S]", ha=45_000, shape="tree",
   zero=.10, refuse=.05, collapse=.10, doc=True,      # added by the independent check: USD 1.46 M / 45,000 ha, x1.5 to 2025 dollars [D]
   p=route(rate=L(.37, 6, 1.0), s=T(.3, .5, .8), leak=T(0, .08, .25), h=L(.03, 8, .25), prog_once=T(30, 49, 150),
           mrv=T(3, 8, 15), days=T(3, 8, 20), wage=T(1.5, 2.5, 4), farm_year=T(0, 10, 40))),
 "soil": dict(name="soil carbon on smallholder cropland (class C, decades only)",
   deploy="Kenya Agricultural Carbon Project, about 45,000 ha [S]", ha=45_000, shape="soil",
   zero=.25, refuse=.05, collapse=.10, doc=True,
   p=route(rate=L(.25, 6, .8), s=T(.3, .5, .8), leak=T(0, .10, .3), h=L(.03, 8, .25), prog_once=T(30, 50, 150),
           prog_year=T(1, 4, 10), mrv=T(3, 10, 20), days=T(3, 8, 20), wage=T(1.5, 2.5, 4), farm_year=T(0, 10, 40),
           life=T(0, .05, .15))),
 "graze": dict(name="grazing management on rangeland, northern Kenya (class C, decades only)",
   deploy="Northern Kenya Rangelands Carbon Project, about 1.9 Mha [S]; gain unmeasured, cost not found", ha=1_900_000, shape="soil",
   zero=.50, refuse=.0, collapse=.25, doc=False,
   p=route(rate=L(.15, 8, .6), s=T(0, .2, .5), leak=T(0, .2, .5), h=L(.03, 8, .25), prog_once=T(1, 4, 15),
           prog_year=T(.5, 1.5, 5), mrv=T(.2, .6, 2))),
 "mangrove": dict(name="mangrove replanting, Senegal (class C, decades only)",
   deploy="Livelihoods / Oceanium, 10,415 ha planted 2009-2012 [U area, S budget]", ha=10_415, shape="tree",
   zero=.0, refuse=.0, collapse=.10, doc=True,
   p=route(rate=L(1.8, 6, 4.5), success=T(.2, .4, .7), s=T(.2, .5, .85), leak=T(0, .02, .1), h=L(.015, 9, .25),
           prog_once=T(450, 650, 1200), farm_once=T(30, 80, 200), prog_year=T(0, 3, 10), mrv=T(3, 8, 20), ch4=T(.2, .67, 1.5))),
 "imperata": dict(name="fire protection and assisted regrowth of idle Imperata grassland, Philippines method (class C, decades only)",
   deploy="FAO-assisted Philippine method, cost per ha [S]; no programme of stated area with measured gain found", ha=10_000, shape="tree",
   zero=.05, refuse=.10, collapse=.25, doc=False,
   p=route(rate=L(2.0, 5, 4.5), s=T(.05, .2, .5), leak=T(.02, .15, .35), h=L(.03, 8, .25), prog_once=T(700, 1250, 2200),
           prog_year=T(15, 45, 100), farm_year=T(0, 30, 100), mrv=T(2, 6, 15), ovh=T(.1, .2, .45), life=T(.02, .03, .10))),
}

def draw_one(spec, rng):
    if spec[0] == "tri": return rng.triangular(spec[1], spec[2], spec[3])
    if spec[0] == "ln": return min(spec[3], spec[1] * exp(rng.gauss(0, 1) * log(spec[2]) / 3.29))
    return spec[1]
def fixed(r, kind):
    """central: modes and medians; best / worst: every input at its favourable / unfavourable end. No failures."""
    out = dict(refused=False, col=0, zero=False)
    for k, spec in r["p"].items():
        if kind == "central": v = spec[3] if spec[0] == "tri" else spec[1]
        else:
            fav = (GOOD[k] > 0) == (kind == "best")
            if spec[0] == "tri": v = spec[2] if fav else spec[1]
            elif spec[0] == "ln": v = min(spec[3], spec[1] * spec[2] ** (.5 if fav else -.5))
            else: v = spec[1]
        out[k] = v
    return out
def price(p, shape):
    c, t, _ = hectare(p, shape); return c / t if t > 1e-9 else INF

def simulate(r, hold=None, n=N):
    """hold = inputs forced to a value (levers); the random stream is unchanged by it."""
    rng = random.Random(SEED); C = Tn = Tot = 0.0; cs = []
    for _ in range(n):
        p = {k: draw_one(s, rng) for k, s in r["p"].items()}
        p["zero"] = rng.random() < r["zero"]
        p["refused"] = rng.random() < r["refuse"]
        y = rng.randint(3, 30); p["col"] = y if rng.random() < r["collapse"] else 0
        if hold: p.update(hold)
        c, t, tot = hectare(p, r["shape"]); C += c; Tn += t; Tot += tot
        cs.append(c / t if t > 1e-9 else INF)
    cs.sort(); le = lambda x: sum(v <= x for v in cs) / n
    return dict(e=C / Tn if Tn > 0 else INF, p10=cs[n // 10], med=cs[n // 2], p90=cs[9 * n // 10],
                none=sum(v == INF for v in cs) / n, le20=le(20), le30=le(30), le50=le(50), le100=le(100),
                tha=Tot / n / 30, pv=C / n)

RES = {}
for key, r in ROUTES.items():
    s = simulate(r)
    RES[key] = dict(s, worst=price(fixed(r, "worst"), r["shape"]), central=price(fixed(r, "central"), r["shape"]),
                    best=price(fixed(r, "best"), r["shape"]))
pct = lambda x: f"{100 * x:.0f}%"
write("routes.csv", ["route", "deployment", "documented_deployment_with_cost", "worst", "central", "best_defensible", "expected",
                     "p10", "median", "p90", "share_no_removal", "share_le20", "share_le30", "share_le50", "share_le100",
                     "net_t_co2_per_ha_per_y_expected", "mt_co2_per_y_on_deployment"],
      [[r["name"], r["deploy"], "yes" if r["doc"] else "no", sig(x["worst"]), sig(x["central"]), sig(x["best"]), sig(x["e"]), sig(x["p10"]),
        sig(x["med"]), sig(x["p90"]), pct(x["none"]), pct(x["le20"]), pct(x["le30"]), pct(x["le50"]), pct(x["le100"]), sig(x["tha"], 2),
        sig(x["tha"] * r["ha"] / 1e6, 2)] for k, r in ROUTES.items() for x in [RES[k]]])
rows = []
for k, r in ROUTES.items():
    for n_, s in r["p"].items():
        if s[0] == "fix": continue
        rows.append([k, n_, s[0], s[3] if s[0] == "tri" else s[1], f"{s[1]} to {s[2]}" if s[0] == "tri" else f"95th/5th ratio {s[2]}, cap {s[3]}"])
    rows += [[k, "chance of no added carbon", "weight", r["zero"], ""], [k, "chance land is never enrolled", "weight", r["refuse"], ""],
             [k, "chance of collapse (10 %/y extra loss from a random year)", "weight", r["collapse"], ""]]
write("inputs.csv", ["route", "input", "form", "mode_or_median", "range"], rows)

# ---------------------------------------------------------------- levers: what moves the expected cost most
LEV = []
for k, r in ROUTES.items():
    base = RES[k]["e"]
    fx = fixed(r, "central")
    tests = [("no unpriced farmer labour or inputs (NOT the study rule)", dict(days=0.0, farm_year=0.0, farm_once=0.0)),
             ("nothing would have happened anyway", dict(s=0.0)), ("no leakage", dict(leak=0.0)),
             ("no yearly loss or collapse", dict(h=0.0, col=0)),
             ("carbon gain known to be the central value", dict(rate=fx["rate"], zero=False)),
             ("carbon gain twice the central value, known", dict(rate=2 * fx["rate"], zero=False))]
    for lab, hold in tests:
        v = simulate(r, hold, 40_000)["e"]
        LEV.append([k, lab, sig(v), sig(base)])
write("levers.csv", ["route", "change_held_in_every_draw", "expected_usd_per_t_40000_draws", "expected_usd_per_t_200000_draws"], LEV)

# variants shown as separate rows (paper cases and claim-based readings)
def variant(key, **change):
    r = dict(ROUTES[key]); p = dict(r["p"]); p.update(change.pop("p", {})); r["p"] = p; r.update(change)
    return dict(simulate(r), central=price(fixed(r, "central"), r["shape"]))
VAR = {
 "PAPER: regeneration on wetter cropland (no costed, measured programme)": ("fmnr", variant("fmnr", p=dict(rate=L(1.0, 6, 2.5)))),
 "PAPER: farmers' labour not charged (breaks the study rule)": ("fmnr", variant("fmnr", p=dict(days=Z))),
 "PAPER: mangroves restored by tidal flow at a good site, no planting": ("mangrove", variant("mangrove", p=dict(prog_once=T(100, 250, 600), farm_once=Z, success=T(.5, .8, .95), s=T(.1, .3, .6)))),
}

# ---------------------------------------------------------------- what a test could show: gain and "would happen anyway" become known
NEED = []
for k in ("fmnr", "silvo", "agrof", "mangrove"):
    r = ROUTES[k]; rng = random.Random(SEED)
    others = []
    for _ in range(400):
        p = {n: draw_one(sp, rng) for n, sp in r["p"].items()}
        p["refused"] = rng.random() < r["refuse"]
        y = rng.randint(3, 30); p["col"] = y if rng.random() < r["collapse"] else 0
        others.append(p)
    def known(rate, s, zero):
        C = Tn = 0.0
        for p in others:
            q = dict(p, rate=rate, s=s, zero=zero); c, t, _ = hectare(q, r["shape"]); C += c; Tn += t
        return C / Tn if Tn > 0 else INF
    r2 = random.Random(SEED + 1); n = 2000; hit = 0
    for _ in range(n):
        rate, s, zero = draw_one(r["p"]["rate"], r2), draw_one(r["p"]["s"], r2), r2.random() < r["zero"]
        hit += known(rate, s, zero) <= 20
    s_mode = r["p"]["s"][3]
    lo, hi = .01, 40.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if known(mid, s_mode, False) <= 20 else (mid, hi)
    NEED.append([k, sig(r["p"]["rate"][1]), sig(hi), sig(hi * CO2, 2), s_mode, f"{100 * hit / n:.0f}%", r["p"]["rate"][3], "yes" if hi > r["p"]["rate"][3] else "no"])
write("needs.csv", ["route", "gain_median_t_c_per_ha_y", "gain_needed_for_20_t_c_per_ha_y", "same_in_t_co2", "share_would_happen_anyway_held_at",
                    "chance_a_test_of_gain_and_additionality_leaves_expected_le20", "highest_gain_in_the_assumed_range_t_c", "needed_gain_is_above_that_range"], NEED)

# ---------------------------------------------------------------- reported budgets of real programmes (partial, undiscounted, NOT the study's cost)
EUR, GBP2012 = 1.14, 1.58            # USD per unit [U, recalled]
PROG = [
 ["Both Ends FMNR, 2018-2024", "EUR 7 million external, 140,000 ha [S]", "usd_per_ha", sig(7e6 * EUR / 140_000), "no tonnes reported"],
 ["Kenya Agricultural Carbon Project (plan)", "USD 1.46 million (6 years); 1,236,373 t CO2e over 20 years, modeled [S]", "usd_per_t", sig(1.46e6 / 1_236_373), "planned cost and modeled tonnes; farmers' costs and monitoring after year 6 left out"],
 ["Trees for Global Benefits, Uganda, 2023", "USD 1,882,903 operating cost; 27,298 ha [S]", "usd_per_ha_per_y", sig(1_882_903 / 27_298), "farmers' labour and land left out; credits are forward-issued from modeled growth"],
 ["TIST Kenya, 2005-2010", "operating budget USD 1.33 million; 209,613 t CO2 reported [S]", "usd_per_t", sig((41473 + 199153 + 236661 + 340311 + 215108 + 295794) / 209_613), "validation, land and farmers' labour left out; tonnes are the programme's own"],
 ["Colombia cattle ranching project (UK plan)", "GBP 540 a hectare converted [S]", "usd2012_per_ha", sig(540 * GBP2012), "farmers' own establishment cost partly left out"],
 ["Colombia cattle ranching project (World Bank results)", "USD 37 million planned total; 1,565,026 t CO2e, mostly not removal [S]", "usd_per_t_co2e", sig(37_094_010 / 1_565_026), "avoided emissions included; not a removal cost"],
 ["Livelihoods mangroves, Senegal", "USD 4.4 million over 20 years [S]; 142,000 verified credits by 2016 [S press]", "usd_per_t", sig(4.4e6 / 142_000), "credits disputed: 18-20 % tree survival reported; budget covers 20 years"],
 ["Livelihoods mangroves, Senegal (forecast)", "USD 4.4 million; 1.5 million t over 30 years [S press]", "usd_per_t", sig(4.4e6 / 1.5e6), "forecast, not measured"],
 ["Philippine assisted regeneration method (FAO)", "USD 579 a hectare over 3 years, 166 person-days [S]", "usd_per_ha", "579", "wage USD 3 a day; no protection after year 3"],
]
write("programmes.csv", ["programme", "reported", "unit", "value", "left_out_or_warning"], PROG)

# ---------------------------------------------------------------- supply
SUP = []
for x in (20, 30, 50):
    d = [f"{k} ({sig(RES[k]['tha'] * r['ha'] / 1e6, 2)} Mt/y)" for k, r in ROUTES.items() if r["doc"] and RES[k]["e"] <= x]
    paper = [f"{k} ({sig(RES[k]['tha'] * r['ha'] / 1e6, 2)} Mt/y on {r['ha']:,} ha)" for k, r in ROUTES.items() if not r["doc"] and RES[k]["e"] <= x]
    paper += [f"{lab} [no area]" for lab, (k, v) in VAR.items() if v["e"] <= x]
    SUP.append([x, "; ".join(d) or "none", "; ".join(paper) or "none"])
write("supply.csv", ["expected_cost_at_or_below", "documented_deployments", "paper_only"], SUP)

# ---------------------------------------------------------------- 1,000 years, the renewal note's arithmetic (as restated in ../forest_design)
def renewal(first_costs):
    CURVE = [(0, 0), (5, 3.3), (10, 5.9), (15, 8.8), (20, 12.0), (25, 14.8), (30, 17.0), (35, 18.7), (40, 20.0), (50, 21.8), (60, 23.0), (80, 24.4), (100, 25.1)]
    DEF, LANDSH, PVF = 1.22, 4770 / 4910, (1 - .95 ** 30) / .05; PHYS = 30 / PVF
    def supply(p):
        for (a, x), (b, y) in zip(CURVE, CURVE[1:]):
            if p <= b: return x + (y - x) * (p - a) / (b - a)
    def avg_base(p):
        s = 0
        for (a, x), (b, y) in zip(CURVE, CURVE[1:]):
            hi = min(p, b)
            if hi <= a: break
            s += (y - x) * (hi - a) / (b - a) * (a + hi) / 2
        return s / supply(p)
    occ = lambda h: (1 - exp(-30 * h)) / (30 * h)
    F_AAA, F_BBB = -log(.8) / 100, -log(.4) / 100
    rng = random.Random(SEED); DD = []
    for _ in range(N):
        tr, ln = rng.triangular, lambda med, ratio: exp(rng.gauss(log(med), log(ratio) / 3.29))
        DD.append(dict(L=tr(1.0, 1.6, 1.15), O=tr(.10, .30, .15), mrv=ln(1.5, 20), leak=tr(.05, .40, .20), non=tr(0, .30, .10), h=min(.08, ln(.012, 8.75)), g=ln(.9, 2.8),
                       alb=tr(0, .5, .2), guard=tr(.02, .10, .04), f=exp(rng.uniform(log(F_AAA), log(F_BBB))), P=tr(45, 75, 60), redo=tr(1, 6, 3)))
    for d in DD:
        d["net"] = d["g"] * (1 - d["leak"]) * (1 - d["non"]) * exp(-30 * d["h"])
        d["k"] = DEF * d["L"] * (1 + d["O"]) * occ(d["h"]); d["m"] = d["mrv"] * d["g"]
    K, M, G = (sum(d[x] for d in DD) / N for x in ("k", "m", "net"))
    ann = lambda r, T_=1000: T_ if r < 1e-12 else (1 - exp(-r * T_)) / r
    def fund(v, d, r, b, add0):
        c0 = (b * d["k"] + d["m"]) / d["net"] + add0
        rn = b * LANDSH * DEF * d["L"] * (1 + d["O"]) / PVF / PHYS / d["g"] / ((1 - d["leak"]) * (1 - d["non"]))
        h, B = d["h"], 1 + d["h"] * 20
        if v == "rent": return B * (c0 + (rn + d["guard"]) * ann(r) + h * c0 * ann(r))
        buy = c0 + rn / .04
        return B * (buy + (d["guard"] + h * d["redo"]) * ann(r))
    BUSCH = avg_base((20 * G - M) / K); first = lambda b: (b * K + M) / G
    SUB = DD[:40_000]; WS = sum(d["net"] for d in SUB); out = []
    for lab, c in first_costs:
        for v, vl in (("rent", "rent land; losses replaced on new land"), ("regrow", "buy land; lost cover regrows in place")):
            for r in (0, .02, .03):
                hi = sum(d["net"] * fund(v, d, r, (c * G - M) / K, 0) for d in SUB) / WS
                lo = sum(d["net"] * fund(v, d, r, BUSCH, c - first(BUSCH)) for d in SUB) / WS
                out.append([lab, sig(c), vl, r, sig(min(lo, hi)), sig(max(lo, hi))])
    return out
best_doc = min((k for k in ROUTES if ROUTES[k]["doc"]), key=lambda k: RES[k]["e"])
cheapest = min(ROUTES, key=lambda k: RES[k]["e"])
first = [(f"documented: {best_doc}", RES[best_doc]["e"]), ("documented at scale: fmnr", RES["fmnr"]["e"])] + ([(f"not documented: {cheapest}", RES[cheapest]["e"])] if cheapest != best_doc else [])
RN = renewal(first)
write("renewal.csv", ["first_cost_case", "first_cost_usd_per_t", "variant", "real_interest", "fund_usd_per_t_low", "fund_usd_per_t_high"], RN)

# ---------------------------------------------------------------- ledger
HEAD = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
INC = "programme and establishment; monitoring; registry levy; farmers' labour, inputs and lost yield where listed; additionality; leakage; yearly loss; collapse; chance of no gain"
BIND = dict(fmnr="small carbon gain per hectare; farmers' labour; spread by itself", silvo="establishment cost", agrof="trees that would be there anyway; carbon gain unmeasured", kenya="small gain; farmers' labour",
            soil="small gain; monitoring and labour", graze="gain never measured", mangrove="planting failure; natural recolonisation", imperata="fire; establishment labour; no measured programme")
KEYS = dict(fmnr="ggw_brief;chomba;cardinael;luedeling;fews_niger", silvo="uk_sps_bc;cardinael;yale_sps", agrof="tgb2023;kacp_nyberg;cardinael", kenya="vi_case;kacp_salm;kacp_nyberg",
            soil="vi_case;kacp_nyberg;anu_accu;pnnl_cc", graze="mongabay_nrt;reddmonitor_nrt;grazing_au;grazing_meta", mangrove="hakai;reddmonitor_ghost;e360_mangrove;song2023", imperata="fao_anr;yassir")
L_ = []
for k, r in ROUTES.items():
    x = RES[k]
    miss = ("documented deployment; " if r["doc"] else "NOT a documented deployment; ") + "gain per hectare not measured on this deployment; assumed: share that would happen anyway, loss, leakage, collapse; albedo; nothing paid after year 30"
    if x["e"] <= 5: miss = "PAPER CASE: " + miss
    L_.append([r["name"], "expected (E20)", "AI calculation on published inputs", 2025, "", "", sig(x["e"]), sig(x["p10"]), "C",
               sig(x["tha"] * r["ha"] / 1e6, 2), INC, miss, BIND[k], KEYS[k], "D on S, U and A"])
    for kind in ("worst", "central", "best"):
        v = x[kind]
        miss2 = "no failures or spread; " + ("documented deployment (area and programme cost only)" if r["doc"] else "NOT a documented deployment") + "; assumed: carbon gain, share that would happen anyway, leakage, loss and most costs"
        if kind == "best": miss2 = "every input favourable at once; " + miss2
        if v <= 5: miss2 = "PAPER CASE: " + miss2
        L_.append([r["name"], {"worst": "documented-worst (every input unfavourable)", "central": "central", "best": "best-defensible"}[kind],
                   "AI calculation on published inputs", 2025, "", "", sig(v), "", "C", "", INC, miss2, BIND[k], KEYS[k], "D on A"])
for lab, (k, v) in VAR.items():
    miss = lab + "; not a documented deployment; assumed throughout"
    if v["e"] <= 5: miss = "PAPER CASE: " + miss
    L_.append([ROUTES[k]["name"], "expected (E20), " + lab, "AI calculation on assumed inputs", 2025, "", "", sig(v["e"]), sig(v["p10"]), "C", "", INC, miss, BIND[k], KEYS[k], "D on A"])
write("ledger.csv", HEAD, L_)

# ================================================================ independent check: floor, swings, operator decisions
A30 = sum(V ** y for y in range(1, 31))
FL = []
def floor(case, once, yearly_all, yearly_add, gain_c, s, how):
    """(programme spread over 30 years + costs on all land, over the additional share, + costs of additional land) / gain."""
    prog = once / A30 + yearly_all; g = gain_c * CO2
    bare = (prog / (1 - s) + yearly_add) / g
    FL.append([case, sig(prog), sig(yearly_add), gain_c, s, sig(g), sig(yearly_add / g), sig(bare), sig(bare / .98 ** 30), how])
LAB = 14 * 2.9
floor("Sahel, model centre", 57, 4, LAB, .35, .5, "gain is a proxy; days and programme cost read; wage read for sowing")
floor("Sahel, low end of read labour (10 days, USD 2.5)", 57, 4, 25, .35, .5, "same")
floor("Sahel, modeled new parkland", 57, 4, LAB, .4, .5, "gain read: Luedeling and Neufeldt abstract, model")
floor("Sahel, mean of existing parklands", 57, 4, LAB, .5, .5, "gain read: Chomba review, 0.2-0.8")
floor("Sahel, published parkland rate scaled to 47 extra trees", 57, 4, LAB, .25, .5, "0.80 t C (0.59 above + 0.21 below) at 152 trees/ha, times 47/152 [D]")
floor("Sahel, same scaled to 14 extra trees", 57, 4, LAB, .074, .5, "review comparison 12-16 extra trees/ha [D]")
floor("Colombia, model centre", 1300, 5, 30, 1.2, .2, "gain is the low end of the range quoted in the UK plan")
floor("Colombia, project's reported result", 1300, 5, 30, 1.1, .2, "1,565,026 t CO2e / 38,390 ha / 10 years, all credited to trees [D]; includes avoided emissions")
floor("Colombia, UK plan factor for scattered trees", 1300, 5, 30, 2.44, .2, "2.8 t C fixed less 1.32 t CO2e extra livestock gas [S, modeled]")
floor("Colombia, project total spread on its silvopasture", 966, 5, 30, 1.2, .2, "USD 37.1 million / 38,390 ha [D]; farmers' own planting left out")
write("floor.csv", ["case", "programme_usd_per_ha_y", "labour_and_inputs_usd_per_additional_ha_y", "gain_t_c_per_ha_y", "share_would_happen_anyway", "gain_t_co2",
                    "labour_only_floor_usd_per_t", "floor_with_programme_usd_per_t", "same_counting_only_carbon_left_after_30_years_at_2pct_loss", "basis"], FL)

SW = []
for k in ("agrof", "fmnr", "silvo", "kenya", "graze"):
    r = ROUTES[k]; c, b, w = (fixed(r, x) for x in ("central", "best", "worst")); p0 = price(c, r["shape"])
    for n_, sp in r["p"].items():
        if sp[0] == "fix": continue
        SW.append([k, n_, sig(p0), sig(price(dict(c, **{n_: b[n_]}), r["shape"])), sig(price(dict(c, **{n_: w[n_]}), r["shape"]))])
write("swings.csv", ["route", "input_moved_alone", "central", "at_favourable_end", "at_unfavourable_end"], SW)

def stop_rule(r, cut, year=5, n=40_000):
    """The operator measures the true gain in a given year and ends all spending where it is below cut (t C/ha/y)."""
    rng = random.Random(SEED); C = Tn = 0.0
    for _ in range(n):
        p = {k: draw_one(s, rng) for k, s in r["p"].items()}
        p["zero"] = rng.random() < r["zero"]; p["refused"] = rng.random() < r["refuse"]
        y = rng.randint(3, 30); p["col"] = y if rng.random() < r["collapse"] else 0
        c, t, _ = hectare(p, r["shape"])
        if not p["refused"] and (p["zero"] or p["rate"] < cut):
            add = 1 - p["s"]; a = sum((1 - p["h"]) ** (i - 1) * V ** i for i in range(1, year + 1)); t = 0.0
            c = (p["prog_once"] * (1 + p["ovh"]) + add * p["farm_once"]) * V + a * (p["prog_year"] * (1 + p["ovh"]) + p["mrv"]
                 + p["prog_early"] * (1 + p["ovh"]) + add * (p["days"] * p["wage"] + p["farm_year"]))
        C += c; Tn += t
    return C / Tn
DC = []
for k in ("agrof", "fmnr", "silvo", "kenya"):
    r = ROUTES[k]; med = r["p"]["rate"][1]
    best = min((stop_rule(r, f * med), f) for f in (0, .25, .5, .75, 1.0, 1.5))
    zero = stop_rule(r, 0)
    DC.append([k, sig(simulate(r, None, 40_000)["e"]), sig(zero), sig(best[0]), best[1], sig(simulate(r, dict(refused=False), 40_000)["e"]),
               sig(simulate(r, dict(s=r["p"]["s"][1]), 40_000)["e"]), sig(simulate(r, dict(col=0), 40_000)["e"])])
write("decisions.csv", ["route", "expected_as_modeled", "stop_in_year_5_where_no_gain", "stop_in_year_5_at_best_cutoff", "best_cutoff_as_multiple_of_median_gain", "no_refusals",
                        "enroll_only_land_least_likely_to_regrow_anyway", "no_collapse"], DC)

for f_ in ("routes", "levers", "needs", "programmes", "supply", "renewal", "floor", "swings", "decisions"):
    print("\n== " + f_)
    with open(os.path.join(HERE, f_ + ".csv")) as fh: print(fh.read().strip())
print("\n== variants")
for lab, (k, v) in VAR.items(): print(lab, "|", sig(v["central"]), sig(v["e"]), sig(v["p10"]), sig(v["p90"]), f"{v['le20']:.0%}")
