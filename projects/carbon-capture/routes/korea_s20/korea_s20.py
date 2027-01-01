#!/usr/bin/env python3
"""Korea, stable-state target: expected cost within 20 % of today's ($969, target $194).
AI desk model; nothing measured; no expert review. Standard library, deterministic (seed 20261231).
2025 USD per NET tonne of CO2 from ordinary air, capital at 7.5 % a year, no credits or revenue.
Machine lines and inputs are imported from ../korea_t3 (never written to); the outfall slag model from ../pruned_e20.

DESIGNS, WRITTEN BEFORE THE FIRST RUN
 M-H  factory-made solid-amine modules (1 Mt/y) beside a steel works, heat bought as steam, CO2 to a large shared
      offshore store in Korean waters (does not exist).
 M-S  the same, liquid CO2 shipped to a store abroad (Malaysia or Australia).
 K-H  the 5 Mt hydroxide and gas-kiln complex of korea_t3 on the same shared Korean store.
 K-S  the same, shipped abroad.
 S    ground steel slag in the cooling-water outfall at Dangjin (carried; re-read for the stable state).
Central values: no factory discount (no Korean price document found); heat at the one documented steam price ($9.2/GJ);
power at the average industrial tariff ($128, no night-only running); storage $60 (hub) and $95 (ship) a stored tonne.

SECOND SESSION (2 January 2027): shipping 95 (60-145) -> 145 (65-225), derived from the one opened chain figure; if the Korean
store never opens, a mature plant ships instead of staying a first plant; the slag "if it works" comes from the same model as its
expected cost; bridges, slag conditions and the Korean store project's budget added (bridge.csv, slag.csv, storage_check.csv)."""
import csv, importlib.util, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES_DIR") or os.path.join(HERE, "..")
sys.dont_write_bytecode = True
SEED, N = 20261231, 200_000
C0, TGT = 969.0, 0.20 * 969.0

# --- import korea_t3: definitions and design section only (its own outputs are not re-run)
src = open(os.path.join(ROUTES, "korea_t3", "korea_t3.py"), encoding="utf-8").read()
head = src.split("# ---------------------------------------------------------------- 1.")[0]
sec2 = src.split("# ---------------------------------------------------------------- 2. designs")[1].split("RES = {}")[0]
K = {"__file__": os.path.join(ROUTES, "korea_t3", "korea_t3.py"), "__name__": "korea_t3_defs"}
exec(compile(head + "\nLAND = (4, 14, 35)\n" + sec2, "korea_t3", "exec"), K)
tri, plant, LINES, TECH = K["tri"], K["plant"], K["LINES"], K["TECH"]

s = importlib.util.spec_from_file_location("pruned_e20", os.path.join(ROUTES, "pruned_e20", "pruned_e20.py"))
PR = importlib.util.module_from_spec(s); s.loader.exec_module(PR)

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == 0: return "0"
    v = round(x, n - 1 - int(math.floor(math.log10(abs(x)))))
    return str(int(v)) if v == int(v) else repr(v)

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ------------------------------------------------------------------ designs
HUB = (30, 60, 100)                               # $ per stored t: a 2023 article's figure for after 2050, 15 + 45 [A on S]
# ships: whole chain with capture, Northeast Asia to Australia, 167-287 [S, bcg] less capture 60-100 [A; 60 is the Korean plan's]
SHIP = (65, 145, 225)                             # was (60, 95, 145), which had no document [D on S, A]
HEAT = (4, 9.2, 12)                               # $/GJ steam [S for 9.2]
M = dict(K["DES"]["K2"], heat_p=HEAT, cf=(0.85, 0.95, 1.02))       # monsoon humidity and winter cold on amine output [A]
KK = dict(K["DES"]["K1"])                                           # winter loss (0.7, 0.85, 1.0) already in korea_t3
DES = {"M-H": dict(M, put=HUB), "M-S": dict(M, put=SHIP), "K-H": dict(KK, put=HUB), "K-S": dict(KK, put=SHIP)}
NAME = {"M-H": "amine modules, steam at a steel works, shared Korean offshore store", "M-S": "amine modules, steam, shipped abroad",
        "K-H": "5 Mt hydroxide and gas-kiln complex, shared Korean offshore store", "K-S": "5 Mt hydroxide complex, shipped abroad"}
# outage shares of the year (low, mode, high) [A]
def outages(k):
    o = [("typhoon", (0.0, 0.01, 0.04)), ("store or ships", (0.01, 0.04, 0.12) if k.endswith("S") else (0.0, 0.02, 0.10))]
    if k.startswith("M"): o.append(("heat source stops", (0.0, 0.02, 0.08)))
    return o
MON = (0.0, 0.02, 0.05)                           # credit withheld by monitoring [A]
CLOSE = 0.05                                      # share of established plants that close early [A]

def central(a):
    d = {k: a[k][1] for k in TECH}
    d.update({k: v[1] for k, v in K["MATURE"].items()})
    return d

def point(a, d):
    L, n = plant(a, d)
    return sum(L) / n, [x / n for x in L]

def floor(k):
    a = DES[k]; d = K["fixed"](a, "floor")
    d["put"] = a["put"][0]; d["heat_p"] = a["heat_p"][0] if a["heat"][1] else 0
    return point(a, d)[0]

# first plant: own storage chain, no hub (korea_t3); ship designs pay the top of the ship range
def first_a(k):
    a = DES[k]
    put = (90, 150, 260) if k.endswith("H") else (95, 145, 260)
    b = dict(a, put=put)
    if k.startswith("K"): b.update(sc=(1.0, 1.0, 1.0), mrv=(1.9, 2.7, 4.4), dead1=0.15)
    return b

def simulate(k, first=False, over=None, n=N, mature=None, out=None, mon=MON, close=CLOSE):
    a = dict(first_a(k) if first else DES[k], **(over or {}))
    rng = random.Random(SEED)
    base = K["FIRST"] if first else dict(K["MATURE"], **(mature or {}))
    pdead = a["dead1"] if first else close
    A1, tot, nets, cs = math.sqrt(0.5), [0.0] * len(LINES), 0.0, []
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    out = outages(k) if out is None else out
    for _ in range(n):
        z = rng.gauss(0, 1)
        corr = lambda s=1: Phi(s * A1 * z + A1 * rng.gauss(0, 1))
        d = {q: tri(corr(), base[q]) for q in ("mc", "em", "delay")}
        d["u"] = tri(corr(-1), base["u"])
        for q in ("om", "p", "c"): d[q] = tri(rng.random(), base[q])
        for q in TECH: d[q] = tri(rng.random(), a[q])
        for _, v in out: d["u"] *= 1 - tri(rng.random(), v)
        withheld = tri(rng.random(), mon)
        dead = rng.random() < pdead
        L, net = plant(a, d, dead, tri(rng.random(), (0.5, 1.0, 1.0001)))
        net *= 1 - withheld
        for j, v in enumerate(L): tot[j] += v
        nets += net
        cs.append(sum(L) / net if net > 0 else math.inf)
    cs.sort()
    return dict(e=sum(tot) / nets, cost=sum(tot) / n, net=nets / n, lines=[x / nets for x in tot], p10=cs[n // 10], p90=cs[9 * n // 10],
                hit=sum(c <= TGT for c in cs) / n)

# chance the stable state is never reached [A]: learning never gets there 0.25 (buydown_e20); no Korean store 0.5 (roadmap_t3);
# shipping needs only an agreement and a foreign store, 0.1
NEVER = {k: 1 - 0.75 * (0.5 if k.endswith("H") else 0.9) for k in DES}
PLANTS = {"M-H": "about 14 doublings of capital at 8 % a doubling (beyond any plausible build), 7 at 15 %, plus a store in operation", "K-H": "12-14 doublings, 3,500-18,000 plants of 0.5 Mt (gulf_t3), plus a store in operation"}
PLANTS["M-S"], PLANTS["K-S"] = PLANTS["M-H"], PLANTS["K-H"].replace("a store in operation", "shipping and a foreign store in operation")

RES = {}
SIM = {k: (simulate(k), simulate(k, True)) for k in DES}
def mix(parts):                                   # chance-weighted cost over chance-weighted tonnes
    return sum(p * x["cost"] for p, x in parts) / sum(p * x["net"] for p, x in parts)
LEARN, STORE, ABROAD = 0.75, 0.5, 0.9
ROADS = []
for k in DES:
    a = DES[k]; p = NEVER[k]
    b, bl = point(a, central(a))
    m, f = SIM[k]
    old = mix([(1 - p, m), (p, f)])               # as first written: no store = first plant for ever
    if k.endswith("H"):                           # no Korean store: the mature plant ships
        sh = SIM[k[0] + "-S"][0]
        road = mix([(LEARN * STORE, m), (LEARN * (1 - STORE) * ABROAD, sh), (1 - LEARN + LEARN * (1 - STORE) * (1 - ABROAD), f)])
    else: road = old
    ROADS.append([k, sig(m["e"]), sig(f["e"]), sig(p), sig(old), sig(road), sig((1 - p) * m["e"] + p * C0)])
    first_w = dict(central(first_a(k)), **{q: v[1] for q, v in K["FIRST"].items()})
    RES[k] = dict(floor=floor(k), b=b, bl=bl, c=m, d=road, first=f, first_works=point(first_a(k), first_w)[0])
    RES[k]["tpy"] = (5e6 if k.startswith("K") else 1e6) * m["net"]
write("road.csv", ["design", "steady_expected", "first_plant_expected", "chance_this_state_never_reached", "never_reached_stays_first_plant", "with_shipping_if_no_store (used)",
                   "never_reached_costs_C0 (plain average)"], ROADS)

# ---- from korea_t3's 473 to (b), one input at a time; then from (b) to (c), one group of risks at a time
BR = []
for k, t3 in (("K-H", "K1"), ("M-H", "K2")):
    a = dict(K["DES"][t3])
    f = lambda: point(a, central(a))[0]
    BR.append([k, "b", "korea_t3, mature, if it works", sig(f()), ""])
    last = f()
    for lab, q in (("storage: own chain 110 or 150 -> shared hub 60", "put"), ("steam price 4 -> 9.2", "heat_p"), ("output loss in winter and monsoon", "cf")):
        if a[q] == DES[k][q]: continue
        a[q] = DES[k][q]; BR.append([k, "b", lab, sig(f()), sig(f() - last)]); last = f()
    mid = lambda v: (v[1],) * 3
    ov, mt = {q: mid(DES[k][q]) for q in TECH}, {q: mid(v) for q, v in K["MATURE"].items()}
    o, mo, cl = [], (0.0, 0.0, 0.0), 0.0
    run = lambda: simulate(k, over=ov, n=50_000, mature=mt, out=o, mon=mo, close=cl)["e"]
    last = run(); BR.append([k, "c", "every risk at its central value", sig(last), ""])
    for lab in ("plant cost: spread of sites and of where learning ends", "output and energy use", "prices of gas, steam, power; sorbent and heat use", "carbon of the grid's power",
                "storage price", "land and monitoring price", "typhoon, store and heat outages", "monitoring credit withheld", "5 % of plants close early"):
        if lab.startswith("plant"): mt.update(mc=K["MATURE"]["mc"], om=K["MATURE"]["om"]); ov.update({q: DES[k][q] for q in ("Kc", "Kr", "Kx", "sc")})
        elif lab.startswith("output"): mt.update(u=K["MATURE"]["u"], em=K["MATURE"]["em"]); ov.update({q: DES[k][q] for q in ("cf", "el")})
        elif lab.startswith("prices"): mt.update(p=K["MATURE"]["p"]); ov.update({q: DES[k][q] for q in ("gas_p", "heat_p", "cons", "heat", "gas", "wat")})
        elif lab.startswith("carbon"): mt.update(c=K["MATURE"]["c"])
        elif lab.startswith("storage"): ov.update(put=DES[k]["put"])
        elif lab.startswith("land"): ov.update(land=DES[k]["land"], mrv=DES[k]["mrv"])
        elif lab.startswith("typhoon"): o = outages(k)
        elif lab.startswith("monitoring"): mo = MON
        else: cl = CLOSE
        e = run(); BR.append([k, "c", lab, sig(e), sig(e - last)]); last = e
    BR.append([k, "c bound", "plant-cost multiplier fixed (if its spread is read as learning risk)", sig(simulate(k, n=50_000, mature=dict(mc=mid(K["MATURE"]["mc"])))["e"]), ""])
BR.append(["K-H", "c bound", "storage at korea_t3's own-chain price, 110 (60-220), instead of the hub", sig(simulate("K-H", over=dict(put=(60, 110, 220)), n=50_000)["e"]), ""])
write("bridge.csv", ["design", "figure", "step", "usd_per_net_t", "change"], BR)

# the one Korean store project with a published budget: KRW 2.9529 trillion for 1.2 Mt a year [S, ministry], capture included, never built
KRW = 1400.0                                      # won per dollar [A]
capex = 2.9529e12 / KRW / 1.2e6
write("storage_check.csv", ["item", "value", "note"],
      [["East Sea project budget, $ per t a year", sig(capex), "KRW 2.9529 trillion, 1.2 Mt a year; includes capture in Ulsan and Busan, split not published"],
       ["the same as a yearly charge, $ per t stored", sig(capex * K["CAPF"]), "7.5 %, no running cost; an upper reading for storage because capture is inside"],
       ["article's figure, 2030", "70", "20 transport + 50 storage; no study named"], ["article's figure, after 2050", "60", "15 + 45; the design's central value"],
       ["ships: chain 167-287 less capture 60-100", "67-227", "mid 147; BCG gives no split"]])

# ------------------------------------------------------------------ outfall slag, stable state: consent given and uptake shown
class Fixed(random.Random):
    """pins chosen triangular draws of pruned_e20's slag model, recognized by their limits"""
    pins = {}
    def triangular(self, lo, hi, mode):
        x = super().triangular(lo, hi, mode)
        return self.pins.get((lo, hi, mode), x)
SHARE, PRICE = (.15, 1., .65), (0, 12, 5)         # dissolved share; slag price
def slag_run(zero, runaway=0.15, A=182e3, n=N, pins=None):
    f = PR.slag(A, runaway, zero); rng = Fixed(SEED); rng.pins = pins or {}
    C = T = 0.0
    for _ in range(n):
        c, net, _x = f(rng); C += c; T += net
    return C / T, T / n
SL_C, SL_T = slag_run(0.0)
SL_LOW = slag_run(0.10)        # pruned_e20's own chance of no uptake left in, consent given
SL_30 = slag_run(0.30)
SL_NORUN = slag_run(0.0, 0.0)
class Mode:                                        # every draw at its most likely value; no crusting, no closure
    def triangular(self, lo, hi, mode): return mode
    def random(self): return 1.0
_c, SL_BT, _ = PR.slag(182e3, 0.0, 0.0)(Mode()); SL_B = _c / SL_BT
SL_65, SL_100 = slag_run(0.0, 0.0, pins={SHARE: .65}), slag_run(0.0, 0.0, pins={SHARE: 1.0})
SL_100F = slag_run(0.0, 0.0, pins={SHARE: 1.0, PRICE: 0.0})
SL_D, SL_FLOOR = 604.0, 39.0                      # pruned_e20, reconcile_slag (carried)

# ------------------------------------------------------------------ outputs
r = lambda x: sig(x / C0)
rows = []
for k, x in RES.items():
    e = x["c"]["e"]
    rows.append(["korea", "Korean south-east and west industrial coasts", "A (paper)", "969", sig(TGT), k + ": " + NAME[k], PLANTS[k],
                 sig(x["floor"]), sig(x["b"]), sig(e), sig(x["d"]), sig(NEVER[k]), sig(x["first"]["e"]), r(x["floor"]), r(x["b"]), r(e), r(x["d"]),
                 "yes" if e <= TGT else "no", "yes" if x["d"] <= TGT else "no", sig(x["tpy"]), "plant capital with upkeep; storage" + ("; sorbent and heat" if k[0] == "M" else "; kiln gas")])
rows.append(["korea", "Dangjin cooling-water outfall", "A (paper)", "969", sig(TGT), "S: ground steel slag in a station outfall", "one demonstration outfall with consent [A]",
             sig(SL_FLOOR), sig(SL_B), sig(SL_C), sig(SL_D), "0.94-0.99 (consent)", sig(SL_D), r(SL_FLOOR), r(SL_B), r(SL_C), r(SL_D),
             "yes" if SL_C <= TGT else "no", "yes" if SL_D <= TGT else "no", sig(SL_T), "uptake in an outfall never measured; consent; spare slag"])
write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","), rows)
write("results.csv", ["design", "floor", "if_it_works", "steady_expected", "p10", "p90", "share_of_draws_at_target", "with_road", "first_if_works", "first_expected"],
      [[k, sig(x["floor"]), sig(x["b"]), sig(x["c"]["e"]), sig(x["c"]["p10"]), sig(x["c"]["p90"]), sig(x["c"]["hit"]), sig(x["d"]), sig(x["first_works"]), sig(x["first"]["e"])] for k, x in RES.items()])

G = [("plant capital (incl. failed)", (0, 1)), ("upkeep, labor, land", (2, 10)), ("heat or gas", (3, 4)), ("electricity", (5,)), ("sorbent, water", (6, 7)), ("storage and transport", (8,)), ("monitoring", (9,))]
ALLOW = [60, 25, 45, 20, 15, 25, 4]               # a split of $194 [A]
grp = lambda L: [sum(L[i] for i in ix) for _, ix in G]
tree = [[G[i][0], ALLOW[i]] + [sig(grp(RES[k][w])[i]) if w == "bl" else sig(grp(RES[k]["c"]["lines"])[i]) for k in DES for w in ("bl", "x")] for i in range(7)]
tree.append(["total", sum(ALLOW)] + [sig(v) for k in DES for v in (RES[k]["b"], RES[k]["c"]["e"])])
write("cost_tree.csv", ["line", "may_cost_at_20pct"] + [k + c for k in DES for c in ("_if_it_works", "_steady_expected")], tree)

# what it would take: storage price for a pass, capital multiple for a pass, single changes (steady expected)
def solve(fn, lo, hi):
    if fn(lo) > TGT: return None
    if fn(hi) <= TGT: return hi
    for _ in range(18):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if fn(m) <= TGT else (lo, m)
    return lo
NS = 20_000
NEED = []
for k, a in DES.items():
    st = lambda p: simulate(k, over=dict(put=(p, p, p)), n=NS)["e"]
    cap = lambda s, p=a["put"]: simulate(k, over=dict(Kc=tuple(v * s for v in a["Kc"]), Kr=tuple(v * s for v in a["Kr"]), Kx=tuple(v * s for v in a["Kx"]), put=p), n=NS)["e"]
    ps = solve(st, 0.0, 300.0); cs = solve(cap, 0.0, 1.0); cs30 = solve(lambda s: cap(s, (30, 30, 30)), 0.0, 1.0)
    NEED.append([k, "steady expected with storage free", sig(st(0.0))])
    NEED.append([k, "storage price that gives a pass, $ per stored t", "none" if ps is None else sig(ps)])
    NEED.append([k, "capital (share of design) that gives a pass, storage as designed", "none, even free" if cs is None else sig(cs)])
    NEED.append([k, "capital (share of design) that gives a pass, storage $30", "none, even free" if cs30 is None else sig(cs30)])
for k, a in DES.items():
    T = [("storage 30", dict(put=(30, 30, 30))), ("capital x 0.8 (Korean factory build, no document)", dict(Kc=tuple(v * .8 for v in a["Kc"]), Kr=tuple(v * .8 for v in a["Kr"])))]
    if k[0] == "M":
        T += [("heat at $4", dict(heat_p=(4, 4, 4))), ("sorbent $20 a gross t", dict(cons=(20, 20, 20))),
              ("all three and storage 30", dict(put=(30, 30, 30), heat_p=(4, 4, 4), cons=(20, 20, 20), Kc=tuple(v * .8 for v in a["Kc"]), Kr=tuple(v * .8 for v in a["Kr"])))]
    for lab, ov in T:
        NEED.append([k, "steady expected: " + lab, sig(simulate(k, over=ov)["e"])])
write("need.csv", ["design", "test", "value"], NEED)
write("slag.csv", ["case", "usd_per_net_t", "net_t_per_year"],
      [["stable: consent given, uptake shown (pruned_e20 lines, no zero-uptake draw)", sig(SL_C), sig(SL_T)],
       ["consent given, 10 % chance of no uptake still open", sig(SL_LOW[0]), sig(SL_LOW[1])],
       ["consent given, 30 % chance of no uptake (as for canals)", sig(SL_30[0]), sig(SL_30[1])],
       ["stable, and no runaway carbonate risk", sig(SL_NORUN[0]), sig(SL_NORUN[1])],
       ["if it works, the same lines at their most likely values", sig(SL_B), sig(SL_BT)],
       ["stable, dissolved share measured at 65 %, no crusting", sig(SL_65[0]), sig(SL_65[1])],
       ["stable, everything dissolves, no crusting", sig(SL_100[0]), sig(SL_100[1])],
       ["stable, everything dissolves, no crusting, slag free", sig(SL_100F[0]), sig(SL_100F[1])],
       ["if it works, idle slag outside Korea (reconcile_slag, carried)", "168", "29000"], ["if it works, Korean case with slag at $5 (reconcile_slag, carried)", "210", "29000"], ["with the road (pruned_e20, carried)", sig(SL_D), ""]])

inputs = [[k, t, sig(a[t][0]), sig(a[t][1]), sig(a[t][2])] for k, a in DES.items() for t in TECH]
inputs += [["all", "mature " + t, sig(v[0]), sig(v[1]), sig(v[2])] for t, v in K["MATURE"].items()]
inputs += [[k, "outage " + n, sig(v[0]), sig(v[1]), sig(v[2])] for k in DES for n, v in outages(k)]
inputs += [["all", "monitoring credit withheld", "0", "0.02", "0.05"], ["all", "plants closing early", "", "0.05", ""]]
inputs += [[k, "chance never stable", "", sig(v), ""] for k, v in NEVER.items()]
write("inputs.csv", ["design", "input", "low", "mode", "high"], inputs)

cols = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
        "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
        "binding_constraint", "source_keys", "tag"]
INC = "capital, upkeep, labor, land, energy, sorbent, water, compression, transport, storage, monitoring, net factor"
led = []
def row(var, val, best, mt, lim, src="korea_t3;esg_plan;zep;asiatoday_donghae"):
    led.append(["dac_korea_s20", var, "model", 2025, "", "", sig(val), sig(best), "A", sig(mt), INC,
                ("PAPER CASE: " if val <= 100 else "") + "site, consent, a usable store or spare slag, any operation", lim, src, "D,N,A,S"])
for k, x in RES.items():
    mt = x["tpy"] / 1e6
    for var, v in (("floor (T3)", x["floor"]), ("if it works (T3)", x["b"]), ("steady expected (S20)", x["c"]["e"]), ("expected (E20)", x["d"])):
        row(var + ": " + NAME[k], v, x["floor"], mt, "plant capital; storage")
for var, v in (("floor (T3)", SL_FLOOR), ("if it works (T3)", SL_B), ("steady expected (S20)", SL_C), ("expected (E20)", SL_D)):
    row(var + ": ground steel slag in the Dangjin outfall", v, SL_FLOOR, SL_T / 1e6, "unmeasured uptake; consent; spare slag", "reconcile_slag;pruned_e20")
row("current cost (T3): hydroxide model plant, as designed", C0, 859, 0.5, "capital; storage", "baseline_t3")
write("ledger.csv", cols, led)

for k, x in RES.items(): print(k, sig(x["floor"]), sig(x["b"]), sig(x["c"]["e"]), sig(x["d"]), "first", sig(x["first_works"]), sig(x["first"]["e"]), sig(x["tpy"]), sig(x["c"]["hit"]))
for t in tree: print(t)
for t in NEED: print(t)
print("slag", SL_C, SL_T, SL_LOW, SL_30, SL_NORUN)
for t in BR + ROADS: print(t)
print("slag b", SL_B, SL_BT, SL_65, SL_100, SL_100F)
