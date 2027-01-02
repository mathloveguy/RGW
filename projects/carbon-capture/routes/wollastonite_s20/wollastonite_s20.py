#!/usr/bin/env python3
"""Wollastonite on Ontario farmland as an established practice (S20). AI desk model; 2025 USD per net tonne of air CO2.
Standard library only, deterministic."""
import csv, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); N, NS, SEED = 200000, 50000, 20261231
CAD, C0 = 1 / 1.40, 1010.; T = .2 * C0; ROCK = 150000.; PLAN = 28900 / 90000; REC = 1209 / 34000
def f3(x):
    if x is None: return ""
    if isinstance(x, str): return x
    if x == float("inf") or x != x: return "no net removal"
    return "%.3g" % x if abs(x) < 1000 else "%d" % int(float("%.3g" % x))
def w(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as h:
        c = csv.writer(h, lineterminator="\n"); c.writerow(head); c.writerows([[f3(x) for x in r] for r in rows])
# input: (b), low, mode, high, what, tag, basis
I = {
 "rock":  (25, 16, 25, 40, "$ per t of ground rock at the quarry", "A on S", "bulk list price CAD 39 in 2021 (about $32 now); a fifth off for a 450,000 t contract [A]; horticultural trade $50 a ton"),
 "haul":  (9, 5, 9, 20, "$ per t, quarry to field", "A on S, D", "programme within 150 km; 80 km by road [A] at 0.085 plus 2 for loading; CAD 54 delivered less CAD 39 = CAD 15 to Markham"),
 "spread":(12, 8, 12, 22, "$ per t spread, 6 t/ha", "N", "croprock central 12, at 40 t/ha; high end for light doses"),
 "ovh":   (7, 4, 7, 14, "$ per t of planned rock: enrolment, staff, overhead (fixed)", "N, A", "croprock central 7"),
 "mon":   (.9e6, .6e6, .9e6, 2.e6, "$ a year: about 30 monitored sites, laboratory, modelling, verifiers", "A on S", "30 sites at 34,000 t [S]; $30,000 a site [A]"),
 "fee":   (5, 2, 5, 15, "$ per net t: registry", "N", "croprock 5"),
 "wol":   (.31, .25, .31, .37, "t CO2 per t of rock, wollastonite part, as bicarbonate", "D on M", "calcium less magnesium in four analyses 0.26, 0.27, 0.33; X-ray 49 % wollastonite 0.37"),
 "dio":   (.166, .14, .166, .25, "same, diopside part", "D on M", "X-ray 20.4 % diopside; up to 0.25 if all magnesium is diopside"),
 "fw":    (.85, .55, .85, .97, "share of wollastonite weathered in the ten-year crediting period", "A on M", "mode at (b)'s value; low end near the share one Ontario field reached in 20 weeks (0.41-0.51 [D]); no trial runs ten years"),
 "fd":    (.10, .02, .10, .30, "share of diopside weathered in ten years", "A", "slow mineral; no field figure found"),
 "acid":  (.80, .55, .75, .90, "share done by carbonic acid", "A on S", "strong acids dissolve 14, 25 or 38 % of US farm lime"),
 "soil":  (.85, .60, .82, .95, "not kept in soil as new minerals or carbonate", "N, A", "croprock 0.85; Ontario fields did form carbonate, which holds half"),
 "sea":   (.90, .75, .90, .96, "kept in rivers, lakes and sea", "N, A", "croprock 0.90; the hard-water Great Lakes drop carbonate"),
 "sul":   (.010, 0., .010, .045, "t CO2 per t of rock undone by acid from the rock's sulphur", "D on M, A", "0.8-1.8 % S; 2.75 t CO2 per t S if sulphide; mostly taken as sulphate [A]"),
 "em":    (.016, .012, .016, .035, "t CO2e per t of rock: quarry, mill, truck, spreader", "N, D", "5 + 2 + 5 + 3 + 1 kg; seller says under a tenth of the removal"),
 "wait":  (3., 1.5, 3., 6., "mean wait from spreading to uptake, years, at 7.5 %", "A on N", "must fit inside the ten-year crediting period; a model of US cropland (croprock) puts the soil delay alone at 5, 8 and 22 years (quartiles), so this is kind"),
 "fail":  (0., 0., .08, .25, "share of field-years giving nothing (limy soil, lost record)", "A", "first-run spread, restored by the check: no source supports the narrower one"),
 "hold":  (1., .75, .92, 1., "share credited after the uncertainty deduction", "A", "operating_s20 0.80-0.98"),
 "out":   (1., .5, .85, 1., "share of planned rock spread", "A", "wet springs, short autumns, farmers drop out"),
}
L = ["rock at the quarry", "haulage", "spreading", "enrolment, staff, overhead", "monitoring and verification", "registry"]
ALLOW = [60, 25, 32, 20, 38, 7]
COSTS = ("rock", "haul", "spread", "ovh", "mon", "fee")
def gross(v): return (v["wol"] * v["fw"] + v["dio"] * v["fd"]) * v["acid"] * v["soil"] * v["sea"]
B = {k: float(d[0]) for k, d in I.items()}
K = (PLAN + B["em"] + B["sul"]) / gross(B)                # lifts the chain to the contract's yield
def run(v, k=1., wait=True, S=ROCK, y=None):
    t = S * v["out"]; u = (k * gross(v) - v["sul"]) * (1 - v["fail"]) * v["hold"]
    if y is not None: u = y + v["em"]
    phys = t * (u - v["em"]); net = t * (u / (1.075 ** v["wait"] if wait else 1.) - v["em"])
    return [v["rock"] * t, v["haul"] * t, v["spread"] * t, v["ovh"] * S, v["mon"] * (S / ROCK) ** .5, v["fee"] * max(phys, 0.)], net, phys
def b_(fix=None, **kw):
    v = {**B, **(fix or {})}; c, q, p = run(v, **kw); return (sum(c) / q if q > 0 else float("inf")), ([x / q for x in c] if q > 0 else None), q, p
def mc(n=N, on=None, fix=None, **kw):
    r = random.Random(SEED); tot = [0.] * 6; Q = P = 0.; per = []
    for _ in range(n):
        v = {}
        for k, d in I.items():
            x = r.triangular(d[1], d[3], d[2]); v[k] = x if on is None or k in on else B[k]
        if fix: v.update(fix)
        c, q, p = run(v, **kw); tot = [a + b for a, b in zip(tot, c)]; Q += q; P += p; per.append(sum(c) / q if q > 0 else float("inf"))
    per.sort(); ok = Q > 0
    return dict(c=sum(tot) / Q if ok else float("inf"), L=[x / Q if ok else float("inf") for x in tot], net=Q / n, phys=P / n, lo=per[n // 10], hi=per[9 * n // 10], under=sum(x <= T for x in per) / n)
def bis(f, lo, hi):                                       # root of falling f
    for _ in range(50):
        m = (lo + hi) / 2
        if f(m) > 0: lo = m
        else: hi = m
    return hi
def main():
    good = ("wol", "dio", "fw", "fd", "acid", "soil", "sea", "hold", "out")
    best = {k: float(d[3] if k in good else d[1]) for k, d in I.items()}
    res, rat, led, bud, chg, rec, gap, chk = [], [], [], [], [], [], [], []
    never, road = .5, 1e7; limit = "net tonnes of CO2 per tonne of rock"
    cases = (("CHAIN", "wollastonite on farmland, yield built from the rock and its losses (headline)", dict()),
             ("PLAN", "wollastonite on farmland, yield at the seller's contract plan (0.32 net t per t)", dict(k=K)),
             ("RECORD", "wollastonite on farmland, first reporting year counted as if it were the whole removal (0.036 net t per t; not an estimate)", dict(y=REC, wait=False)))
    E = {}
    for key, name, kw in cases:
        b, lb, qb, pb = b_(**kw); e = mc(**kw); E[key] = (b, lb, qb, pb, e)
        fl = run(best, **({} if key != "RECORD" else kw)); fl = sum(fl[0]) / fl[1] if fl[1] > 0 else float("inf")
        d = e["c"] + road / (1 - never) * .0897 / e["net"] if e["net"] > 0 else float("inf"); first = mc(NS, S=34000., **kw)["c"]
        kw0 = {**kw, "wait": False}; b0 = b_(**kw0)[0]; e0 = mc(NS, **kw0)
        yn = lambda x: "yes" if x <= T else "no"; q3 = lambda x: "%.3f" % (x / C0) if x < float("inf") else "no net removal"
        res.append([key, name, C0, T, fl, b, b / C0 * 100, e["c"], e["c"] / C0 * 100, e["lo"], e["hi"], d, d / C0 * 100, first, b0, b0 / C0 * 100, e0["c"], e0["c"] / C0 * 100, pb / ROCK, qb / ROCK, e["phys"] / ROCK, e["phys"], e["under"] * 100])
        if key != "RECORD": rat.append(["ontario", "Seeley's Bay, Ontario (farms within 150 km)", "A (bicarbonate, if it reaches the sea)", C0, T, name, "about 3 programmes with ten years of record (1 operates)", fl, b, e["c"], d, never, first, q3(fl), q3(b), q3(e["c"]), q3(d), yn(e["c"]), yn(d), max(e["phys"], 0.), limit])
        for var, c in () if key == "RECORD" else (("current cost (T3)", C0), ("floor (T3)", fl), ("if it works (T3)", b), ("steady expected (S20)", e["c"]), ("expected (E20)", d)):
            cur = var.startswith("current")
            led.append(["wollastonite (S20): " + name, var, "AI calculation on operator statements", "2025", "", "", c, fl, "A", "" if cur else max(e["phys"], 0.) / 1e6, "machine in the same place, as designed (Quebec's figure)" if cur else "; ".join(L), "" if cur else "supplier's contract price; haulage and spreading quotes; registry record; dust; taxes", limit, "sources.csv", "N" if cur else "S,D,A,N"])
        if lb:
            for l, a, x, z in zip(L, ALLOW, lb, e["L"]): bud.append([key, l, a, x, z])
            bud += [[key, "reserve", 20, 0., 0.], [key, "total", T, b, e["c"]]]
    on = set(); prev = E["CHAIN"][0]; gap.append(["(b)", prev, ""])
    for lab, ks in (("price of rock, haulage, spreading", ("rock", "haul", "spread")), ("staff, monitoring, registry", ("ovh", "mon", "fee")), ("rock make-up and share weathered", ("wol", "dio", "fw", "fd")),
                    ("losses, sulphur, emissions", ("acid", "soil", "sea", "sul", "em")), ("longer wait", ("wait",)), ("fields giving nothing, credit withheld", ("fail", "hold")), ("less rock spread: (c)", ("out",))):
        on |= set(ks); x = mc(N, on)["c"]; gap.append(["+ " + lab, x, x - prev]); prev = x
    flat = {k: B[k] for k in COSTS}; sure = {k: B[k] for k in I if k not in COSTS}
    def ch(lab, fix=None, **kw): chg.append([lab, b_(fix, **kw)[0], mc(NS, None, fix, **kw)["c"], b_(fix, wait=False, **kw)[0], mc(NS, None, fix, wait=False, **kw)["c"], T])
    ch("as the headline")
    ch("rock free at the quarry", {"rock": 0.}); ch("no haulage cost", {"haul": 0.}); ch("rock $15, haulage $6, spreading $9", {"rock": 15., "haul": 6., "spread": 9.})
    ch("monitoring free", {"mon": 0., "fee": 0.}); ch("all wollastonite weathers", {"fw": 1.}); ch("no acid, soil, river or sea loss", {"acid": 1., "soil": 1., "sea": 1.})
    ch("all wollastonite weathers, no losses", {"fw": 1., "acid": 1., "soil": 1., "sea": 1.}); ch("croprock's best losses (0.95, 0.95, 0.95)", {"acid": .95, "soil": .95, "sea": .95})
    ch("strong acids do 38 %", {"acid": .62}); ch("contract plan's yield", None, k=K); ch("contract plan's yield, rock $15, haulage $6, spreading $9", {"rock": 15., "haul": 6., "spread": 9.}, k=K)
    ch("contract plan's yield met in full everywhere; only costs vary", sure, k=K)
    ch("first reporting year counted as the whole yield (not an estimate)", None, y=REC)
    ch("half of the weathering product stays as soil carbonate (soil factor 0.75)", {"soil": .75}); ch("all of it stays as soil carbonate (soil factor 0.50)", {"soil": .5})
    ch("rock at the 2021 list price ($32) and CAD 54 delivered ($12 haul), 2025 dollars", {"rock": 32., "haul": 12.})
    def alt(lab, new):
        old = {k: I[k] for k in new}; I.update({k: (I[k][0], *v, *I[k][4:]) for k, v in new.items()}); ch(lab); I.update(old)
    alt("spreads: author's fw (0.45-0.80-0.97) and fail (0-0.05-0.15), before the check", {"fw": (.45, .80, .97), "fail": (0., .05, .15)})
    alt("spreads: the author's first run (wait 2-4-12, acid 0.50-0.75-0.92, fail 0-0.08-0.25, fw 0.45-0.80-0.97)", {"wait": (2., 4., 12.), "acid": (.5, .75, .92), "fw": (.45, .80, .97)})
    alt("spreads: every mode at (b)'s value", {k: (I[k][1], float(I[k][0]), I[k][3]) for k in I})
    per = sum(B[k] for k in ("rock", "haul", "spread", "ovh")) + B["mon"] / ROCK
    def mark(cost, lag): return bis(lambda y: cost + B["fee"] * y - T * ((y + B["em"]) / (1.075 ** B["wait"] if lag else 1.) - B["em"]), .001, 3.)
    u0 = E["CHAIN"][3] / ROCK
    need = bis(lambda m: mc(20000, k=m)["c"] - T, 1., 20.)
    chk += [["cost per t of rock, spread and monitored, $", per], ["delivered and spread, before overhead and monitoring, $", B["rock"] + B["haul"] + B["spread"]],
            ["PASS MARK (b): net t per t of rock needed, wait not charged", mark(per, False)], ["PASS MARK (b): same, wait charged", mark(per, True)],
            ["PASS MARK (b) at CAD 54 delivered (2021), $12 spreading, overhead, monitoring; wait not charged", mark(54 * CAD + 12 + 7 + B["mon"] / ROCK, False)],
            ["PASS MARK (c): central net t per t the chain would need so that (c) is $202, wait charged", need * gross(B) - B["sul"] - B["em"]],
            ["net t per t of rock carried in (b)", u0], ["same after the wait is charged", E["CHAIN"][2] / ROCK], ["seller's contract plan, 28,900 / 90,000", PLAN], ["first reporting year, 1,209 / 34,000", REC],
            ["first reporting year as a share of the plan's total, %", REC / PLAN * 100], ["first reporting year per ha, t", 1209 / 5670], ["dose in the record, t/ha", 34000 / 5670], ["dose in the contract, t/ha (30,000 acres)", 90000 / (30000 * .4047)],
            ["Barclays: 6,538 t on 10,000 acres at 6 t/ha, net t per t if spread once", 6538 / (4047 * 6.)], ["all calcium and magnesium, CaO 24.6 MgO 5.76, t CO2 per t", 88.02 * (.246 / 56.08 + .0576 / 40.30)],
            ["wollastonite part, CaO 24.6 MgO 5.76", 88.02 * (.246 / 56.08 - .0576 / 40.30)], ["wollastonite part, Ca 18.9 Mg 4.0", 88.02 * (.189 / 40.08 - .04 / 24.305)], ["wollastonite part, CaO 29.8 MgO 4.63 less calcite 3.8 %", 88.02 * (.298 / 56.08 - .0463 / 40.30 - .038 / 100.09)],
            ["wollastonite part, X-ray 49 %", 88.02 * .49 / 116.16], ["diopside part, X-ray 20.4 %", 176.04 * .204 / 216.55], ["(plan + emissions) over the wollastonite part at 0.31", (PLAN + B["em"]) / .31],
            ["Woodstock field: carbonate CO2 gained per t of rock, 20 weeks, less carbonate in the rock", .40 / 5 - .0092], ["share of wollastonite that implies (carbonate holds half)", (.40 / 5 - .0092) / .155],
            ["Alliston field: same, per t of rock (more than wollastonite can hold as carbonate)", .32 / 1.24], ["draws at or under $202, %", E["CHAIN"][4]["under"] * 100], ["same at the contract's yield, %", E["PLAN"][4]["under"] * 100],
            ["land a year at 6 t/ha, ha", ROCK / 6], ["years of rock in 18 Mt", 18e6 / ROCK], ["net t a year in (b), not discounted", E["CHAIN"][3]], ["net t in the whole deposit at (c)'s yield", 18e6 * E["CHAIN"][4]["phys"] / (ROCK * .7833)],
            ["C0 with Ontario grid power ($75 a MWh, 0.07 t/MWh [A])", (1010 - 9.8 + 9.8 * 75 / 47) * .911 / (.94 - .29 * .07)], ["20 % of the low machine case, $616", .2 * 616],
            ["contract price (trade-page estimate, over $5M / 28,900)", 5e6 / 28900], ["Lithos contract price (basalt)", 57.1e6 / 154240], ["yield at which cost equals $362, wait not charged", per / (362 - B["fee"])], ["revenue per t of rock at the plan's yield and $173", 5e6 / 90000]]
    # reconciliations
    rec.append(["A. (b) to contract prices", "(b), wait charged", E["CHAIN"][0]]); rec.append(["A", "wait not charged", b_(wait=False)[0]])
    rec.append(["A", "and yield as the contract plans: compare over $173 (trade estimate) for this rock", b_(k=K, wait=False)[0]]); rec.append(["A", "average price of such credits (Frontier)", 362.]); rec.append(["A", "basalt supplier's contract (Lithos)", 57.1e6 / 154240])
    s = {"rock at gate": 3., "haul": 3.5, "spread": 6., "farmer": 2.}; y, m = .12, 17.; f = lambda o: sum(s.values()) * (1 + o) / y + m
    rec.append(["B. Sao Paulo basalt to this note", "basalt (b): rock 3, haul 3.5, spreading 6, farmer 2, overhead 10 %, yield 0.12, monitoring 17", f(.1)])
    s["rock at gate"] = 25.; rec.append(["B", "rock $25 instead of $3", f(.1)]); s["haul"] = 9.; rec.append(["B", "80 km instead of 40", f(.1)]); s["spread"] = 12.; rec.append(["B", "spreading $12 instead of $6", f(.1)])
    s["farmer"] = 7.; rec.append(["B", "staff and overhead $7", f(0.)]); m = B["mon"] / ROCK / y + 5; rec.append(["B", "monitoring as here", f(0.)]); y = u0; m = B["mon"] / ROCK / y + 5; rec.append(["B", "yield as here", f(0.)]); rec.append(["B", "wait charged: (b)", E["CHAIN"][0]]); rec.append(["B", "basalt (c), for comparison with (c) here", 232.]); rec.append(["B", "(c) here", E["CHAIN"][4]["c"]])
    rec.append(["C. rough sum to this note", "rough (b): 48 / 0.33 + 30", 48 / .33 + 30]); rec.append(["C", "its (c)", 258.]); rec.append(["C", "its (b), rock cost lines as here (53)", 53 / .33 + 30]); rec.append(["C", "monitoring as here", 53 / .33 + B["mon"] / ROCK / .33 + 5]); rec.append(["C", "yield as here instead of 0.33", per / u0 + 5]); rec.append(["C", "wait charged: (b)", E["CHAIN"][0]]); rec.append(["C", "risks: (c)", E["CHAIN"][4]["c"]])
    w("inputs.csv", ["input", "if_works", "low", "mode", "high", "what", "tag", "basis"], [[k, *map(str, v)] for k, v in I.items()])
    w("results.csv", "case,design,C0,target,floor_a,works_b,b_pct,expected_c,c_pct,c_p10,c_p90,road_d,d_pct,first_programme,b_no_wait,b_no_wait_pct,c_no_wait,c_no_wait_pct,b_net_per_t_rock,b_net_per_t_rock_wait_charged,c_net_per_planned_t_rock,c_net_t_per_year,draws_under_target_pct".split(","), res)
    w("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","), rat)
    w("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
    w("budget.csv", ["case", "line", "allowed", "if_it_works", "expected"], bud); w("gap.csv", ["risk added in turn", "usd_per_net_t", "added"], gap)
    w("changes.csv", ["single change", "b", "c", "b_no_wait", "c_no_wait", "target"], chg); w("reconcile.csv", ["table", "step", "usd_per_net_t"], rec); w("checks.csv", ["check", "value"], chk)
    for t in (res, bud, gap, chg, rec, chk):
        print()
        for r in t: print(*(f3(x) for x in r), sep=" | ")
if __name__ == "__main__": main()
