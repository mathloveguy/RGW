"""Mined brucite into power-station outfalls (S20). AI desk model; 2025 USD per net tonne of air CO2.
Standard library only, deterministic. Writes the CSV files beside it."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
N, SEED = 200000, 20261231
ORE = 300000.0            # t of ore a year
OUTFALLS = 8
CRF = 0.0897              # 7.5 %, 25 years
M = 0.04401               # t CO2 per kmol
PLACES = {
 "KR": dict(situation="korea", place="Eight Korean coastal power stations, ore from Liaoning", C0=969.0,
            price=(50, 80, 180), fob_b=50, freight=(15, 25, 45), freight_b=22, power=128.0, grid=0.42, wage=60000.0,
            p_road=0.30),
 "NS": dict(situation="quebec", place="Nova Scotia and Quebec outfalls, imported ore", C0=1010.0,
            price=(50, 80, 180), fob_b=50, freight=(45, 65, 100), freight_b=60, power=70.0, grid=0.30, wage=75000.0,
            p_road=0.45),
 "NO": dict(situation="norway", place="Norwegian outfalls, Granasen concentrate", C0=799.0,
            price=(60, 110, 220), fob_b=70, freight=(6, 10, 20), freight_b=8, power=60.0, grid=0.03, wage=90000.0,
            p_road=0.12),
}
# name: (if it works, low, mode, high, unit, tag, basis)
INP = {
 "mgo": (0.60, 0.535, 0.60, 0.651, "MgO share of ore", "S", "eight samples on a supplier page, 53.54-65.13 %; mode judged"),
 "active": (0.97, 0.88, 0.95, 1.0, "share of MgO that is brucite", "A", "rest in silicate or dolomite"),
 "k": (0.236, 0.032, 0.12, 0.40, "dissolution, per day", "D on M", "12 % and 61 % in 4 days (Frontiers 2025) give 0.032 and 0.236; top: 1e-8 mol/m2/s at 7.3 m2/g gives 0.37"),
 "w": (0.5, 0.36, 1.7, 15.0, "settling, m per day", "D, A", "Stokes at 2.5 and 5.5 micrometres gives 0.36 and 1.7; top is clumped grains [A]"),
 "h": (15.0, 8, 15, 30, "water depth, m", "A", "coastal plume"),
 "bed": (0.6, 0.05, 0.40, 0.80, "share of settled grains whose alkalinity still reaches the surface water", "A", "no measurement found"),
 "eta": (0.80, 0.60, 0.75, 0.87, "mol CO2 per mol alkalinity", "S, U", "models: 0.79 shallow, 0.66 offshore North Sea; 0.6-0.8 near coasts; Halifax registry implies 0.82-0.90"),
 "wait": (1.5, 0.5, 1.5, 4.0, "mean wait for uptake, years, charged at 7.5 %", "D, A", "models level off after 3-4 years; range as in limesea_s20"),
 "precip": (1.0, 0.85, 0.98, 1.0, "alkalinity kept after carbonate forms", "A", "runaway precipitation seen in beakers at high dose"),
 "credit": (1.0, 0.72, 0.90, 1.0, "share credited", "N, A", "searock_s20 mean 0.78 for sea bed; outfall measured at the pipe, so higher"),
 "buy": (1.0, 1.0, 1.15, 1.8, "price effect of buying 0.3 Mt a year", "A", "market once put under 0.1 Mt a year; Kuldur alone mines about 0.5"),
 "kwh": (50, 45, 65, 120, "grinding, kWh per t", "S, A", "wet-media tests on brucite: 50 kWh gives 3.1 micrometres, 100 gives 2.2 (patent table); plant losses and drying judged"),
 "mill": (6, 5, 8, 16, "mill capital, upkeep and staff, $ per t", "A", ""),
 "plant": (4.0e6, 3.0e6, 5.0e6, 10.0e6, "dosing plant per outfall, $", "A on N", "Halifax 1.2M at 10,000 t, scaled"),
 "crew": (8, 6, 9, 14, "people per outfall", "A on N", "Halifax: six for 10,000 t"),
 "mon": (6.0e6, 5.0e6, 8.0e6, 15.0e6, "monitoring, $ a year, eight sites", "A on N", "Halifax rebuild about 1.0M a site alone"),
 "host": (1.6e6, 1.0e6, 2.0e6, 5.0e6, "host fee, permits, $ a year", "A", ""),
 "out": (0.95, 0.70, 0.88, 0.97, "share of planned ore dosed", "A", "station outages, weather, limits on suspended matter"),
 "co2": (0.027, 0.025, 0.040, 0.070, "mining, truck, ship, t CO2 per t, without grinding", "S, A", "mining 0.009 from the operator; rest judged"),
}
KEYS = list(INP)
LINES = ["ore", "freight and handling", "grinding", "dosing plant with upkeep", "staff and overhead", "measuring, registry, host, permits", "light firing"]

def tri(r, t): return r.triangular(t[0], t[2], t[1])

def dissolved(v):
    s = v["w"] / v["h"]
    f = v["k"] / (v["k"] + s)
    return f + (1 - f) * v["bed"]

def run(p, v, price, freight, fired=False, closure=1.0, outfalls=OUTFALLS, ore=ORE, share=None, ground=None):
    """Yearly dollars by line, net tonnes, share dissolved."""
    t = ore * v["out"]
    d = dissolved(v) if share is None else share
    if fired: d = max(d, 0.95 - 0.10 * (1 - v["bed"]))
    gross = t * v["mgo"] * v["active"] / 40.304 * 2000 * d * v["eta"] * v["precip"] * M * v["credit"] / 1.075 ** v["wait"]
    em = t * (v["co2"] + v["kwh"] / 1000 * p["grid"] + (0.118 if fired else 0))
    net = gross - em
    a = price * v["buy"] * t
    b = freight * t
    c = (v["kwh"] / 1000 * p["power"] + v["mill"]) * t
    if ground is not None: a, b, c = ground * t, 0.0, 0.0
    staff = v["crew"] * outfalls * p["wage"]
    mon = v["mon"] * (outfalls / 8 if outfalls == 8 else 0.25 + 0.75 * outfalls / 8)
    return [a, b, c, v["plant"] * outfalls * (CRF * closure + 0.04), staff + 0.2 * (staff + mon),
            mon + v["host"] * outfalls / 8 + 3 * max(net, 0), (37 * t if fired else 0)], net, d

def central(): return {k: float(INP[k][0]) for k in KEYS}
def modes(): return {k: float(INP[k][2]) for k in KEYS}

def works():
    """(b) as the conventions ask: every input at its most likely value, everything credited, design output."""
    v = modes(); v.update(credit=1.0, out=0.95); return v

def draws(key, fired=False, fix=None, fixprice=None, share=None, ground=None, outfalls=OUTFALLS, ore=ORE, n=N):
    p = PLACES[key]; r = random.Random(SEED)
    tot = [0.0] * 7; net = 0.0; dsum = 0.0; ratios = []; bad = 0
    for _ in range(n):
        v = {k: tri(r, INP[k][1:4]) for k in KEYS}
        pr = tri(r, p["price"]); fr = tri(r, p["freight"]); cl = 1.35 if r.random() < 0.20 else 1.0
        if fix: v.update(fix)
        if fixprice is not None: pr = fixprice
        L, q, d = run(p, v, pr, fr, fired, cl, outfalls, ore, share, ground)
        for i in range(7): tot[i] += L[i]
        net += q; dsum += d
        if q > 0: ratios.append(sum(L) / q)
        else: bad += 1; ratios.append(float("inf"))
    ratios.sort()
    return dict(c=sum(tot) / net, lines=[x / net for x in tot], net=net / n, d=dsum / n, lo=ratios[int(.1 * n)], hi=ratios[int(.9 * n)], bad=bad / n)

def f3(x):
    if isinstance(x, str): return x
    if x == float("inf"): return "no removal"
    return "%.3g" % x if abs(x) < 1000 else "%d" % round(x, -1)
def w(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as h:
        c = csv.writer(h, lineterminator="\n"); c.writerow(head); c.writerows([[f3(x) for x in r] for r in rows])

def bisect(f, lo, hi):
    """Largest x with f(x) <= 0 for f rising; 'none' if f(lo) > 0."""
    if f(lo) > 0: return "none"
    if f(hi) <= 0: return hi
    for _ in range(40):
        m = (lo + hi) / 2
        if f(m) > 0: hi = m
        else: lo = m
    return lo

def main():
    w("inputs.csv", ["input", "favorable_case", "low", "mode", "high", "what", "tag", "basis"],
      [[k] + [float(x) for x in INP[k][:4]] + list(INP[k][4:]) for k in KEYS] +
      [[k + " " + n, float(p[b]), *[float(x) for x in p[n]], "$ per t of ore", "S, U, A" if n == "price" else "A", "see README"] for k, p in PLACES.items() for n, b in (("price", "fob_b"), ("freight", "freight_b"))])
    res, rat, led, bud, gate, need = [], [], [], [], [], []
    for key, p in PLACES.items():
        T = 0.2 * p["C0"]
        # floor: pure brucite, all dissolved, best prices, no overhead
        fl_net = 34.3 * 0.87 * M / 1.075 - 0.03
        floor = (30 + p["freight"][0] * 0.7 + 5) / fl_net
        for fired in (False, True):
            name = "lightly fired brucite (magnesia)" if fired else "ground brucite"
            L, q, d = run(p, works(), p["price"][1], p["freight"][1], fired)
            b = sum(L) / q
            Lf, qf, df = run(p, central(), p["fob_b"], p["freight_b"], fired)
            Lm, qm, dm = run(p, modes(), p["price"][1], p["freight"][1], fired)
            e = draws(key, fired)
            tons = draws(key, fired, fix={"wait": 0.0})["net"]   # physical tonnes, wait not discounted
            spend = 20e6 / (p["p_road"] * e["net"] / CRF)
            dd = e["c"] + spend
            first = draws(key, fired, outfalls=1, ore=ORE / 8, n=50000)["c"]
            res.append([key, name, p["C0"], T, floor, b, b / p["C0"] * 100, d, sum(Lf) / qf, sum(Lm) / qm, e["c"], e["c"] / p["C0"] * 100, e["lo"], e["hi"], e["d"], dd, dd / p["C0"] * 100, q, tons, tons / (ORE * 0.85), e["bad"]])
            rat.append([p["situation"], p["place"], "A (paper)", p["C0"], T, name + " into outfalls", "about 10 outfalls with 5 years of record", floor, b, e["c"], dd, 1 - p["p_road"], first,
                        "%.3f" % (floor / p["C0"]), "%.3f" % (b / p["C0"]), "%.3f" % (e["c"] / p["C0"]), "%.3f" % (dd / p["C0"]), "yes" if e["c"] <= T else "no", "yes" if dd <= T else "no", tons, "ore price; share dissolved; no operating permit; ore supply"])
            for var, cost in (("current cost (T3)", p["C0"]), ("floor (T3)", floor), ("if it works (T3)", b), ("steady expected (S20)", e["c"]), ("expected (E20)", dd)):
                led.append(["brucite_sea (S20): %s, %s" % (name, p["place"]), var, "AI calculation", "2025", "", "", cost, floor, "A", "" if var.startswith("current") else "%.3g" % (tons / 1e6),
                            "machine in the same place, as designed" if var.startswith("current") else "ore, freight, grinding, dosing plant, staff, overhead, measuring, registry, host, emissions, capital 7.5 %",
                            "" if var.startswith("current") else "PAPER CASE: no priced ore contract, no field dissolution, no operating permit", "ore price and share dissolved", "sources.csv", "N" if var.startswith("current") else "M,S,D,A,U"])
            if not fired:
                allow = {"KR": [70, 25, 18, 17, 22, 27, 0], "NS": [60, 50, 12, 17, 22, 26, 0], "NO": [60, 15, 12, 17, 22, 24, 0]}[key]
                for i, ln in enumerate(LINES[:6]): bud.append([key, ln, allow[i], L[i] / q, e["lines"][i], e["lines"][i] - allow[i]])
                bud.append([key, "reserve for shortfall", T - sum(allow), 0.0, 0.0, -(T - sum(allow))])
                bud.append([key, "total", T, b, e["c"], e["c"] - T])
        # the price test: delivered, ground ore
        v = works()
        def fb(x, share=None, u=v):
            L, q, _ = run(p, u, 0, 0, ground=x, share=share); return sum(L) / q - T
        need.append([key, "delivered ground ore at which the favorable case meets the target, $ per t", bisect(lambda x: fb(x, u=central()), 0, 400)])
        need.append([key, "delivered ground ore at which (b) meets the target, $ per t", bisect(fb, 0, 400)])
        n2 = 20000
        need.append([key, "same for (c), all risks carried", bisect(lambda x: draws(key, ground=x, n=n2)["c"] - T, 0, 400)])
        need.append([key, "same for (c), 95 % dissolved", bisect(lambda x: draws(key, ground=x, share=0.95, n=n2)["c"] - T, 0, 400)])
        need.append([key, "(c) with delivered ground ore at $78", draws(key, ground=78.0)["c"]])
        need.append([key, "(c) with $78 and 95 % dissolved", draws(key, ground=78.0, share=0.95)["c"]])
        need.append([key, "(c) with ore free at the grinder's outlet", draws(key, ground=0.0)["c"]])
        need.append([key, "same for (c), 95 % dissolved and twice the ore through the same outfalls", bisect(lambda x: draws(key, ground=x, share=0.95, ore=2 * ORE, n=n2)["c"] - T, 0, 400)])
        L, q, _ = run(p, v, p["price"][1], p["freight"][1]); t = ORE * v["out"]
        need.append([key, "delivered ground cost inside (b), $ per t", sum(L[:3]) / t])
        e = draws(key); need.append([key, "delivered ground cost inside (c), $ per t", sum(e["lines"][:3]) * e["net"] / (ORE * 0.85)])
        # one change at a time and together
        gate.append([key, "(c) as stated", draws(key)["c"]])
        for lab, fx, pr, sh in (("95 % dissolved, measured", None, None, 0.95), ("12 % dissolved and no more", None, None, 0.12), ("61 % dissolved and no more", None, None, 0.61),
                                ("ore at $50, no price effect", {"buy": 1.0}, 50.0, None), ("ore at $180 before the price effect", None, 180.0, None), ("ore at the listed $240", {"buy": 1.0}, 240.0, None), ("uptake 0.85 per mole", {"eta": .85}, None, None), ("all credited", {"credit": 1.0}, None, None),
                                ("the wait not charged", {"wait": 0.0}, None, None), ("monitoring at $2M for all sites", {"mon": 2e6}, None, None),
                                ("95 % dissolved and ore at $50", {"buy": 1.0}, 50.0, .95), ("those two, all credited, uptake 0.80", {"buy": 1.0, "credit": 1.0, "eta": .8}, 50.0, .95),
                                ("those four, and monitoring $2M", {"buy": 1.0, "credit": 1.0, "eta": .8, "mon": 2e6}, 50.0, .95)):
            x = draws(key, fix=fx, fixprice=pr, share=sh)["c"]; gate.append([key, lab, x if x > 0 else "no removal"])
        # checker: what an established operation would have learned (labelled cases, none carried)
        dm, known = dissolved(modes()), dict(fix={"buy": 1.15}, fixprice=p["price"][1])
        for lab, kw in (("share dissolved measured at 71 % (central inputs)", dict(share=dm)), ("that, and ore price known (central price and price effect)", dict(share=dm, **known)),
                        ("share measured at the mean of the draws", dict(share=draws(key)["d"])), ("twice the ore through the same outfalls", dict(ore=2 * ORE)),
                        ("twice the ore, 95 % dissolved, ore at $50", dict(ore=2 * ORE, share=.95, fix={"buy": 1.0}, fixprice=50.0))):
            gate.append([key, lab, draws(key, **kw)["c"]])
    gap = []
    for key, p in PLACES.items():
        base = works(); L, q, _ = run(p, base, p["price"][1], p["freight"][1]); prev = sum(L) / q; gap.append([key, "(b)", prev, ""]); free = set()
        for lab, ks in (("share dissolved (rate, settling, depth, bed)", ["k", "w", "h", "bed"]), ("ore price and price effect of buying (skewed upward)", ["buy"]),
                        ("uptake per mole, wait, carbonate", ["eta", "wait", "precip"]), ("not credited", ["credit"]), ("ore grade", ["mgo", "active"]),
                        ("plant, staff, monitoring, host, mill, grinding", ["plant", "crew", "mon", "host", "mill", "kwh"]), ("ore dosed, emissions", ["out", "co2"])):
            free |= set(ks)
            x = draws(key, fix={k: base[k] for k in KEYS if k not in free}, fixprice=None if "buy" in free else p["price"][1], n=40000)["c"]
            gap.append([key, "+ " + lab, x, x - prev]); prev = x
        x = draws(key, n=40000)["c"]; gap.append([key, "+ freight spread, station closure: (c)", x, x - prev])
    w("gap.csv", ["place", "risk added, 40000 draws", "usd_per_net_t", "added"], gap)
    w("results.csv", ["place", "design", "C0", "target", "floor_a", "works_b", "b_pct", "b_dissolved", "favorable_case", "every_input_at_mode", "expected_c", "c_pct", "c_p10", "c_p90", "c_dissolved", "road_d", "d_pct", "b_net_t", "c_net_t_physical", "c_net_t_physical_per_t_dosed", "share_of_draws_without_removal"], res)
    w("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","), rat)
    w("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
    w("budget.csv", ["place", "line", "allowed", "if_it_works", "expected", "over"], bud)
    w("need.csv", ["place", "what", "value"], need)
    w("changes.csv", ["place", "one change to (c)", "usd_per_net_t"], gate)
    # physics
    st = lambda d: (2370 - 1025) * 9.81 * (d * 1e-6) ** 2 / (18 * 1.1e-3) * 86400
    ph = [["k from 12 % in 4 days, per day", -math.log(.88) / 4], ["k from 61 % in 4 days, per day", -math.log(.39) / 4],
          ["k from 1e-8 mol/m2/s and 7.3 m2/g, per day", 1e-8 * 7.3 * 58.32 * 86400], ["k from 5e-9 mol/m2/s and 7.3 m2/g, per day", 5e-9 * 7.3 * 58.32 * 86400],
          ["Stokes settling 2.5 micrometres, m per day", st(2.5)], ["Stokes settling 3.1 micrometres, m per day", st(3.1)], ["Stokes settling 5.5 micrometres, m per day", st(5.5)], ["Stokes settling 11 micrometres, m per day", st(11)],
          ["brucite at 60 % MgO, share", .60 / .6912], ["alkalinity at 60 % MgO, mol per kg", .60 / 40.304 * 2000], ["Halifax feed, mol per kg", 494.36 / 17.007],
          ["Halifax uptake 1.05 t per t, mol per mol", 1.05 / (494.36 / 17.007 * M)], ["Halifax uptake 1.15 t per t, mol per mol", 1.15 / (494.36 / 17.007 * M)],
          ["cooling water of an average sampled Korean station, km3 a year", 58.5 / 27], ["ore in that water, mg per litre", ORE / 8 / (58.5 / 27 * 1e9) * 1e6],
          ["added alkalinity if all dissolves, micromol per litre", ORE / 8 / (58.5 / 27 * 1e9) * 1e6 * .60 / 40.304 * 2000],
          ["nickel in ore that would fill the 8.3 microgram limit in the pipe, mg per kg", 8.3 / (ORE / 8 / (58.5 / 27 * 1e9) * 1e6) * 1000],
          ["ore if all 58.5 km3 took that dose, Mt a year", 58.5 * ORE / 8 / (58.5 / 27) / 1e6],
          ["heat to fire brucite, GJ per t (81 kJ/mol, 66 % efficient)", 81 / 58.32 / .66], ["its CO2 on gas, t per t", 81 / 58.32 / .66 * .0561]]
    w("physics.csv", ["what", "value"], ph)
    per = draws("KR", fix={"wait": 0.0})["net"] / (ORE * 0.85)
    dep = [("Fengcheng, Liaoning", 5.0, "U"), ("Dandong Yungsing, Liaoning", 3.0, "U"), ("Kuldur, Russia", 6.292 + 1.261, "S"), ("Savinsky, Russia (undeveloped, inland)", 33.0, "S")]
    w("supply.csv", ["deposit", "ore_Mt", "tag", "years_at_0.3_Mt_a_year", "net_Mt_CO2_in_all_at_expected_yield"], [[a, m, t, m / .3, m * per] for a, m, t in dep] + [["all four", sum(m for _, m, _ in dep), "", sum(m for _, m, _ in dep) / .3, sum(m for _, m, _ in dep) * per], ["Maxwell, Wakefield, Quebec: 0.948 Mt marble at 27 % brucite", .948 * .27, "U, D", .948 * .27 / .3, .948 * .27 * per]])
    # grid for Korea
    w("grid.csv", ["Korea (c): delivered ground ore, $ per t", "50 % dissolved", "70 %", "80 %", "90 %", "100 %"], [["%d" % x] + [draws("KR", ground=float(x), share=s, n=20000)["c"] for s in (.5, .7, .8, .9, 1.0)] for x in (40, 60, 78, 100, 130, 160)])

if __name__ == "__main__": main()
