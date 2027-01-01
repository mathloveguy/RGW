#!/usr/bin/env python3
"""Expected (E20) cost of piping Lake Magadi's soda brine to the Indian Ocean.
Standard library, no network, deterministic (seed 20261231, 200,000 draws a case). AI desk model, nothing measured.
2025 USD per net tonne. Tags: S opened source, N study note, D derived, A assumed, U search summary or recall.
Writes inputs.csv, results.csv, thresholds.csv, ledger.csv. sources.csv is by hand."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N, NT, INF = 20261231, 200_000, 40_000, math.inf      # NT: draws for thresholds and drivers
CRF, CLOSURE, EUR, FTE = .075, .10, 1.13, 120000.           # study conventions, as in consent_e20
CO2 = 44.01e-6                                              # t per mol
QREF = 38.3                                                 # million m3/y, Mzima II design flow, 105,000 m3/day [S]
# registry tiers (EUR/t) as in ../consent_e20/consent_e20.py [N]
PURO = [(2000,10),(5000,8),(10000,7.75),(20000,7.5),(30000,7),(40000,6.66),(50000,6.33),(60000,6),(70000,5.5),(80000,5),
        (90000,4.5),(100000,4),(125000,3.5),(150000,3.25),(175000,3),(200000,2.75),(250000,2.5),(300000,2.25),(350000,2.2),
        (400000,2.1),(450000,2),(500000,1.75),(600000,1.5),(700000,1.35),(800000,1.2),(900000,1.05),(1000000,.9),
        (2000000,.75),(3000000,.7),(4000000,.66),(5000000,.61),(6000000,.57),(1e12,.53)]
def fee(t):
    if t <= 1000: return 13400 * EUR
    return 1400 * EUR + next(f for u, f in PURO if t <= u) * EUR * t

# ---------------------------------------------------------------- inputs: name, low, mode, high, unit, tag, basis
I = [
 ("eta", .80, .81, .83, "mol/eq", "N+A", "sea uptake per unit of carbon-free alkali; waters/carbonate gives 0.819 at 25 C; the coast is warmer"),
 ("f", .55, .80, .94, "share", "N", "share of the air-sea exchange completed; 0.71-0.94 from the ocean-model plateau, lower end for poor sites (waters/carbonate)"),
 ("alk", 2.2, 3.0, 4.0, "eq/L", "D on S+A", "strength in the pipe; lake brine 4.35 (Eugster Table 1, M17.3) must be thinned or it may crystallise where the route is cool"),
 ("km", 500, 572, 680, "km", "N+A", "440 km straight line x 1.3 (evidence/soda_lakes); no route survey exists"),
 ("pipe", 1.0, 1.6, 2.6, "million USD/km at 38.3 million m3/y", "D on S+A", "Mzima II water pipeline: USD 389 M, 220 km, 105,000 m3/day = 1.77 with stations and tanks (Kenya Investment Authority)"),
 ("lift", 500, 900, 1300, "m", "A", "lake near 600 m up to the rift shoulder; friction taken by the fall beyond it; no profile read"),
 ("power", .06, .10, .16, "USD/kWh", "A", "no large-user tariff could be read"),
 ("lakeworks", 60, 150, 350, "million USD at 38.3", "A", "wells, leaching field, solvent water, power line"),
 ("stations", 40, 90, 180, "million USD at 38.3", "A", "extra pump stations for the shoulder, brine-proof"),
 ("outfall", 40, 100, 250, "million USD at 38.3", "A", "long diffuser: about 2,300-fold dilution per eq/L is needed (evidence/soda_lakes)"),
 ("overrun", .9, 1.2, 2.0, "multiplier on capital", "A", "first of a kind, no survey"),
 ("om", .015, .025, .04, "share of capital a year", "A", "study range"),
 ("staff", 4, 8, 15, "million USD/y at 38.3", "A", "about 200-500 people and security"),
 ("treatcost", .3, .6, 2.0, "USD/m3", "N+A", "0.5 in hybrids for arsenic; fluoride at 1.6 g/kg would cost more"),
 ("avail", .75, .90, .95, "share of design flow", "A", "pipeline and power outages"),
 ("nf", .90, .94, .97, "net factor", "D+A", "0.97 in soda_lakes; less for steel (about 1 %) and pumping power (about 1-2 %)"),
 ("mrv1", .30, .55, 1.0, "million USD/y at 100,000 t", "N", "consent_e20 mrv1, grows with tonnes to the power 0.26"),
 ("protocol", .3, 1.0, 3.0, "million USD once", "N", "consent_e20"),
 ("ovh", .10, .20, .30, "overhead on monitoring, staff", "N", "consent_e20"),
 ("desk", .5, 1.0, 3.0, "million USD once", "A", "sampling (arsenic first), first talks"),
]
RANGE = {x[0]: x[1:4] for x in I}
CH = [("treat", .50, "treatment ordered when consent carries no conditions", "A", "no arsenic value was found; fluoride 1,640 mg/kg [S]; always ordered under conditions"),
      ("poor", .15, "runaway carbonate formation or fast sinking halves uptake", "A", "waters note: efficiency can fall from 0.8 to 0.1"),
      ("zero", .05, "no additional uptake", "A", "never measured in the field; E20 rule 4"),
      ("stop", .15, "operation halted after building; 20-100 % of its life lost, capital still paid", "A on S", "Magadi soda works halted by the state in July 2026; Lamu coal licence cancelled 2019, upheld 2025")]
P = {c[0]: c[1] for c in CH}
# designs: flow so that inputs at their modes give the named net tonnes. r = carbon already in the soda, per eq
D = {
 "inflow only": dict(target=None, soda=.5e6 * .75, r=(.504, .62, .667), res=(1, 3, 10), water=(0, .02, .10), dev=(4, 9, 22)),
 "1 Mt a year": dict(target=1e6, r=(.52, .60, .66), res=(5, 20, 60), water=(.02, .10, .30), dev=(8, 20, 50)),
 "1 Mt a year, kind chemistry": dict(target=1e6, r=(.50, .504, .55), alk=(3.9, 4.35, 4.5), res=(5, 20, 60), water=(0, .02, .10), dev=(8, 20, 50)),
 "3 Mt a year": dict(target=3e6, r=(.58, .635, .667), res=(12, 45, 130), water=(.10, .40, 1.0), dev=(12, 30, 75)),
}
RWHY = {"inflow only": "left alone, the brine would take up CO2 and settle as trona (0.667), so little of the 0.504 as analysed is extra",
        "1 Mt a year": "pore brine (about 0.51-0.58, Eugster Table 1) lasts roughly 10-20 years, then dissolved trona at 0.667",
        "1 Mt a year, kind chemistry": "all brine as analysed at the surface and piped undiluted; the pore brine would last about 13 years even if all were recovered",
        "3 Mt a year": "pore brine gone in a few years; mostly dissolved trona at 0.667"}
# consent: (granted, granted with costly conditions). No data behind them [A]
ODDS = {"central": {"inflow only": (.05, .10), "1 Mt a year": (.03, .07), "1 Mt a year, kind chemistry": (.03, .07), "3 Mt a year": (.015, .035)},
        "unfavourable": {"inflow only": (.015, .035), "1 Mt a year": (.01, .02), "1 Mt a year, kind chemistry": (.01, .02), "3 Mt a year": (.003, .010)},
        "favourable": {"inflow only": (.10, .20), "1 Mt a year": (.08, .17), "1 Mt a year, kind chemistry": (.08, .17), "3 Mt a year": (.04, .10)}}
EARLY = .75     # share of refusals plain after the first talks [N, consent_e20]

def mode_uptake(d):                               # t net per m3 at modes, plant working
    m = lambda k: d.get(k, RANGE[k])[1]; r = d["r"][1]
    return m("alk") * 1000 * CO2 * (m("eta") - r) * m("f") * m("nf")
def flow(name):                                   # design flow, million m3/y
    d = D[name]
    if d["target"]: return d["target"] / (mode_uptake(d) * RANGE["avail"][1]) / 1e6
    return d["soda"] / 53.0 * 1e6 / (RANGE["alk"][1] * 1000) / 1e6     # new soda after the works' quarter [S]

def draws(name, n, seed=SEED):
    rng = random.Random(seed); t = rng.triangular; d = D[name]; out = []
    for _ in range(n):
        x = {k: t(a, c, b) for k, (a, b, c) in ((k, d.get(k, v)) for k, v in RANGE.items())}
        for k in ("r", "res", "water", "dev"): a, b, c = d[k]; x[k] = t(a, c, b)
        u = [rng.random() for _ in range(6)]
        x["treat"], x["early"], x["state"] = u[0] < P["treat"], u[3] < EARLY, u[4]
        x["good"] = 0. if u[1] < P["zero"] else .5 if u[1] < P["zero"] + P["poor"] else 1.
        x["life"] = 1 - (.2 + .8 * u[5]) if u[2] < P["stop"] else 1.
        out.append(x)
    return out

def works(x, q, cond, lines=False):
    """(yearly cost, net t) once built. q: design flow, million m3/y"""
    s = q / QREF
    vol = q * 1e6 * x["avail"] * x["life"]
    net = vol * x["alk"] * 1000 * CO2 * (x["eta"] - x["r"]) * x["f"] * x["good"] * x["nf"]
    k = x["overrun"] * (1.25 if cond else 1.) * 1.12 * 1e6        # 1.12: interest while building [A]
    pipe = x["km"] * x["pipe"] * s ** .5 * k
    other = ((x["lakeworks"] + x["stations"]) * s ** .7 + x["outfall"] * s ** .6) * k
    cap = pipe + other
    kwh = 1.25 * 9.81 * x["lift"] / 3600 / .75                     # per m3, density 1.25, 75 % efficient
    staff = x["staff"] * 1e6 * s ** .5 * x["life"]
    mrv = x["mrv1"] * 1e6 * (max(net, 5000.) / 1e5) ** math.log10(1 / .55) * (1.5 if cond else 1.) * x["life"]
    L = {"pipe": pipe * (CRF * (1 + CLOSURE) + x["om"] * x["life"]), "lake works, stations, outfall": other * (CRF * (1 + CLOSURE) + x["om"] * x["life"]),
         "pumping power": vol * kwh * x["power"], "treatment": vol * x["treatcost"] if cond or x["treat"] else 0.,
         "solvent water": vol * x["water"], "staff and overhead": staff * (1 + x["ovh"]) + mrv * x["ovh"],
         "payments for soda, soda works, land, communities": x["res"] * 1e6 * x["life"],
         "monitoring and registry": mrv + x["protocol"] * 1e6 * CRF + (fee(net) if net > 0 else 0.),
         "studies and permits": (x["desk"] + x["dev"]) * 1e6 * CRF}
    return (L if lines else sum(L.values())), net

def case(X, q, pf, pp):
    """one state drawn per world; returns lists of cost and net"""
    c, t = [], []
    for x in X:
        if x["state"] < pf + pp: a, b = works(x, q, x["state"] >= pf)
        else: a, b = (x["desk"] + (0 if x["early"] else x["dev"])) * 1e6 * CRF, 0.
        c.append(a); t.append(b)
    return c, t

def means(X, q):
    """state means over all worlds: common draws across the odds, no sampling of the permit"""
    n = len(X); g = [works(x, q, False) for x in X]; h = [works(x, q, True) for x in X]
    no = sum((x["desk"] + (0 if x["early"] else x["dev"])) * 1e6 * CRF for x in X) / n
    return (sum(a for a, _ in g) / n, sum(b for _, b in g) / n), (sum(a for a, _ in h) / n, sum(b for _, b in h) / n), no
def mix(m, pf, pp):
    c = pf * m[0][0] + pp * m[1][0] + (1 - pf - pp) * m[2]; t = pf * m[0][1] + pp * m[1][1]
    return c / t, t

def kind13(X, q, pf, pp):
    """kind chemistry with the capital charge of a 13-year life at 7.5 %"""
    global CRF
    old, CRF = CRF, .075 / (1 - 1.075 ** -13)
    try: return mix(means(X, q), pf, pp)[0]
    finally: CRF = old

def sig(x, k=3):
    if x is None: return "never"
    if x == INF: return "no removal"
    if x == 0: return "0"
    return f'{float(f"{x:.{k}g}"):.10g}'
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
LOWGOOD = ("km", "pipe", "lift", "power", "lakeworks", "stations", "outfall", "overrun", "om", "staff", "treatcost", "mrv1", "protocol", "ovh", "desk")
def fixed(name, how):                              # every input at its mode or its favourable end, plant works, granted
    x = {}
    for k, v in [(k, D[name].get(k, v)) for k, v in RANGE.items()] + [(k, D[name][k]) for k in ("r", "res", "water", "dev")]:
        x[k] = v[1] if how == "mode" else v[0] if k in LOWGOOD + ("r", "res", "water", "dev") else v[2]
    x.update(treat=False, early=False, state=0., good=1., life=1.); return x

def bridge(X, pf, pp):
    """Second session: move the chosen design's inputs, step by step, back to those of the author's earlier rough
    estimate (USD 179, a different script with its own structure). Cumulative, so the order matters."""
    rng = random.Random(SEED + 77); tri = lambda a, c, b: rng.triangular(a, b, c)
    Y = [dict(x) for x in X]
    old = [dict(pipe=tri(.8, 1.4, 2.5), lift=tri(200, 500, 1200), plant=tri(50, 120, 300), dev=tri(5, 15, 40),
                f=tri(.5, .7, .8), r=rng.uniform(.60, .667)) for _ in Y]
    q = flow("1 Mt a year"); out = [["bridge: as in this note", "USD/net t", "", sig(mix(means(Y, q), pf, pp)[0])]]
    mode = dict(eta=.81, f=.8, r=.60, alk=3.0)
    def step(label, change, newmode=None):
        nonlocal q
        for x, o in zip(Y, old): x.update(change(x, o))
        if newmode:
            mode.update(newmode)
            q = 1e6 / (mode["alk"] * 1000 * CO2 * (mode["eta"] - mode["r"]) * mode["f"] * .94 * .90) / 1e6
        out.append(["bridge: " + label, "USD/net t", "", sig(mix(means(Y, q), pf, pp)[0])])
    step("then no halts and no halved uptake", lambda x, o: {"life": 1., "good": 1. if x["good"] else 0.})
    step("then no payments for soda, works, land, communities", lambda x, o: {"res": 0.})
    step("then no capital overrun or interest while building", lambda x, o: {"overrun": 1 / 1.12})
    step("then earlier lake works and outfall", lambda x, o: {"lakeworks": o["plant"], "stations": 0., "outfall": 0.})
    step("then earlier pipe price and lift", lambda x, o: {"pipe": o["pipe"] * (38.3 / 33.5) ** .5, "lift": o["lift"]})
    step("then earlier staff, studies, water and power price", lambda x, o: {"staff": 2. * (38.3 / q) ** .5, "ovh": 0.,
         "dev": o["dev"], "desk": 0., "water": .1, "power": .09})
    step("then earlier sea chemistry (0.847, share completed 0.67, availability x net 0.93)",
         lambda x, o: {"eta": .847, "f": o["f"], "avail": .93, "nf": 1.}, dict(eta=.847, f=.7))
    step("then earlier carbon in the soda (0.60-0.667)", lambda x, o: {"r": o["r"]}, dict(r=.65))
    step("then earlier strength, 4.3 eq/L undiluted", lambda x, o: {"alk": 4.3}, dict(alk=4.3))
    return out

def main():
    rows = [[*x] for x in I]
    for n, d in D.items():
        for k, unit, why in (("r", "mol C/eq", RWHY[n]), ("res", "million USD/y", "royalty, soda works, land, communities; the works sold 286.6 kt at USD 218.5 in FY26, about 63 M [U]"),
                             ("water", "USD/m3", "water to dissolve or thin; springs give about 95 million m3 a year [D on S]"), ("dev", "million USD once", "design, impact study, permits")):
            rows.append([f"{k} ({n})", *d[k], unit, "D on S+A" if k == "r" else "A", why])
        if "alk" in d: rows.append([f"alk ({n})", *d["alk"], "eq/L", "D on S", "surface brine as analysed, no thinning"])
        rows.append([f"design flow ({n})", "", sig(flow(n)), "", "million m3/y", "D", "operator's choice"])
    for k, p, what, tag, why in CH: rows.append([k, "", p, "", "chance", tag, what + "; " + why])
    for o, v in ODDS.items():
        for n, (a, b) in v.items(): rows.append([f"consent odds, {o} ({n})", "", f"{a} / {b} / {round(1 - a - b, 4)}", "", "granted / with conditions / refused", "A", "no data; judged from precedents in the README"])
    write("inputs.csv", ["input", "low", "mode", "high", "unit", "tag", "basis"], rows)

    res, led, cost, small = [], [], {}, {}
    for n in D:
        q = flow(n); X = draws(n, N); small[n] = X[:NT]; m = means(X, q)
        best = works(fixed(n, "best"), q, False); mid = works(fixed(n, "mode"), q, False)
        for o, v in ODDS.items():
            pf, pp = v[n]; e, t = mix(m, pf, pp); cost[n, o] = e
            c, b = case(X, q, pf, pp)
            per = sorted(a / y if y > 0 else INF for a, y in zip(c, b)); w = lambda p: per[int(p * (N - 1))]
            held = sorted(z for z in per if z < INF)
            le = lambda z: sum(1 for y in per if y <= z) / N
            res.append([n, o, sig(e), sig(t), sig(w(.1)), sig(w(.5)), sig(w(.9)), sig(1 - len(held) / N), sig(le(20), 2), sig(le(50), 2), sig(le(100), 2),
                        sig(held[int(.1 * len(held))]), sig(held[len(held) // 2]), sig(held[int(.9 * len(held))]), sig(best[0] / best[1]), sig(mid[0] / mid[1]), sig(q)])
            miss = "route survey; arsenic analysis; compensation is guessed; ecological damage; crossing community land; crystallising in the pipe; no project exists"
            if e <= 100: miss = "PAPER CASE: " + miss
            led.append(["soda-lake brine piped to the sea, Lake Magadi (class A)", f"expected (E20) {n}, {o} odds", "AI model on desk inputs; judged chances", 2025, "", "", sig(e), sig(w(.1)) if w(.1) < INF else "", "A",
                        f"{t / 1e6:.3g}", "studies and permits (also when refused); pipe; pumping; lake works; outfall; treatment; water; payments; staff; monitoring; registry; overhead; closure; halted operation", miss,
                        "distance to the sea; carbon already in the soda; consent", "eugster1970;mzima;kba;dte2025;tcml;soda_lakes;consent_e20", "D on A, S, N"])
        hc = (m[0][0] / m[0][1], m[1][0] / m[1][1])
        res.append([n, "consent held, no conditions (not E20)", sig(hc[0]), sig(m[0][1])] + [""] * 10 + [sig(best[0] / best[1]), sig(mid[0] / mid[1]), sig(q)])
        res.append([n, "consent held, with conditions (not E20)", sig(hc[1]), sig(m[1][1])] + [""] * 10 + [sig(best[0] / best[1]), sig(mid[0] / mid[1]), sig(q)])
    write("results.csv", ["design", "odds", "expected_usd_per_net_t", "expected_net_t_per_y", "p10", "median", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100",
                          "p10_if_any_removal", "median_if_any_removal", "p90_if_any_removal", "floor_all_favourable", "central_all_modes_if_it_works", "design_flow_million_m3_y"], res)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)

    # ---- thresholds, drivers, lines: 1 Mt design, central odds, first 40,000 worlds
    n = n0 = "1 Mt a year"; q = flow(n); X = small[n]; pf, pp = ODDS["central"][n]; T = []
    def ex(change=None, odds=(pf, pp), q=q): return mix(means([{**x, **change(x)} for x in X] if change else X, q), *odds)[0]
    base = ex(); T.append(["base, 40,000 draws", "", "", sig(base)])
    def solve(fn, target, lo, hi):                 # fn rises with its argument; largest value that meets target
        if fn(lo) > target: return None
        if fn(hi) <= target: return hi
        for _ in range(12):
            z = (lo + hi) / 2
            if fn(z) <= target: lo = z
            else: hi = z
        return lo
    def add(label, fn, lo, hi, unit):
        for tg in (100, 50, 20): z = solve(fn, tg, lo, hi); T.append([label, unit, tg, sig(z, 2)])
    K = "1 Mt a year, kind chemistry"; XK, qk = small[K], flow(K)
    kind = lambda km, odds, cut=1.: mix(means([{**x, "km": km, "lift": x["lift"] * min(1., km / 300), "overrun": x["overrun"] * cut} for x in XK], qk), *odds)[0]
    add("one factor on every capital line", lambda z: ex(lambda x: {"overrun": x["overrun"] * z}), 0, 1, "of today's capital, at most")
    add("pipe price alone", lambda z: ex(lambda x: {"pipe": z}), 0, 3, "million USD/km at 38.3 million m3/y, at most")
    add("carbon already in the soda alone", lambda z: ex(lambda x: {"r": z}), 0, .7, "mol/eq, at most (brine 0.504, trona 0.667)")
    bare = lambda km: mix(means([{**x, "km": km, "lift": x["lift"] * min(1., km / 300), "treatcost": 0., "res": 0., "power": 0.} for x in XK], qk), pf, pp)[0]
    add("kind chemistry, distance to the sea alone (lift shrinks below 300 km)", lambda k: kind(k, (pf, pp)), 1, 700, "km of pipe, at most")
    add("the same with treatment, power, soda and all payments free", bare, 1, 700, "km of pipe, at most")
    f3 = fixed("3 Mt a year", "best"); f3.update(r=.504, alk=4.35); a, b = works(f3, flow("3 Mt a year"), False)
    T.append(["floor if the 3 Mt pipe carried only undiluted brine as analysed, every input favourable", "USD/net t", "", sig(a / b)])
    T.append(["net t/y in that floor", "t/y", "", sig(b)])
    for lab, ch in (("pipe free", lambda x: {"pipe": 0.}), ("pipe and lift free", lambda x: {"pipe": 0., "lift": 0.}), ("brine as analysed all along (0.504)", lambda x: {"r": .504}),
                    ("undiluted lake brine, 4.35 eq/L", lambda x: {"alk": 4.35}), ("both of the last two", lambda x: {"r": .504, "alk": 4.35}),
                    ("no treatment unless conditions", lambda x: {"treat": False}), ("no payments for the soda or the works", lambda x: {"res": 0.}), ("no halt, uptake as planned", lambda x: {"life": 1., "good": 1.})):
        T.append(["what if: " + lab, "USD/net t", "", sig(ex(ch))])
    T.append(["what if: kind chemistry, capital repaid in the 13 years the pore brine could last (12.3 % a year)", "USD/net t", "", sig(kind13(XK, qk, pf, pp))])
    T.append(["what if: consent certain, no conditions (not E20)", "USD/net t", "", sig(ex(None, (1., 0.)))])
    rk = []
    for k in list(RANGE) + ["r", "res", "water"]:
        v = sorted(x[k] for x in X); a, b = v[NT // 10], v[9 * NT // 10]
        rk.append((k, a, b, ex(lambda x: {k: a}), ex(lambda x: {k: b})))
    rk.sort(key=lambda z: -abs(z[4] - z[3]))
    for k, a, b, c1, c2 in rk[:8]: T.append([f"driver: {k} at 10th / 90th percentile ({sig(a)} / {sig(b)})", "USD/net t", "", f"{sig(c1)} / {sig(c2)}"])
    tot, tn = {}, 0.
    for x in X:
        L, t = works(x, q, False, True); tn += t
        for k, v in L.items(): tot[k] = tot.get(k, 0) + v
    for k, v in tot.items(): T.append(["line, consent held: " + k, "USD/net t", "", sig(v / tn)])
    # ---- deposit arithmetic [D on S]
    for n in D:
        q = flow(n); soda = q * 1e6 * RANGE["avail"][1] * RANGE["alk"][1] * 1000 * 53e-6
        if n == "inflow only": soda = D[n]["soda"]
        T += [[f"soda removed, {n}", "Mt Na2CO3/y", "", sig(soda / 1e6)], [f"times the new input of 0.5 Mt/y, {n}", "", "", sig(soda / .5e6)]]
        if n != "inflow only": T += [[f"years the 3 Gt deposit lasts, {n}", "years", "", sig(3e9 / soda)], [f"lake bed lowered (75 km2, density 2), {n}", "cm/y", "", sig(soda / (75e6 * 2) * 100)]]
        T += [[f"fluoride to the sea at 1,640 mg/kg per 4.35 eq/L brine of 1.28, {n}", "t/y", "", sig(q * 1e6 * RANGE["avail"][1] * RANGE["alk"][1] / 4.35 * 1.64 * 1.28 / 1000)],
              [f"design flow as share of all spring input (95 million m3/y), {n}", "", "", sig(q / 94.9)]]
    eq = (101000 / 30.005 + 1860 / 61.02) * 1.28 / 1000
    T += [["cost with every capital line at zero", "USD/net t", "", sig(ex(lambda x: {"overrun": 0.}, q=flow(n0)))],
          ["brine M17.3 alkalinity", "eq/L", "", sig(eq)], ["brine M17.3 carbon per equivalent", "mol/eq", "", sig((101000 / 60.01 + 1860 / 61.02) / (101000 / 30.005 + 1860 / 61.02))],
          ["pore brine M22 carbon per equivalent", "mol/eq", "", sig((58500 / 60.01 + 14700 / 61.02) / (58500 / 30.005 + 14700 / 61.02))],
          ["pore brine M37B carbon per equivalent", "mol/eq", "", sig((77800 / 60.01 + 2400 / 61.02) / (77800 / 30.005 + 2400 / 61.02))],
          ["pore brine stock, one third of 75 km2 x 20 m at 3 eq/L, years at 1 Mt a year if all recovered", "years", "", sig(75e6 * 20 / 3 * 3000 * CO2 * (.81 - .54) * .8 * .94 / 1e6)],
          *[[f"the same if the trona body is {h} m thick (source range 7-40 m)", "years", "", sig(75e6 * h / 3 * 3000 * CO2 * (.81 - .54) * .8 * .94 / 1e6)] for h in (7, 40)]]
    T += bridge(small[n0], *ODDS["central"][n0])
    write("thresholds.csv", ["item", "unit", "target_usd_per_net_t", "value"], T)

if __name__ == "__main__":
    main()
