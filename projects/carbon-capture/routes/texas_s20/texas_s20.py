#!/usr/bin/env python3
"""Texas and Louisiana air capture designed against 20 % of today's cost (stable-state expected).
AI desk model; nothing measured; no expert review. Standard library, deterministic (seed 20261231).
2025 USD per net tonne, capital at 7.5 % a year, no credits or revenue.
The plant function, inputs and capital charge are gulf_t3's; the wind contactor is cold_wind_t3's WK;
factory-goods factor is combo_t3's. Tags: S source opened, D derived, A assumed or judged, N sibling note, U unverified."""
import csv, math, os, random, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES", os.path.join(HERE, ".."))
SEED, N = 20261231, 200_000
TMP = tempfile.mkdtemp()

def load(note, stop):
    src = open(os.path.join(ROUTES, note, note + ".py"), encoding="utf-8").read()
    ns = {"__name__": "sibling", "__file__": os.path.join(TMP, note + ".py")}
    exec(compile(src[:src.index(stop)], note, "exec"), ns)
    return ns
G = load("gulf_t3", "\nRES = {}\n")
os.environ["ROUTES"] = ROUTES
W = load("cold_wind_t3", "\n# ---------------- draws")["DS"]["WK"]
shutil.rmtree(TMP)
tri, sig, CAPF, MAT, FIRST, TECH = G["tri"], G["sig"], G["CAPF"], G["MATURE"], G["FIRST"], G["TECH"]

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

C0 = {"permian": 617.0, "coast": 623.0}                      # N baseline_t3 common_c0.csv
T20 = {k: 0.20 * v for k, v in C0.items()}
FAC = (0.648, 0.825, 1.02)                                   # installed-cost factor, half the goods bought from Chinese factories, US duty (N combo_t3)
P_NOFAC = 0.30                                               # factory price does not appear (A, combo_t3)
P_WINDFAIL, P_NOLEARN = 0.50, 0.25                           # N combo_t3; N buydown_e20 (one learning draw in four never gets there)
# liquor piping along the wind wall (new here). delta: CO2 carried per litre of solution, from Keith 2018 Fig. 2
# (112 t CO2/h against a 35,000 t/h solution stream) [D on S, reading of the figure A]; price per inch-diameter-mile U/A
PIPE = dict(delta=(0.04, 0.08, 0.12), v=(1.0, 1.5, 2.0), wall=(25.0, 38.0, 53.0), price=(100e3, 200e3, 400e3), rows=10, spacing=0.4)

def pipe(delta, v, wall, price):
    """Installed $ per t/yr of a 5 Mt site and pumping kWh per gross t."""
    q = 5e6 * (1e6 / 44) / (delta * 1000) / 3.156e7          # m3/s of solution
    rows, sp = PIPE["rows"], PIPE["spacing"]
    inch = lambda flow: math.sqrt(4 * flow / (math.pi * v)) / 0.0254
    # supply and return along every wall, half-rows fed from a central header, tapered (mean diameter 0.7 of inlet)
    walls = 2 * wall / 1.609 * 0.7 * inch(q / (2 * rows)) * price
    header = 2 * (rows - 1) * sp / 1.609 * inch(q / 4) * price
    d = 0.7 * inch(q / (2 * rows)) * 0.0254
    head = 2 * 0.015 * (wall / rows / 2 * 1000) / d * v * v / 19.62 + 5        # friction, supply and return, plus 5 m header and valves
    kwh = 1150 * 9.81 * head / 0.75 / 3.6e6 * (1e6 / 44) / (delta * 1000)
    return (walls + header) / 5e6, kwh

BASE = {"permian": G["DES"]["PH"], "coast": G["DES"]["GH"]}
CHEM = (0, 8, 32)                                            # KOH and CaCO3 make-up, $/gross t (N china_t3 H_COMMON), as an allowance ON TOP of upkeep, as in C0; gulf_t3 carries it inside upkeep
WAT = {"permian": (2, 6, 12), "coast": (1, 4, 10)}           # water, $/gross t (N china_t3)
WINDU = {"permian": (0.75, 0.90, 1.00), "coast": (0.65, 0.80, 0.95)}   # wind wall output against a fan contactor (A; 0.78 is cold_wind_t3's dry-frame figure)
STORM = {"permian": (0.995, 1.0, 1.0), "coast": (0.96, 0.99, 1.0)}     # hurricanes (A)
EKILN = dict(el=(1400, 1650, 2100), gas=(0, 0, 0), Kx=(70, 115, 150), p=(30, 45, 60))  # N china_t3 CE; firm wind-and-solar price A

def design(place, wind, ekiln=False, chem=True):
    a = dict(BASE[place])
    if chem: a.update(cons=CHEM, wat=WAT[place])
    if wind: a.update(Kc=W["Kc"], el=W["el"])
    if ekiln: a.update(el=tuple(x - (72 if wind else 0) for x in EKILN["el"]), gas=EKILN["gas"], Kx=EKILN["Kx"])
    return a

def draws(place, wind, factory, ekiln=False, chem=True, first=False, fail=None, off=()):
    """One set of draws; returns per-draw (lines without plant scale, plant-linear lines, net)."""
    a = design(place, wind, ekiln, chem)
    base = FIRST if first else MAT
    pdead = fail if fail is not None else (a["dead1"] if first else 0.02)
    rng, r2 = random.Random(SEED), random.Random(SEED + 7)
    A1 = math.sqrt(0.5)
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    for _ in range(N):
        z = rng.gauss(0, 1)
        corr = lambda s=1: Phi(s * A1 * z + A1 * rng.gauss(0, 1))
        d = {k: tri(corr(), base[k]) for k in ("mc", "em", "delay")}
        d["u"] = tri(corr(-1), base["u"])                    # includes kiln outages
        for k in ("om", "p", "c"): d[k] = tri(rng.random(), base[k])
        for k in TECH: d[k] = tri(rng.random(), a[k])
        if ekiln: d["p"] = tri(r2.random(), EKILN["p"])
        if first: d.update(sc=1.0, put=d["put"] * 1.2, mrv=d["mrv"] + 0.7)
        dead = rng.random() < pdead
        spent = tri(rng.random(), (0.5, 1.0, 1.0001))
        # remaining steady-state risks
        x = [r2.random() for _ in range(12)]
        on = lambda k: k not in off
        avail = 1.0
        if on("heat"): avail *= tri(x[0], (0.95, 0.98, 1.0))       # summer heat and dry air (A)
        if on("storm"): avail *= tri(x[1], STORM[place])
        if on("store"): avail *= tri(x[2], (0.96, 0.99, 1.0))      # storage or transport interrupted (A)
        if on("under") and x[3] < 0.08 and not first: avail *= 0.6  # 8 % of plants underperform or close early (A)
        if on("well") and x[4] < 0.10: d["put"] += 8               # a well loses injectivity and is replaced (A)
        credit = 1 - tri(x[5], (0.0, 0.02, 0.08)) if on("credit") else 1.0   # monitoring credits less than removed (A)
        if not on("overrun"): d["mc"] = MAT["mc"][1]
        if not on("makeup"): d["cons"], d["wat"] = design(place, wind, ekiln, chem)["cons"][1], design(place, wind, ekiln, chem)["wat"][1]
        if not on("spread"):
            for k in ("Kc", "Kr", "Kx", "sc", "put", "gas_p", "p", "om", "u"):
                d[k] = (a if k in a else MAT)[k][1]
        pk, pp = 0.0, 0.0
        if wind:
            avail *= tri(x[6], WINDU[place])
            pk, kwh = pipe(tri(x[7], PIPE["delta"]), tri(x[8], PIPE["v"]), tri(x[9], PIPE["wall"]), tri(x[10], PIPE["price"]))
            d["el"] += kwh
        d["u"] *= avail
        fac = 1.0
        if factory and "nofac" in off: fac = FAC[1]
        elif factory and x[11] >= P_NOFAC: fac = tri((x[11] - P_NOFAC) / (1 - P_NOFAC), FAC)
        yield a, d, dead, spent, fac, pk, credit

def run(place, wind, factory, kscale=1.0, quant=False, **kw):
    tot, nets, cs = [0.0] * 11, 0.0, []
    for a, d, dead, spent, fac, pk, credit in draws(place, wind, factory, **kw):
        a2 = dict(a)
        d = dict(d, mc=d["mc"] * fac * kscale)
        L, n = G["plant"](a2, d, dead, spent)
        cap = CAPF * pk * (1 + 0.0556 * d["delay"])          # pipe: no learning, no factory discount
        pline = 0.0 if dead else cap + 0.015 * pk
        n *= credit
        for j, v in enumerate(L): tot[j] += v
        tot[10] += (spent * cap if dead else pline)
        nets += n
        if quant: cs.append((sum(L) + pline) / n if n > 0 else math.inf)
    r = dict(e=sum(tot) / nets, lines=[v / nets for v in tot], net=nets / N)
    if quant:
        cs.sort(); r.update(p10=cs[N // 10], med=cs[N // 2], p90=cs[9 * N // 10], hit=sum(c <= T20[place] for c in cs) / N)
    return r

def central(place, wind, factory, ekiln=False, chem=True, which="central", first=False):
    """Figure (a) with which='floor', figure (b) with central values."""
    a = design(place, wind, ekiln, chem)
    d = G["fixed"](a, which)
    if ekiln: d["p"] = EKILN["p"][0 if which == "floor" else 1]
    if first:
        d.update(sc=1.0, mrv=2.7, p=FIRST["p"][1], c=FIRST["c"][1], om=FIRST["om"][1], mc=FIRST["mc"][1], put=d["put"] * 1.2)
    pk = 0.0
    if wind:
        i = 1 if which != "floor" else 0
        delta = PIPE["delta"][1 if which != "floor" else 2]
        pk, kwh = pipe(delta, PIPE["v"][1], PIPE["wall"][i], PIPE["price"][i])
        d["el"] += kwh
        d["u"] *= WINDU[place][2 if which == "floor" else 1]   # check: calm hours belong in (b) too; were left out
    fac = 1.0
    if factory: fac = FAC[0] if which == "floor" else FAC[1]
    d["mc"] *= fac
    L, n = G["plant"](a, d)
    extra = CAPF * pk + 0.015 * pk
    return (sum(L) + extra) / n, [v / n for v in L] + [extra / n]

LINES = list(G["LINES"]) + ["liquor piping"]
OUT, STEPS, LOUT, SOLVE, KAP, RISK = {}, [], [], [], [], []
for place in ("permian", "coast"):
    T = T20[place]
    for label, kw in (("0 gulf_t3 hub as checked (reproduced)", dict(wind=False, factory=False, chem=False)),
                      ("1 plus a separate allowance for sorbent make-up and water", dict(wind=False, factory=False)),
                      ("2 plus wind contactor wall, liquor piping priced", dict(wind=True, factory=False)),
                      ("3 plus factory-made goods (the design)", dict(wind=True, factory=True)),
                      ("3e design with electric kiln on wind and solar", dict(wind=True, factory=True, ekiln=True)),
                      ("1f fans and factory goods, no wind wall", dict(wind=False, factory=True))):
        b = central(place, **kw)[0]
        if label.startswith("0"):
            # exact reproduction: gulf_t3's own simulator
            e = G["simulate"]("PH" if place == "permian" else "GH", False)["e"]
            STEPS.append([place, label, sig(b), sig(e), sig(100 * e / C0[place])])
        else:
            e = run(place, **kw)["e"]
            STEPS.append([place, label, sig(b), sig(e), sig(100 * e / C0[place])])
    floor = central(place, False, True, which="floor")[0]
    works, wl = central(place, False, True)
    c = run(place, False, True, quant=True)
    wind = run(place, True, True, quant=True)
    wworks = central(place, True, True)[0]
    kn = FIRST["mc"][1]                                       # no learning: first-plant capital
    nl_f, nl_w = run(place, False, True, kscale=kn)["e"], run(place, True, True, kscale=kn)["e"]
    dd = (1 - P_NOLEARN) * c["e"] + P_NOLEARN * nl_f
    wd = (1 - P_NOLEARN) * ((1 - P_WINDFAIL) * wind["e"] + P_WINDFAIL * c["e"]) + P_NOLEARN * ((1 - P_WINDFAIL) * nl_w + P_WINDFAIL * nl_f)
    first_e = run(place, False, False, first=True)["e"]
    first_w = central(place, False, False, first=True)[0]
    OUT[place] = dict(floor=floor, works=works, c=c, d=dd, first=first_e, first_w=first_w, wind=wind, wworks=wworks, wd=wd)
    LOUT += [[place, "if it works"] + [sig(v) for v in wl] + [sig(works)], [place, "steady expected"] + [sig(v) for v in c["lines"]] + [sig(c["e"])]]
    # what installed plant capital would pass on (c): cost is linear in the capital scale
    half = run(place, False, True, kscale=0.5)["e"]
    k = 0.5 + 0.5 * (T - half) / (c["e"] - half)
    KD = 375 + (838 + 153) * 0.75
    SOLVE.append([place, "plant capital and its upkeep, all blocks, before factory goods", sig(k), "installed $ per t/yr: design " + sig(KD) + ", needed " + sig(k * KD), sig(run(place, False, True, kscale=k)["e"])])
    SOLVE.append([place, "plant capital and upkeep free", "0", "expected cost of all other lines", sig(run(place, False, True, kscale=0.0)["e"])])
    KAP.append([place, sig(KD), sig(k * KD), sig(math.log(k * KD / 3600) / math.log(1 - 0.08))])
    for lab, off in (("overrun of mature capital", ("overrun",)), ("plants that underperform or close early", ("under",)), ("heat, storms, storage interruptions", ("heat", "storm", "store")),
                     ("well replacement", ("well",)), ("crediting shortfall", ("credit",)), ("chance factory goods do not appear", ("nofac",)),
                     ("sorbent and water price tail", ("makeup",)), ("spread of capital, prices, output between sites", ("spread",))):
        RISK.append([place, lab, sig(c["e"] - run(place, False, True, off=off)["e"])])

# ---------------- tests on the design, one at a time, (b) at Ector County
SENS = []
P = "permian"
def point_with(mod):
    d = G["fixed"](design(P, False), "central"); d["mc"] *= FAC[1]
    mod(d); L, n = G["plant"](design(P, False), d); return sum(L) / n
for label, mod in (("design, if it works", lambda d: None),
                   ("storage chain at the low end ($5 per stored t)", lambda d: d.update(put=5)),
                   ("free gas", lambda d: d.update(gas_p=0)),
                   ("free power", lambda d: d.update(p=0)),
                   ("no factory goods", lambda d: d.update(mc=d["mc"] / FAC[1])),
                   ("no sorbent make-up or water", lambda d: d.update(cons=0, wat=0)),
                   ("output 80 % instead of 90 %", lambda d: d.update(u=0.8)),
                   ("plant capital and upkeep free", lambda d: d.update(Kc=0, Kr=0, Kx=0))):
    SENS.append([label, sig(point_with(mod))])
SENS.append(["wind wall instead of fans", sig(OUT["permian"]["wworks"])])
SENS.append(["today's plant also buys factory goods: C0", sig(617 - (1 - FAC[1]) * (114 + 195 + 58.8 + 132))])

# ---------------- second-session check: alternative readings
CHK = []
def chk(what, b, e, c0): CHK.append([what, sig(b) if b != "" else "", sig(e), sig(100 * b / c0) if b != "" else "", sig(100 * e / c0)])
def g_over(key, over):
    a = dict(G["DES"][key], **over)
    return G["point"](a, G["fixed"](a, "central"))[0], G["simulate"](key, False, over)["e"]
ALLOW = {p: dict(cons=CHEM, wat=WAT[p]) for p in C0}
chk("gulf_t3 PH as published (make-up and water inside upkeep)", *g_over("PH", {}), C0["permian"])
chk("gulf_t3 PH with C0's separate allowance", *g_over("PH", ALLOW["permian"]), C0["permian"])
chk("gulf_t3 GH as published", *g_over("GH", {}), C0["coast"])
chk("gulf_t3 GH with C0's separate allowance", *g_over("GH", ALLOW["coast"]), C0["coast"])
def combo(wind, f, chem):
    b = G["DES"]["PH"]; o = dict(Kc=W["Kc"], el=W["el"]) if wind else {}
    for k in ("Kc", "Kr", "Kx"): o[k] = tuple(x * f for x in o.get(k, b[k]))
    return dict(o, **(ALLOW["permian"] if chem else {}))
FM = sum(FAC) / 3
for chem, lab in ((False, "as published"), (True, "with C0's separate allowance")):
    mix = [(1 - P_NOFAC) * g_over("PH", combo(w, FM, chem))[1] + P_NOFAC * g_over("PH", combo(w, 1.0, chem))[1] for w in (True, False)]
    chk("combo_t3 C3 Texas " + lab + ", chances counted", g_over("PH", combo(True, FAC[1], chem))[0], (1 - P_WINDFAIL) * mix[0] + P_WINDFAIL * mix[1], C0["permian"])
for p in C0:
    e = run(p, False, True, chem=False)["e"]; z = run(p, False, True, chem=False, kscale=0.0)["e"]
    chk("this design, make-up and water inside upkeep, " + p, central(p, False, True, chem=False)[0], e, C0[p])
    CHK.append(["installed plant that would pass on that reading, $ per t/yr, " + p, "", sig((T20[p] - z) / (e - z) * (375 + (838 + 153) * 0.75)), "", ""])
chk("this design, factory-price risk left out of (c), permian", "", run("permian", False, True, off=("nofac",))["e"], C0["permian"])
chk("same, and no overrun of mature capital", "", run("permian", False, True, off=("nofac", "overrun"))["e"], C0["permian"])
chk("same, and make-up and water inside upkeep (softest reading)", "", run("permian", False, True, chem=False, off=("nofac", "overrun"))["e"], C0["permian"])
write("check.csv", ["case", "if_it_works_or_blank", "expected", "pct_if_works", "pct_expected"], CHK)

# ---------------- budget by line at Ector County: what 20 % allows
c = OUT["permian"]["c"]; L = dict(zip(LINES, c["lines"]))
TODAY = {"air contactor (capital)": 114, "regeneration and rest of plant, compressor (capital)": 195 + 58.8, "upkeep, staff": 132 + 30.7 + 7.69,
         "gas": 12.7, "electricity": 13.4, "sorbent and water": 15 + 7.48, "compression power, transport, storage": 26.5, "monitoring": 4.17}
other = L["natural gas"] + L["electricity"] + L["sorbent and chemicals"] + L["water"] + L["transport and storage"] + L["monitoring and registry"]
plant_now = L["capital charge"] + L["failed plants' capital"] + L["upkeep, labor, tax"] + L["liquor piping"]
BUD = [["all plant lines (capital, failed capital, upkeep, piping)", sig(sum(v for k, v in TODAY.items() if "capital" in k or "upkeep" in k)), sig(plant_now), sig(T20["permian"] - other)],
       ["gas", sig(TODAY["gas"]), sig(L["natural gas"]), ""], ["electricity", sig(TODAY["electricity"]), sig(L["electricity"]), ""],
       ["sorbent and water", sig(TODAY["sorbent and water"]), sig(L["sorbent and chemicals"] + L["water"]), ""],
       ["transport and storage", sig(TODAY["compression power, transport, storage"]), sig(L["transport and storage"]), ""],
       ["monitoring", sig(TODAY["monitoring"]), sig(L["monitoring and registry"]), ""],
       ["total", "617", sig(c["e"]), sig(T20["permian"])]]
write("budget.csv", ["line", "today_as_designed", "design_steady_expected", "allowed_at_20pct_if_other_lines_stay"], BUD)
write("steps.csv", ["place", "step", "if_it_works", "steady_expected", "pct_of_C0"], STEPS)
write("lines.csv", ["place", "figure"] + LINES + ["total"], LOUT)
write("solve.csv", ["place", "number", "scale_needed", "reading", "cost_at_that_value"], SOLVE)
write("risks.csv", ["place", "risk_switched_off", "adds_usd_per_net_t_to_steady_expected"], RISK)
write("sensitivity.csv", ["test_permian_if_it_works", "usd_per_net_t"], SENS)
pk, kwh = pipe(*(PIPE[k][1] for k in ("delta", "v", "wall", "price")))
write("piping.csv", ["quantity", "value"], [["solution flow, m3/s, 5 Mt", sig(5e6 * (1e6 / 44) / 80 / 3.156e7)], ["installed $ per t/yr", sig(pk)], ["pumping kWh per gross t", sig(kwh)],
      ["installed $ million, 5 Mt site", sig(pk * 5)]])
KD = 375 + (838 + 153) * 0.75
write("maturity.csv", ["case", "doublings_at_8pct_from_STRATOS_capital", "plants_of_500kt"],
      [["gulf_t3 count, site discount apart from learning", "12", "3500"], ["gulf_t3 count, all from learning (carried)", "14", "18000"]]
      + [["capital that would pass on (c), " + p, KAP[i][3], "not reachable"] for i, p in enumerate(OUT)])
write("results.csv", ["place", "C0", "target20", "floor", "steady_if_works", "steady_expected", "p10", "median", "p90", "share_of_draws_at_target", "expected_with_road", "first_if_works", "first_expected", "net_t_per_yr_per_5Mt_hub", "wind_wall_if_works", "wind_wall_expected", "wind_wall_with_road"],
      [[k, sig(C0[k]), sig(T20[k]), sig(o["floor"]), sig(o["works"]), sig(o["c"]["e"]), sig(o["c"]["p10"]), sig(o["c"]["med"]), sig(o["c"]["p90"]), sig(o["c"]["hit"]), sig(o["d"]), sig(o["first_w"]), sig(o["first"]), sig(o["c"]["net"] * 5e6), sig(o["wworks"]), sig(o["wind"]["e"]), sig(o["wd"])] for k, o in OUT.items()])
RH = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(",")
NAME = "5 Mt hydroxide and gas-kiln hub with fans, shared wells, half the plant goods factory-made"
PL = {"permian": "Ector County, Texas", "coast": "Louisiana coast"}
rows, led = [], []
for k, o in OUT.items():
    c0, T, e = C0[k], T20[k], o["c"]["e"]
    rows.append([k, PL[k], "A", sig(c0), sig(T), NAME, "3500-18000 (12-14 doublings; paper case)", sig(o["floor"]), sig(o["works"]), sig(e), sig(o["d"]), "learning never arrives 0.25", sig(o["first"]),
                 sig(o["floor"] / c0), sig(o["works"] / c0), sig(e / c0), sig(o["d"] / c0), "yes" if e <= T else "no", "yes" if o["d"] <= T else "no", sig(o["c"]["net"] * 5e6), "plant capital with upkeep"])
    for var, v in (("current cost (T3)", c0), ("floor (T3)", o["floor"]), ("if it works (T3)", o["works"]), ("steady expected (S20)", e), ("expected (E20)", o["d"])):
        led.append(["dac_" + k + "_s20", var + ": " + ("STRATOS as designed" if var.startswith("current") else NAME), "model", 2025, "", "", sig(v), sig(o["floor"]), "A", "5",
                    "capital at 7.5 %, upkeep, staff, sorbent, water, energy, compression, transport, storage, monitoring, net factor",
                    ("PAPER CASE: " if v <= 100 else "") + "site, permits, engineering design, any mature operation", "plant capital with upkeep", "gulf_t3;combo_t3;china_t3;baseline_t3", "N,D,A"])
write("ratios.csv", RH, rows)
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
write("sources.csv", ["key", "url", "what_was_read", "how"], [
 ["sibling_notes", "../gulf_t3 ../combo_t3 ../cold_wind_t3 ../china_t3 ../baseline_t3 ../buydown_e20 ../limits_t3", "plant function, inputs, factory factor, wind contactor, chemicals and water prices, baselines, learning", "read"],
 ["keith2018", "https://www.jefftk.com/keith2018.pdf", "pages 1575-1581: process figure (solution streams, CO2 captured per hour), unit energies, capital per tonne table", "pages read"],
 ["pipe_price", "web search summaries of cost-guide pages", "no usable bid figure; $100,000-400,000 per inch-mile seen on an unsourced cost guide", "search summary only"],
 ["phoenix_unit_cost", "https://phoenix.gov/pddsite/Documents/Impact%20Fees/Water%20and%20Wastewater%20Unit%20Cost%20Study_08142024_v2.pdf", "nothing", "refused (403)"]])
for n in ("results", "steps", "lines", "risks", "solve", "sensitivity", "budget", "maturity", "check"):
    print("==", n); print(open(os.path.join(HERE, n + ".csv")).read())
