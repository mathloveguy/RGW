#!/usr/bin/env python3
"""Cheapest expected cost of ocean iron fertilization (E20). Standard library, no network, deterministic.
Design and inputs were fixed before the first run; later changes, and the checker's, are listed in README.md.
Units: 2025 USD, t CO2, km2 fertilized per year. Tags: S source read, N sibling note, D derived, A judged, U excerpt."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N, N2 = 20261231, 200_000, 40_000
CO2, FE, INF = 44.01 / 12.011, 55.845, math.inf
CAP = 0.075                       # yearly capital charge, study convention
KM_DAY = 450.                     # 10 knots [N; Ward 85 % of 12 knots, S]
MON = [("20 profiling floats a year", 20 * 53e6 / 500, "D on S: 53 million for 500 floats (MBARI via iron note)"), ("6 gliders, season cost 200,000", 1.2e6, "A"),
       ("6 deep moorings with traps and optics, 300,000 a year", 1.8e6, "A"), ("one 45-day cruise, patch and control, at 50,000 a day", 45 * 5e4, "S rate Ward25, A days"),
       ("satellites, transport model, staff", 2.5e6, "A"), ("independent checking and ecology report", 1e6, "A")]

def sig(x, k=3):
    if x is None or x == INF or x != x: return "no removal"
    if x == 0: return "0"
    d = k - 1 - math.floor(math.log10(abs(x))); y = round(x, d); return f"{y:.{max(d, 0)}f}"
def tri(u, a, m, b):
    c = (m - a) / (b - a)
    return a + math.sqrt(u * (b - a) * (m - a)) if u < c else b - math.sqrt((1 - u) * (b - a) * (b - m))
def probit(u):                    # bisection on erf: slow but exact enough and portable
    lo, hi = -5., 5.
    for _ in range(40):
        m = (lo + hi) / 2
        if .5 * (1 + math.erf(m / math.sqrt(2))) < u: lo = m
        else: hi = m
    return (lo + hi) / 2
ZT = [probit((i + .5) / 4000) for i in range(4000)]
def logn(u, med, lo, hi): return med * math.exp(ZT[int(u * 4000)] * math.log(hi / lo) / 2 / 1.645)

# ---- inputs shared by every site: name -> (kind, numbers, tag, reason)
def ship_day(days=99.):           # one tanker, 75 working days and two crossings of 12 days a year
    capital, upkeep, crew, other, fuel = 7e6 * CAP, 7e6 * .01, 22 * 88e3 * .5, 2e5, 10 * 1000.   # half-year crew, other and 10 t fuel a day: A
    return (capital + upkeep + crew + other) / days + fuel
COMMON = {
 "bloom":   ("log", (9.7, 6.0, 15.6), "S", "added carbon fixed, t C/km2 a season: seven experiments, median 9.7, 6.9-15.6 (deBaar05 via iron note)"),
 "export":  ("tri", (.10, .28, .50), "S", "share of added bloom carbon leaving 100 m: natural median .28 (Bach23); Ward25 .25, .10-.50; EIFEX (about half) is the top end. Restored by the checker"),
 "n2o":     ("tri", (.02, .05, .13), "S", "N2O offset per carbon exported (Ward25 .02-.075; 9-13 % in models, Law08/Jin03 via iron note)"),
 "rob":     ("tri", (.02, .07, .25), "S", "nutrient robbing downstream, share of carbon kept (Ward25 .07, .05-.25)"),
 "cfe":     ("log", (5000, 2500, 10000), "S", "mol C fixed per mol Fe added: 4,347 Antarctic, 5,620 all, 16,595 best (deBaar05 via iron note)"),
 "lane":    ("tri", (1.5, 3., 5.), "A", "km between ship tracks that still fills the patch; 5 is Ward25's design"),
 "doses":   ("tri", (1., 2., 3.), "A", "passes a season; experiments used 1-4, Ward25 3"),
 "shipday": ("tri", (25e3, 42e3, 75e3), "D on S", "USD a day at sea: own 1,500 t tanker (7 million), 22 crew paid all year at 88,000 (Ward25) over one 75-day season, 10 t fuel: about 38-41,000; Ward25 charters its research ship at 50,000. Restored by the checker"),
 "fe_usd":  ("tri", (1000, 1750, 3500), "S", "USD per t Fe delivered to port; 350/t heptahydrate at 20 % Fe (Ward25), to 650"),
 "permit":  ("tri", (1e6, 3e6, 8e6), "A", "yearly permits, ecology watch, liability cover"),
 "registry":("tri", (1., 1.5, 3.), "N", "registry and audit, USD/t (verification note)"),
 "legal":   ("tri", (1e6, 2e6, 5e6), "A", "step 1: ask whether anything beyond research could be allowed"),
 "early":   ("tri", (.2, .4, .6), "N", "chance step 1 leaves the door open (same as the basin note)"),
 "err":     ("log", (1., .45, 2.2), "A", "trial's estimate of net removal / truth"),
}
# ---- site inputs. stay = share of exported carbon still out of the air after 100 years, before robbing and N2O
SITES = {
 "ross": dict(label="Ross Sea dense-water shelf, January, ships", sinks=.45, sens=.85, false=.15, mob=18., season=45.,
   stay=(.05, .45, .95), refill=(.5, .9, 1.), keep=(.05, .25, .60), allow=(.01, .04, .12),
   mrv=(5e6, 9e6, 20e6), trial=(40e6, 75e6, 200e6),
   why="stay: model keeps 88 % of year-10 uptake at year 100 (Sarmiento10 10x), Amundsen trap caught 1/10-1/5 of 100 m export at 350 m (Ducklow15, U); refill: Bach23 .5-1"),
 "acc": dict(label="Open Southern Ocean, silicate-rich side of the Polar Front (trial near 50 S 2 E), own converted tankers", sinks=.35, sens=.85, false=.15, mob=12., season=75.,
   stay=(.10, .30, .55), refill=None, keep=(.02, .15, .40), allow=(.03, .10, .25),
   mrv=(6e6, 11e6, 25e6), trial=(30e6, 60e6, 160e6),
   why="stay: sibling range, .38 in Oschlies10; model keeps 37 % of year-10 uptake at year 100 (Sarmiento10 10x)"),
 "papa": dict(label="Gulf of Alaska near Station Papa, ships", sinks=.20, sens=.85, false=.15, mob=6., season=90.,
   stay=(.02, .15, .35), refill=None, keep=(.02, .15, .40), allow=(.03, .10, .25),
   mrv=(5e6, 9e6, 20e6), trial=(20e6, 45e6, 160e6),
   why="stay: model keeps 18 % of year-10 uptake at year 100 (Sarmiento10 10x); SERIES export respired within the surface layer (Yoon18)"),
 "aerosol": dict(label="Iron-salt aerosol from ships, open Southern Ocean", sinks=.30, sens=.60, false=.35, mob=12., season=120.,
   stay=(.10, .30, .55), refill=None, keep=(.02, .15, .40), allow=(.02, .07, .20),
   mrv=(6e6, 14e6, 32e6), trial=(50e6, 100e6, 250e6),
   why="as acc; a plume too thin to see makes the trial weaker and dearer (A)"),
}
EASED = {"export": (.15, .35, .60), "shipday": (18e3, 28e3, 50e3)}   # the author's second-run values, kept as a variant
def eased(site, area):
    """lowest expected cost over the scale-up rules with the eased inputs"""
    keep = {k: COMMON[k] for k in EASED}
    for k, p in EASED.items(): COMMON[k] = ("tri", p, *keep[k][2:])
    dd = draws(site, N2); COMMON.update(keep)
    return min((run(site, area, g, dd) for g in GATES), key=lambda r: r["exp"])
AERO = {"useful": ("tri", (.2, .4, .7), "A", "share of plume iron landing where iron is short"),
        "sol_cfe": ("log", (5000, 1670, 15000), "N", "mol C exported per mol Fe landed (expected note)"),
        "aero_fe": ("tri", (2000, 4000, 9000), "A", "USD per t Fe as chloride, spray plant running cost in it")}
AREAS = {"ross": (30e3, 100e3), "acc": (100e3, 200e3, 500e3), "papa": (70e3, 200e3), "aerosol": (1000., 3000.)}   # aerosol: t Fe a year
GATES = (None, 300., 150., 100., 60., 40., 25.)
CARGO = 1500.                     # t a ship carries, Ward25 tanker size
SALT = .30                        # Fe share of the monohydrate, design choice (less mass than the 20 % salt)

def draws(site, n, pin=None):
    s, r = SITES[site], random.Random(SEED); pin = pin or {}
    spec = {k: v[:2] for k, v in COMMON.items()}
    for k in ("stay", "refill", "keep", "allow", "mrv", "trial"):
        if s[k]: spec[k] = ("tri", s[k])
    if site == "aerosol": spec.update({k: v[:2] for k, v in AERO.items()})
    out = []
    for _ in range(n):
        d = {}
        for k, (kind, p) in spec.items():
            u = r.random()
            if k in pin: a, b = pin[k]; u = a + (b - a) * u
            d[k] = tri(u, *p) if kind == "tri" else logn(u, *p)
        d.setdefault("refill", 1.); out.append(d)
    return out

def year(site, area, d, horizon=100, ship_x=1., mrv_x=1., lin=False, free=False):
    """yearly operating cost and lines, net t CO2 if the carbon sinks, ship and iron emissions (t)"""
    s = SITES[site]
    frac = d["stay"] * d["refill"] * (d["keep"] if horizon == 1000 else 1) * (1 - d["rob"]) - d["n2o"]
    if site == "aerosol":
        fe = area                                                  # t Fe emitted a year
        exported = fe * 1e6 / FE * d["sol_cfe"] * d["useful"] * 44.01e-6
        ships = math.ceil(fe / .2 / CARGO / 2)                      # two loads a season; 20 % Fe chloride
        days = ships * (s["season"] + 2 * s["mob"]); iron = fe * d["aero_fe"]; grow = (fe / 1000) ** .5
    else:
        exported = area * d["bloom"] * d["export"] * CO2
        fe = area * d["bloom"] * 1e6 / 12.011 / d["cfe"] * FE / 1e6 # t Fe a year
        work = area * d["doses"] / (KM_DAY * d["lane"]) / .8       # days spreading, 20 % weather
        ships = max(1, math.ceil(work / s["season"]), math.ceil(fe / SALT / CARGO))
        days = ships * s["mob"] + max(work, fe / SALT / CARGO)
        iron = fe * d["fe_usd"]; grow = max(1, area / 100e3) ** (1 if lin else .5)
    fuel = days * 10 * 3.206 + fe * .5                             # A 10 t/day, as in ship_day; S 3.206; N .1 t CO2 per t salt
    lines = {"iron": iron, "ships": days * d["shipday"] * ship_x, "monitoring": d["mrv"] * grow * mrv_x, "permits, ecology": d["permit"]}
    lines["overhead"] = .15 * (lines["iron"] + lines["ships"] + lines["monitoring"])
    if free: lines["iron"] = lines["ships"] = 0.; fuel = 0.; lines["overhead"] = .15 * lines["monitoring"]
    net = exported * frac - fuel
    lines["registry"] = d["registry"] * max(net, 0)
    return sum(lines.values()), lines, net, fuel

def run(site, area, gate, dd, horizon=100, permission=True, trial=True, gated=True, blind=False, sinks=None, sens=None, false=None, ship_x=1., mrv_x=1., capx=1., **yk):
    """weighted branches per draw: door shut early / refused after trial / allowed; carbon sinks or not; trial says go or stop"""
    s = SITES[site]; ps = s["sinks"] if sinks is None else sinks
    sens = s["sens"] if sens is None else sens; false = s["false"] if false is None else false
    TC = TT = 0.; dist = []; on = 0.
    for d in dd:
        c, _, net, fuel = year(site, area, d, horizon, ship_x, mrv_x, **yk)
        net100 = net if horizon == 100 else year(site, area, d, 100, ship_x, mrv_x, **yk)[2]
        pa = d["allow"] if permission else 1.
        pe = max(d["early"], pa) if permission else 1.
        sunk = capx * CAP * (d["legal"] + pe * d["trial"]) if trial else 0.   # averaged over step 1
        full = capx * CAP * (d["legal"] + d["trial"]) if trial else 0.
        if gated:
            gc, gn = c, net100
            if blind:     # the trial cannot see retention, robbing or N2O: it uses their most likely values
                gc, _, gn, _ = year(site, area, {**d, "stay": s["stay"][1], "rob": COMMON["rob"][1][1], "n2o": COMMON["n2o"][1][1]}, 100, ship_x, mrv_x, **yk)
            go = gn > 0 and (gate is None or gc / (gn * d["err"]) <= gate)
            w = pa * ps * (sens if go else 0.); wf = pa * (1 - ps) * false; fc = .25   # a false go is found out after 5 of 20 years
        else: w, wf, fc = pa * ps, pa * (1 - ps), 1.
        TC += sunk + w * c + wf * fc * c; TT += w * net - wf * fc * fuel
        on += w
        if w > 0 and net > 0: dist.append(((c + full) / net, w))
    n = len(dd); share = lambda x: sum(w for c, w in dist if c <= x) / n
    dist.sort(); tot = sum(w for _, w in dist); acc = 0.; med = INF
    for c, w in dist:
        acc += w
        if acc >= tot / 2: med = c; break
    return dict(exp=TC / TT if TT > 0 else INF, t=TT / n, s20=share(20), s50=share(50), s100=share(100), on=on / n, med_on=med, spend=TC / n,
                q=lambda p: next((c for c, a in cum(dist, n) if a >= p), INF))
def cum(dist, n):
    a = 0.
    for c, w in dist: a += w / n; yield c, a

MODE = lambda site: {k: v for k, v in [(k, (p[1] if kind == "tri" else p[0])) for k, (kind, p) in
        [(k, v[:2]) for k, v in COMMON.items()] + [(k, ("tri", SITES[site][k])) for k in ("stay", "refill", "keep", "allow", "mrv", "trial") if SITES[site][k]]
        + ([(k, v[:2]) for k, v in AERO.items()] if site == "aerosol" else [])]} | ({} if SITES[site]["refill"] else {"refill": 1.})
LOWGOOD = {"n2o", "rob", "doses", "shipday", "fe_usd", "permit", "registry", "legal", "mrv", "trial", "aero_fe"}
def best(site):
    d = {}; s = SITES[site]
    items = list(COMMON.items()) + [(k, ("tri", s[k])) for k in ("stay", "refill", "keep", "allow", "mrv", "trial") if s[k]] + (list(AERO.items()) if site == "aerosol" else [])
    for k, v in items:
        kind, p = v[:2]; lo, hi = (p[0], p[2]) if kind == "tri" else (p[1], p[2]); d[k] = lo if k in LOWGOOD else hi
    d["err"] = 1.; d.setdefault("refill", 1.); return d

def w(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        x = csv.writer(f, lineterminator="\n"); x.writerow(head); x.writerows(rows)

def main():
    res, cen, pick, DD = [], [], {}, {}
    for s in SITES:
        b = (INF, None, None); d2 = draws(s, N2)
        for a in AREAS[s]:
            for g in GATES:
                r = run(s, a, g, d2)
                if r["exp"] < b[0]: b = (r["exp"], a, g)
        pick[s] = b[1:] if b[1] else (AREAS[s][-1], None); DD[s] = draws(s, N)
    unit = lambda s, a: f"{a:.0f} t Fe/y" if s == "aerosol" else f"{a:.0f} km2/y"
    def row(s, label, r, a, g): res.append([s, label, unit(s, a), g or "any net removal", sig(r["exp"]), sig(r["t"]), f"{r['s20']:.2%}", f"{r['s50']:.2%}", f"{r['s100']:.2%}", f"{r['on']:.2%}", sig(r["med_on"]), sig(r["spend"] / 1e6)])
    out = {}
    for s in SITES:
        a, g = pick[s]; dd = DD[s][:N2]
        V = [("expected, all counted (headline)", {}), ("same, scale-up rule off (any net removal)", dict(_g=None)), ("class A count, 1,000 years", dict(horizon=1000)),
             ("commercial use allowed for certain", dict(permission=False)), ("allowed, trial money not counted", dict(permission=False, trial=False)),
             ("allowed, no trial, no stopping rule", dict(permission=False, trial=False, gated=False)),
             ("allowed, carbon known to sink, trial counted", dict(permission=False, sinks=1.))]
        for lab, kw in V:
            kw = dict(kw); gg = kw.pop("_g", g); r = run(s, a, gg, dd, **kw); out[s, lab] = r; row(s, lab, r, a, gg)
        # central and floor
        for lab, d in (("central: every input at its mode, allowed, sinks", MODE(s)), ("floor: every input at its best end", best(s))):
            c, L, net, _ = year(s, a, d); t = CAP * (d["legal"] + d["trial"])
            cen.append([s, lab, unit(s, a), sig(net)] + [sig(L[k] / net) for k in ("iron", "ships", "monitoring", "permits, ecology", "overhead", "registry")] + [sig(t / net), sig((c + t) / net), sig(net / a)] if net > 0 else [s, lab, unit(s, a), sig(net)] + [""] * 7 + ["no removal", ""])
            out[s, lab[:5]] = (c + t) / net if net > 0 else INF
    # floor with defensible physics: median bloom, half of it sinks (EIFEX), .38 stays (Oschlies10), every cost at its best end
    for s in ("ross", "acc", "papa", "aerosol"):
        a = pick[s][0]; d = best(s); d.update(bloom=9.7, export=.5, stay={"ross": .88, "acc": .38, "papa": .18, "aerosol": .38}[s], refill=.9 if s == "ross" else 1., cfe=5000, rob=.05, sol_cfe=5000)
        c, L, net, _ = year(s, a, d); t = CAP * (d["legal"] + d["trial"])
        cen.append([s, "floor (defensible): median bloom sinking like the best experiment, model retention, best costs", unit(s, a), sig(net)] + [sig(L[k] / net) for k in ("iron", "ships", "monitoring", "permits, ecology", "overhead", "registry")] + [sig(t / net), sig((c + t) / net), sig(net / a)])
    # best expected site
    B = min(SITES, key=lambda s: out[s, "expected, all counted (headline)"]["exp"]); C = min(SITES, key=lambda s: out[s, "commercial use allowed for certain"]["exp"])
    # model-only physics for the Ross shelf: uptake at year 100 of one January's iron, Sarmiento10 Table 5a 1x
    mod = .39e6 * CO2 / 103.9e3; d = MODE("ross"); c, L, net, fuel = year("ross", 100e3, d)
    mnet = 100e3 * mod * (1 - d["rob"]) * .91 - fuel
    cen.append(["ross", "published model's uptake taken as true, modal costs", "100000 km2/y", sig(mnet)] + [sig(L[k] / mnet) for k in ("iron", "ships", "monitoring", "permits, ecology", "overhead")] + [sig(d["registry"]), sig(CAP * (d["legal"] + d["trial"]) / mnet), sig((c - L["registry"] + CAP * (d["legal"] + d["trial"])) / mnet + d["registry"]), sig(mnet / 100e3)])
    w("results.csv", ["site", "case", "size", "scale up only if trial estimate is at or below, USD/t", "expected_usd_per_net_t", "expected_net_t_per_y", "draws_le_20", "draws_le_50", "draws_le_100", "chance_running_and_removing", "median_if_running", "expected_spend_musd_per_y"], res)
    w("central_floor.csv", ["site", "case", "size", "net_t_per_y", "iron", "ships", "monitoring", "permits_ecology", "overhead", "registry", "trial_and_legal", "total_usd_per_net_t", "net_t_per_km2_or_per_t_Fe"], cen)
    # gate and size grid
    grid = [[s, unit(s, a), g or "any net removal", sig((r := run(s, a, g, DD[s][:N2]))["exp"]), sig(r["t"]), f"{r['on']:.2%}"] for s in SITES for a in AREAS[s] for g in GATES]
    w("grid.csv", ["site", "size", "rule_usd_per_t", "expected", "net_t_per_y", "chance_running"], grid)
    # variants and bridge on the two Southern Ocean sites
    var = []
    for s in dict.fromkeys(("ross", B, C)):
        a, g = pick[s]; dd = DD[s][:N2]
        def v(lab, **k):
            aa = k.pop("area", a); al = k.pop("allow", None); pin = k.pop("pin", None); D = draws(s, N2, pin) if pin else dd
            if al is not None: D = [{**x, "allow": al, "early": max(al, x["early"])} for x in D]
            r = run(s, aa, k.pop("g", g), D, **k); var.append([s, lab, sig(r["exp"]), sig(r["t"]), f"{r['s20']:.2%}", f"{r['s50']:.2%}"])
        v("headline")
        r = eased(s, a); out[s, "eased"] = r; var.append([s, "eased inputs: export .15/.35/.60, ship day 18/28/50 thousand (author's second run)", sig(r["exp"]), sig(r["t"]), f"{r['s20']:.2%}", f"{r['s50']:.2%}"])
        v("trial cannot see retention, robbing or N2O", blind=True)
        dd0, dd = dd, [{**x, "stay": .15} for x in dd]; v("share still out of the air at 100 years 15 % (Ward25)"); dd = dd0
        v("four times the area, monitoring in step with area", area=4 * a, lin=True)
        for p in (.02, .05, .10, .25, .5): v(f"permission chance {p:.0%}", allow=p)
        v("trial paid by science budgets", trial=False)
        v("aircraft: ship line 35 % lower (Emerson24 abstract)", ship_x=.65)
        v("monitoring free", mrv_x=0.); v("monitoring at research grade, x3", mrv_x=3.)
        v("double area", area=2 * a); v("four times the area", area=4 * a)
        v("trial money charged at 14 % a year (five-year wait, 20-year life)", capx=1.87)
        v("four times the area, allowed for certain, trial paid by science budgets", area=4 * a, permission=False, trial=False)
        v("monitoring cost grows in step with area", lin=True)
        v("iron, ships and fuel free (passing vessels; none pass there)", free=True)
        v("perfect trial", sens=1., false=0.)
        v("perfect trial, allowed for certain", sens=1., false=0., permission=False)
        v("chartered ships: ship line x1.6", ship_x=1.6)
        v("chance of sinking 20 %", sinks=.2); v("chance of sinking 70 %", sinks=.7)
        v("trial tells nothing about sinking", sens=.5, false=.5)
        v("no gate: run wherever allowed", gated=False)
        for k in ("stay", "export", "bloom", "n2o", "mrv", "trial", "shipday", "lane", "doses", "allow", "cfe", "rob", "early", "permit"):
            v(f"{k}: worst fifth" if k not in LOWGOOD else f"{k}: best fifth", pin={k: (0, .2)}); v(f"{k}: best fifth" if k not in LOWGOOD else f"{k}: worst fifth", pin={k: (.8, 1)})
        v("allowed, sinks, stay and export in best fifths", permission=False, sinks=1., pin={"stay": (.8, 1), "export": (.8, 1)})
        v("allowed, sinks, stay in best fifth", permission=False, sinks=1., pin={"stay": (.8, 1)})
    w("variants.csv", ["site", "case", "expected_usd_per_net_t", "expected_net_t_per_y", "draws_le_20", "draws_le_50"], var)
    # research only: the trial itself, two seasons on 1,000 km2
    ro = []
    for s in ("ross", "acc", "papa"):
        dd = DD[s][:N2]; cost = sum(d["legal"] + d["trial"] for d in dd); t = 0.
        for d in dd:
            ex = 2000 * d["bloom"] * d["export"] * CO2; t += SITES[s]["sinks"] * ex * (d["stay"] * d["refill"] * (1 - d["rob"]) - d["n2o"]) - 100 * 15 * 3.206
        ro.append([s, "research only: two seasons on 1,000 km2", sig(cost / N2 / 1e6), sig(t / N2), sig(cost / t) if t > 0 else "no removal"])
    w("research_only.csv", ["site", "case", "spend_musd", "net_t_total", "usd_per_net_t"], ro)
    inp = [["all sites", k, v[0], *v[1], v[2], v[3]] for k, v in COMMON.items()] + [["aerosol", k, v[0], *v[1], v[2], v[3]] for k, v in AERO.items()]
    for s, x in SITES.items():
        for k in ("stay", "refill", "keep", "allow", "mrv", "trial"):
            if x[k]: inp.append([s, k, "tri", *x[k], "A on S" if k in ("stay", "refill") else "A", x["why"] if k in ("stay", "refill") else {"keep": "share of the 100-year carbon still held at 1,000 years", "allow": "chance that commercial use is ever allowed there", "mrv": "yearly monitoring, USD (100,000 km2; grows with root of area)", "trial": "1,000 km2 trial, USD; ExOIS plan 160 million"}[k]])
        for k, t in (("sinks", "chance added carbon leaves the surface and stays down"), ("sens", "trial says go when it works"), ("false", "trial says go when it does not"), ("mob", "days to and from the site per ship"), ("season", "working days")): inp.append([s, k, "fixed", x[k], "", "", "A", t])
    w("inputs.csv", ["site", "input", "kind", "low_or_median", "mode_or_p5", "high_or_p95", "tag", "reason"], inp)
    H = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]
    led = []
    for s in SITES:
        for lab, cl in (("expected, all counted (headline)", "B"), ("class A count, 1,000 years", "A reading, unproven"), ("commercial use allowed for certain", "B")):
            r = out[s, lab]; q = r["q"](.1)
            led.append(["ocean iron fertilization", f"expected (E20): {SITES[s]['label']}; {lab}", "AI simulation, 200,000 draws", 2025, "", "", sig(r["exp"]), sig(q), cl, sig(max(r["t"], 0) / 1e6) if r["t"] > 0 else "", "iron; ships; monitoring; permits and ecology; overhead; registry; trial and legal steps; robbing; N2O; fuel",
              "PAPER CASE: no operation, research only allowed; chances of sinking and permission are judgment; harm to fisheries and ecosystems not priced", "commercial permission; whether added carbon sinks and stays", "bach2023;ward2025;sarmiento2010;yoon2018;oschlies2010", "D on S,N,A"])
    w("ledger.csv", H, led)
    w("monitoring.csv", ["item", "usd_per_y", "tag"], [[a, sig(b), c] for a, b, c in MON] + [["total for 100,000 km2", sig(sum(b for _, b, _ in MON)), "D"]])
    # the author's two runs and the checker's headline (fuel stays at 10 t a day)
    w("changes.csv", ["site", "author_first_run_15t_fuel", "author_second_run_eased", "checked_headline"],
      [["open Southern Ocean", 170, sig(out["acc", "eased"]["exp"]), sig(out["acc", "expected, all counted (headline)"]["exp"])], ["Ross Sea", 661, sig(out["ross", "eased"]["exp"]), sig(out["ross", "expected, all counted (headline)"]["exp"])]])
    w("retention.csv", ["site", "TgC_year10", "TgC_year100", "share_left"], [[k, a, b, f"{b / a:.0%}"] for k, a, b in (("ross", 3.55, 3.12), ("acc", 3.33, 1.24), ("papa", 2.13, .38))])
    # bridge from the study's existing row (expected.py route "iron", ocean note's inputs)
    br, r0 = [], random.Random(SEED); T = C0 = n20 = n20big = big = 0.
    IR = dict(n2o=(.02, .05, .075), price=(200, 350, 650), ship=(25e3, 35e3, 50e3), lane=(5., 2., 1.), doses=(1, 3, 3), transit=(1.2, 1.5, 2.), mrv=(10e6, 15e6, 20e6), perm=(1e6, 2e6, 3e6), ver=(.5, 1., 2.))
    for _ in range(N):
        ok = r0.random() < .3; cfe = logn(r0.random(), 5000, 1670, 15000); ex = logn(r0.random(), .5, .167, 1.5); up = tri(r0.random(), .1, .3, .55); Lv = tri(r0.random(), 0, 1, 2)
        p = {k: (b + (c - b) * Lv if Lv <= 1 else c + (x - c) * (Lv - 1)) for k, (b, c, x) in IR.items()}
        dy = p["doses"] * p["transit"] / (444 * p["lane"]); fe = ex / cfe * 278; A = 500e3
        net = (ex * 1e6 * 44.01e-6 * ((up - p["n2o"]) if ok else 0) - dy * 15 * 3.206 - fe * .1) * A
        if ok and up <= p["n2o"]: net = -(dy * 15 * 3.206 + fe * .1) * A
        c = 1.15 * (dy * p["ship"] + fe * p["price"]) * A + 1.15 * p["mrv"] + p["perm"] + p["ver"] * max(net, 0)
        C0 += c; T += net; hit = net > 0 and c / net <= 20; n20 += hit; n20big += hit and ex > .65; big += ok and ex > 1.3
    br.append(["existing row, rebuilt", sig(C0 / T), sig(T / N), f"{n20 / N:.1%}"])
    br.append(["share of its draws at or below $20 that export more than 0.65 mol C/m2 (largest measured bloom, half sinking)", "", "", f"{n20big / n20:.0%}"])
    br.append(["share of its sinking draws that export more than 1.3 mol C/m2 (more than any experiment's bloom fixed)", "", "", f"{big / N / .3:.0%}"])
    for lab, k in (("this note's physics and costs at 500,000 km2; no permission, trial or stopping rule", "allowed, no trial, no stopping rule"), ("+ a trial first, and scale-up only if it passes; trial not paid", "allowed, trial money not counted"), ("+ trial and legal money", "commercial use allowed for certain"), ("+ chance that commercial use is refused (headline)", "expected, all counted (headline)")):
        q = out["acc", k]; br.append([lab, sig(q["exp"]), sig(q["t"]), f"{q['s20']:.2%}"])
    w("bridge.csv", ["step", "expected_usd_per_net_t", "expected_net_t_per_y", "share"], br)
    print("ship day", sig(ship_day())); print("lowest expected:", B, pick[B], "; lowest if allowed:", C)
    for t in (res, cen, var, ro, br):
        for x in t: print(*x, sep=" | ")
if __name__ == "__main__": main()
