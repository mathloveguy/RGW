#!/usr/bin/env python3
"""Cheapest real case for storing residue where it cannot rot. USD 2025 per net t CO2.
Design fixed before the first run (see README). Standard library only, deterministic.
Tags: [S] source read, [N] sibling note, [D] derived, [A] assumed, [U] search summary only."""
import csv, itertools, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def routes_dir():
    d = HERE
    while d != os.path.dirname(d):
        for c in (os.path.join(d, "redteam"), os.path.join(d, "projects", "carbon-capture", "routes", "redteam")):
            if os.path.isfile(os.path.join(c, "redteam.py")):
                return os.path.dirname(c)
        d = os.path.dirname(d)
    raise SystemExit("sibling notes not found")

sys.path.insert(0, os.path.join(routes_dir(), "redteam"))
sys.dont_write_bytecode = True
import redteam                                                    # [N] slash model

N, SEED = 200_000, 20261231
CO2_C = 44 / 12
GWP = 27.9                      # [N] methane, as in redteam
OX = 0.36                       # [S via replication/biomass] methane oxidised in cover
CRF = 0.075 / (1 - 1.075 ** -10)

# inputs: (low, mode, high). floor end is chosen per input by FLOOR_HIGH.
COMMON = {
    "residue_c":   ((0.34, 0.38, 0.42), "A", "carbon share of dry husk; 49 % ash-free [U] less 18 % ash"),
    "place":       ((1, 2, 4), "A", "spread and compact, $/t as received"),
    "overhead":    ((0.10, 0.15, 0.25), "N", "replication/biomass overhead"),
    "fuel":        ((0.01, 0.02, 0.05), "A", "t CO2e per t as received: haul, placing, liner"),
    "fee":         ((1.02, 3, 6), "N", "registry and verification, $/net t (redteam)"),
    "mon_fixed":   ((30e3, 60e3, 150e3), "A", "site probes, core samples, audit, $/year"),
    "closure":     ((1, 2.7, 5), "D+A", "50-year post-closure monitoring fund, $/net t. Checker: $30,000 a year for 50 years at 3 % real is $0.77M, over ten years of about 28,000 net t. Was (0.5, 1, 3)"),
    "setup":       ((0.2e6, 0.5e6, 1.0e6), "A", "permit, engineering, validation, once; spread over 10 years at 7.5 %"),
    "buffer":      ((0.02, 0.05, 0.10), "A", "registry reversal reserve"),
}
FLOOR_HIGH = {"residue_c", "rho", "height", "heap_left_dummy"}     # favorable end is the high one

SITES = {
 "lambayeque_desert_husk": dict(
    label="Rice husk, Lambayeque (Peru), dry wrapped mound in desert or old quarry", tonnes=30000, wet=False,
    p_permit=0.7, p_heap=0.3,
    moisture=0.10,
    inp={"price":  ((0, 21, 88), "A+U", "husk at mill gate, $/t. Checker: mode = half the S/160 a tonne thesis quote ($43), because much is reported burned; top = middle of a mill's S/150-500 range; at 3.7 S/$. Was (0, 10, 43)"),
         "haul":   ((3, 6, 12), "A", "load and haul to 30 km, $/t"),
         "dry":    ((0, 0, 2), "A", "drying, $/t"),
         "rho":    ((150, 220, 350), "A", "placed density kg/m3; loose 86-114 [U]"),
         "height": ((5, 8, 12), "A", "mean fill depth m"),
         "cover":  ((6, 10, 20), "A", "geomembrane plus sand cover, $/m2 installed"),
         "base":   ((4, 7, 15), "A", "base geomembrane, $/m2"),
         "burn_left": ((0.03, 0.10, 0.25), "A", "carbon left as char or ash if burned"),
         "heap_left": ((0.10, 0.30, 0.70), "A", "carbon still there after 100 y if only heaped"),
         "decay":  ((0.0, 0.02, 0.10), "A", "carbon lost in 100 y, cell stays dry")},
    p_wet=0.10, p_lost=0.05),
 "abakaliki_husk": dict(
    label="Rice husk, Abakaliki mill cluster (Nigeria), lined cell on high ground", tonnes=20000, wet=False,
    p_permit=0.5, p_heap=0.6,
    moisture=0.12,
    inp={"price":  ((0, 2, 10), "A", "husk at mill gate, $/t; dumped"),
         "haul":   ((3, 6, 12), "A", "load and haul, $/t"),
         "dry":    ((0, 3, 10), "A", "keep under roof and air-dry in rain season, $/t"),
         "rho":    ((150, 220, 350), "A", "placed density kg/m3"),
         "height": ((4, 7, 10), "A", "mean fill depth m"),
         "cover":  ((10, 15, 34), "A+N", "composite cap; top = US estimate $33.6/m2"),
         "base":   ((6, 10, 20), "A", "base liner, $/m2"),
         "burn_left": ((0.03, 0.10, 0.25), "A", "carbon left if burned"),
         "heap_left": ((0.10, 0.40, 0.80), "A", "carbon left after 100 y in the old heaps"),
         "decay":  ((0.0, 0.03, 0.15), "A", "carbon lost in 100 y, cell stays dry")},
    p_wet=0.25, p_lost=0.10),
 "kumasi_sawdust": dict(
    label="Sawdust, Sokoban wood village, Kumasi (Ghana), own cell at a city landfill, stored moist", tonnes=30000, wet=True,
    p_permit=0.7, p_heap=0.2,
    moisture=0.40,
    inp={"price":  ((0, 3, 15), "A", "sawdust at source, $/t; some is briquette or fuel"),
         "haul":   ((3, 6, 12), "A", "load and haul, $/t"),
         "dry":    ((0, 0, 0), "A", "no drying"),
         "rho":    ((350, 500, 700), "A", "placed density, wet, kg/m3"),
         "height": ((5, 8, 12), "A", "mean fill depth m"),
         "cover":  ((5, 8, 20), "A", "soil cover and cell share, $/m2"),
         "base":   ((0, 3, 10), "A", "share of landfill liner, $/m2"),
         "burn_left": ((0.02, 0.05, 0.15), "A", "carbon left if burned"),
         "heap_left": ((0.05, 0.25, 0.60), "A", "carbon left after 100 y if only heaped"),
         "decay":  ((0.02, 0.10, 0.29), "S", "carbon turned to gas: lab landfill wood 0-29 % (wang2016); half methane")},
    p_wet=0.0, p_lost=0.05),
}
SAWDUST_C = (0.47, 0.49, 0.50)          # [N] replication carbon share of dry wood
WET_GAS = (0.07, 0.15, 0.30)            # [D on U] husk BMP 32 mL CH4/g VS is about 7 %; higher allowed
SIDES = 1.2                             # [A] liner area over plan area

def model(site, x, burned, wet_event, lost, permitted, no_base=False):
    """returns (yearly cost, yearly net t, lines per t as received, net per t)"""
    s = SITES[site]; T = s["tonnes"]
    if not permitted:
        return x["setup"] * 0.6 * CRF, 0.0, {}, 0.0
    dry_mass = 1 - s["moisture"]
    stored = dry_mass * x["residue_c"] * CO2_C
    area = SIDES / (x["rho"] / 1000 * x["height"])
    gas = x["gas_wet"] if wet_event else x["decay"]
    left = x["burn_left"] if burned else x["heap_left"]
    methane = stored / CO2_C * 16 / 12 * gas * 0.5 * (1 - OX) * GWP
    kept = stored * (1 - gas - left)
    net = (kept - methane) * (1 - x["buffer"]) - x["fuel"]
    if lost:
        net = -x["fuel"]
    base = 0 if no_base else x["base"]
    L = {"residue (lost use)": x["price"], "load and haul": x["haul"], "drying": x["dry"], "placing": x["place"],
         "cover": x["cover"] * area, "base liner": base * area}
    L["overhead"] = x["overhead"] * sum(L.values())
    gross = sum(L.values())
    fixed = x["mon_fixed"] + x["setup"] * CRF
    per_net = x["fee"] + x["closure"]
    cost = T * gross + fixed + per_net * T * max(net, 0)
    return cost, T * net, L, net

def inputs(site):
    d = dict(COMMON); d.update(SITES[site]["inp"])
    if site == "kumasi_sawdust":
        d["residue_c"] = (SAWDUST_C, "N", "carbon share of dry wood")
        d["place"] = ((1, 2, 5), "A", "place and compact, $/t")
    d["gas_wet"] = (WET_GAS, "D+U", "carbon turned to gas if a dry cell gets wet")
    return d

def point(site, which, **kw):
    d = inputs(site)
    if which == "central":
        x = {k: v[0][1] for k, v in d.items()}
    else:                                   # floor: every input at its best end
        x = {k: (v[0][2] if k in FLOOR_HIGH else v[0][0]) for k, v in d.items()}
        x["mon_fixed"] = 30e3
    return x

def per_net(res):
    c, q = res[0], res[1]
    return c / q if q > 0 else math.inf

def sig(v):
    if v == math.inf: return "no removal"
    if v == 0: return 0
    return float(f"{v:.3g}")

def simulate(site, no_base=False, p_permit=None, p_wet=None):
    s = SITES[site]; d = inputs(site); rng = random.Random(SEED)
    keys = sorted(d)
    pp = s["p_permit"] if p_permit is None else p_permit
    pw = s["p_wet"] if p_wet is None else p_wet
    tc = tq = 0.0; draws = []
    for _ in range(N):
        x = {}
        for k in keys:
            lo, mo, hi = d[k][0]
            x[k] = lo if hi == lo else rng.triangular(lo, hi, mo)
        burned = rng.random() >= s["p_heap"]
        wet = rng.random() < pw
        lost = rng.random() < s["p_lost"]
        ok = rng.random() < pp
        c, q, _, _ = model(site, x, burned, wet, lost, ok, no_base)
        tc += c; tq += q
        draws.append(c / q if q > 0 else math.inf)
    draws.sort()
    pct = lambda p: draws[min(N - 1, int(p * N))]
    return {"expected": tc / tq if tq > 0 else math.inf, "median": pct(.5), "p10": pct(.1), "p90": pct(.9),
            "none": sum(1 for v in draws if v == math.inf) / N,
            "le20": sum(v <= 20 for v in draws) / N, "le50": sum(v <= 50 for v in draws) / N,
            "le100": sum(v <= 100 for v in draws) / N, "tonnes": tq / N}

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---- the gap between the slash best case (11) and the expected cost (85)
def gap():
    W = redteam.WOOD["A2 slash piles buried beside the pile instead of burned"]
    best, cen = W["favorable"], W["central"]
    groups = [("handling per dry tonne 15 -> 38 $", ["h"]), ("carbon kept 95 % -> 50 %", ["keep"]),
              ("methane share 0.1 % -> 1 %", ["ch4"]), ("fuel emissions", ["fuel"]), ("registry fee 1 -> 6 $", ["fee"]),
              ("monitoring 0.25 -> 3 $", ["mon"]), ("engineering and permits", ["eng"])]
    n = len(groups)
    def cost(S):
        c = dict(best)
        for i in S:
            for k in groups[i][1]: c[k] = cen[k]
        return sum(redteam.wood(c)[1].values())
    val = {S: cost(S) for r in range(n + 1) for S in itertools.combinations(range(n), r)}
    rows = [["best case", "", sig(val[()])]]
    for i in range(n):
        phi = 0.0
        for S in val:
            if i in S: continue
            w = math.factorial(len(S)) * math.factorial(n - len(S) - 1) / math.factorial(n)
            phi += w * (val[tuple(sorted(S + (i,)))] - val[S])
        rows.append(["best to central (Shapley share)", groups[i][0], sig(phi)])
    rows.append(["central case", "", sig(val[tuple(range(n))])])
    # central -> expected: the expected.py slash distributions
    def run(burn_p):
        rng = random.Random(SEED); tc = tq = 0.0
        lerp = lambda b, c, w, L: b + (c - b) * L if L <= 1 else c + (w - c) * (L - 1)
        for _ in range(N):
            h = rng.triangular(15, 54.4, 38); keep = rng.triangular(.30, .95, .50)
            ch4 = rng.triangular(.001, .044, .010); L = rng.triangular(0, 2, 1); burned = rng.random() < burn_p
            c = dict(h=h, keep=keep, ch4=ch4, fuel=lerp(.02, .05, .08, L), fee=lerp(1.02, 6, 6, L),
                     mon=lerp(.25, 3, 6, L), eng=lerp(.1, 1, 2, L))
            nn, lines = redteam.wood(c); q = nn * 1e6
            if q <= 0: tc += h * 1.1e6; tq += q
            else: tc += sum(lines.values()) * q; tq += q * burned
        return tc / tq
    a, b = run(1.0), run(0.85)
    central = val[tuple(range(n))]
    rows += [["central to expected", "uncertainty: averaging over spread inputs", sig(a - central)],
             ["central to expected", "15 % chance the pile would not have burned", sig(b - a)],
             ["expected", "", sig(b)]]
    return rows

def main():
    res, lines_rows, inp_rows = [], [], []
    for site, s in SITES.items():
        fx = point(site, "floor"); cx = point(site, "central")
        floor = model(site, fx, True, False, False, True)
        central = model(site, cx, s["p_heap"] < 0.5, False, False, True)   # the likelier baseline
        burn = model(site, cx, True, False, False, True)
        heap = model(site, cx, False, False, False, True)
        wet = model(site, cx, True, True, False, True)
        sim = simulate(site)
        res.append([site, s["label"], s["tonnes"], sig(per_net(floor)), sig(per_net(central)), sig(per_net(burn)), sig(per_net(heap)),
                    sig(per_net(wet)), sig(sim["expected"]), sig(sim["median"]), sig(sim["p10"]), sig(sim["p90"]),
                    sig(sim["none"]), sig(sim["le20"]), sig(sim["le50"]), sig(sim["le100"]), sig(sim["tonnes"]),
                    sig(central[3])])
        c, q, L, net = central
        T = s["tonnes"]
        allc = dict(L)
        allc["site monitoring and set-up"] = (cx["mon_fixed"] + cx["setup"] * CRF) / T
        allc["registry and closure fund"] = (cx["fee"] + cx["closure"]) * net
        for k, v in allc.items():
            lines_rows.append([site, k, sig(v), sig(v / net)])
        lines_rows.append([site, "TOTAL (central)", sig(sum(allc.values())), sig(sum(allc.values()) / net)])
        for k, v in inputs(site).items():
            inp_rows.append([site, k, v[0][0], v[0][1], v[0][2], v[1], v[2]])
        inp_rows.append([site, "chance permitted", "", s["p_permit"], "", "A", "refusal costs 60 % of set-up"])
        inp_rows.append([site, "chance residue would only have been heaped", "", s["p_heap"], "", "A", "else burned"])
        inp_rows.append([site, "chance dry cell gets wet", "", s["p_wet"], "", "A", "over 100 years"])
        inp_rows.append([site, "chance store is lost (fire, dug up)", "", s["p_lost"], "", "A", ""])
    write("results.csv", ["site", "label", "t_residue_per_year", "floor", "central_likelier_baseline", "central_burned_baseline", "central_heap_baseline",
                          "central_cell_gets_wet", "expected", "median", "p10", "p90", "share_no_removal", "share_le20",
                          "share_le50", "share_le100", "expected_net_t_per_year", "net_t_co2_per_t_residue"], res)
    write("lines.csv", ["site", "line", "usd_per_t_residue", "usd_per_net_t"], lines_rows)
    write("inputs.csv", ["site", "input", "low", "mode", "high", "tag", "why"], inp_rows)

    v = []
    L = "lambayeque_desert_husk"
    for name, kw in (("headline", {}), ("cover only, no base liner", {"no_base": True}),
                     ("permit certain", {"p_permit": 1.0}), ("cell never gets wet", {"p_wet": 0.0})):
        for site in SITES:
            r = simulate(site, **kw)
            v.append([site, name, sig(r["expected"])])
    base = SITES[L]["inp"]["price"]
    SITES[L]["inp"]["price"] = ((0, 0, 0), base[1], base[2]); o = SITES[L]["p_heap"]; SITES[L]["p_heap"] = 0.0
    v.append([L, "husk free and all truly burned otherwise (needs evidence)", sig(simulate(L)["expected"])])
    v.append([L, "husk free, truly burned, permit certain (needs evidence)", sig(simulate(L, p_permit=1.0)["expected"])])
    SITES[L]["p_heap"] = o; SITES[L]["inp"]["price"] = base
    for name, pr in (("husk free", (0, 0, 0)), ("husk at the quoted market price", (43, 43, 43)), ("husk price as first written (0, 10, 43)", (0, 10, 43))):
        SITES[L]["inp"]["price"] = (pr, base[1], base[2]); v.append([L, name, sig(simulate(L)["expected"])])
    SITES[L]["inp"]["price"] = base
    old = SITES[L]["p_heap"]
    for name, p in (("all husk truly burned otherwise", 0.0), ("all husk only heaped otherwise", 1.0)):
        SITES[L]["p_heap"] = p; v.append([L, name, sig(simulate(L)["expected"])])
    SITES[L]["p_heap"] = old
    global OX
    for site in SITES:                      # checker: registry defaults in place of this note's assumptions
        keep, OX = OX, 0.0; v.append([site, "no methane oxidised in the cover", sig(simulate(site)["expected"])]); OX = keep
        d = SITES[site]["inp"]; o = d["decay"]; d["decay"] = ((.088, .088, .088), "N", "Puro default")
        v.append([site, "carbon loss at Puro's 8.8 % default", sig(simulate(site)["expected"])]); d["decay"] = o
    for t in (10000, 78000):
        o = SITES[L]["tonnes"]; SITES[L]["tonnes"] = t; v.append([L, f"{t} t a year", sig(simulate(L)["expected"])]); SITES[L]["tonnes"] = o
    write("variants.csv", ["site", "variant", "expected_usd_per_net_t"], v)
    write("gap.csv", ["step", "part", "usd_per_net_t"], gap())

    head = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
            "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
            "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]
    led = []
    for r in res:
        led.append(["vault_e20", "expected (E20): " + r[0], "AI calculation", "2025", "", sig(r[17] / ((1 - SITES[r[0]]["moisture"]) * (0.49 if SITES[r[0]]["wet"] else 0.38) * CO2_C)), r[8], r[10], "unproven (B plausible; no measured decay)",
                    sig(r[16] / 1e6), "residue; haul; drying; placing; liner and cover; overhead; set-up; monitoring; registry; closure fund",
                    "PAPER CASE: no owner, mill or site agreement; no measured decay in a cell; quarry or landfill not identified",
                    "unmeasured decay and counterfactual; cost per tonne of liner at low density",
                    "isometric_burial;lambayeque_thesis_snippets;abakaliki_allafrica", "D on A,U,N"])
    write("ledger.csv", head, led)
    for r in res: print(r[0], r[3:])
    for x in v: print(x)
    for x in gap(): print(x)
    for x in lines_rows: print(x)

if __name__ == "__main__":
    main()
