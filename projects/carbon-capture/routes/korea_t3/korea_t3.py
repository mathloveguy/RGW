#!/usr/bin/env python3
"""Can air capture in Korea reach 3 % of its current cost? AI desk model; nothing measured; no expert review.
Standard library, deterministic (seed 20261231). 2025 USD per NET tonne, capital 7.5 % a year, no credits or revenue.
Tags: S source opened, N sibling note, D derived, A assumed or judged, U search summary or unverified.

DESIGNS, WRITTEN BEFORE THE FIRST RUN
 K1  5 Mt/y hydroxide and gas-kiln complex at Ulsan or Pohang, Korean-built, one shared offshore trunk line and wells.
 K1E the same with an electric calciner (no kiln CO2 to store), round the clock.
 K2  1 Mt/y solid amine regenerated on waste heat beside a steel works (Pohang, Gwangyang, Dangjin), offshore storage.
 Carried from checked sibling notes, not recomputed: ground steel slag in a station outfall; magnesia in an outfall.
 Not computed: night-only running (idle equipment), seawater electrolysis (ocean_t3), passive contactors (air side saves little).
Machine line structure and shared first/mature inputs follow ../gulf_t3 (copied, so nothing there is rewritten)."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
CAPF = (1 + IDC) * (0.075 + 0.10 * SFF)
C0, C0_LOW = 969.0, 859.0          # ../baseline_t3/common_c0.csv, Korea (hydroxide model plant) [N]
T, T_LOW = 0.03 * C0, 0.03 * C0_LOW

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == math.inf: return "no removal"
    if x == 0: return "0"
    v = round(x, n - 1 - int(math.floor(math.log10(abs(x)))))
    return str(int(v)) if v == int(v) else repr(v)

def tri(p, v):
    lo, m, hi = v
    if hi <= lo: return lo
    f = (m - lo) / (hi - lo)
    return lo + math.sqrt(p * (hi - lo) * (m - lo)) if p < f else hi - math.sqrt((1 - p) * (hi - lo) * (hi - m))

# ---------------------------------------------------------------- 1. current cost, rebuilt from baseline_t3 inputs
# (hydroxide plant, 500,000 t/y; per t of nameplate-year; low, mode, high)
H = dict(K=(2900, 3600, 4300), loc=(0.9, 1.0, 1.15), u=(0.85, 0.90, 1.00), cf=(0.7, 0.85, 1.0), om=(0.02, 0.03, 0.04),
         staff=(60, 90, 140), wage=(100e3, 130e3, 160e3), gas=(10, 12, 16), power=(110, 128, 140), carbon=(0.05, 0.15, 0.42),
         chem=(0, 8, 32), store=(100, 150, 250), mrv=(2.0, 3.5, 7.0), water=(1, 4, 10))
CUR = ("capital: air contactor", "capital: regeneration", "capital: rest of plant", "upkeep, tax, insurance", "labor and overhead",
       "gas", "electricity", "sorbent and water", "transport and storage", "monitoring and registry", "land")

def current(over, n=N):
    spec = dict(H, **over)
    land = spec.pop("land", (0, 0, 0))
    rng, lr = random.Random(SEED), random.Random(SEED + 1)
    tot, lines, nets = [], [0.0] * len(CUR), 0.0
    for _ in range(n):
        d = {k: tri(rng.random(), v) for k, v in spec.items()}
        cap = d["K"] * d["loc"]
        g = d["u"] * d["cf"]
        net = g * (1 - 0.06 - 0.294 * d["carbon"])
        c = cap * CAPF
        lab = 1.25 * d["staff"] * d["wage"] / 500_000
        L = [0.31 * c, 0.53 * c, 0.16 * c, d["om"] * cap, lab, g * 5.25 * d["gas"], g * 0.194 * d["power"],
             g * (d["chem"] + d["water"]), g * d["store"], net * d["mrv"], tri(lr.random(), land)]
        for j, v in enumerate(L): lines[j] += v
        nets += net
        tot.append(sum(L) / net)
    tot.sort()
    return dict(low=tot[n // 10], mid=tot[n // 2], high=tot[9 * n // 10], lines=[x / nets for x in lines], mean=sum(lines) / nets)

# land: 0.25 m2 per t/y (0.1-0.4) at $350-1,400/m2, 7.5 % a year, land keeps its value [A; no industrial-land price found]
LAND = (4, 14, 35)
cur_readings = [("baseline_t3 inputs (common C0)", {}), ("with land", dict(land=LAND)), ("no winter derate (cf = 1)", dict(cf=(1, 1, 1))),
                ("storage at 60 (60-100)", dict(store=(40, 60, 100))), ("storage at 220 (150-300)", dict(store=(150, 220, 300))),
                ("Korean-built, capital 20 % lower", dict(loc=(0.72, 0.8, 0.92))),
                ("storage also charged on the kiln's own CO2, as the designs are", dict(store=(128, 192, 320)))]
CURR = [(n_, current(o)) for n_, o in cur_readings]
write("current_cost.csv", ["reading", "p10", "median", "p90", "target_3pct_of_median"],
      [[n_, sig(r["low"]), sig(r["mid"]), sig(r["high"]), sig(0.03 * r["mid"])] for n_, r in CURR])
BASE = CURR[0][1]

# ---------------------------------------------------------------- 2. designs
pt = lambda x: (x, x, x)
Z = pt(0)
SCALE = (0.62, 0.75, 0.90)
KX = (90, 153, 199)
# gas_p $/GJ LNG; heat_p $/GJ of recovered waste heat incl exchangers; put $ per t stored (compression, ship or pipe, wells);
# land $ per t/y a year. Climate factor cf: winter mean near freezing only part of the year (A).
# Second session: the hydroxide designs take the same winter loss as the current-cost plant (was 0.85 / 0.92 / 1.0, milder than C0's own);
# the amine takes none, as the sorbent plant in baseline_t3.
COLD = (0.7, 0.85, 1.0)
def D(name, mt, Kc, Kr, Kx, el, gas, heat, heat_p, cons, wat, put, mrv, sc, f0, dead1, cf):
    return dict(name=name, mt=mt, Kc=Kc, Kr=Kr, Kx=Kx, el=el, gas=gas, heat=heat, heat_p=heat_p, cons=cons, wat=wat, put=put,
                mrv=mrv, gas_p=(10, 12, 16), sc=sc, f0=f0, dead1=dead1, cf=cf, land=LAND)
DES = {
 "K1": D("5 Mt hydroxide and gas-kiln complex, shared offshore store", 5, pt(375), pt(838), KX, pt(190), pt(5.25), Z, Z, Z, pt(1), (60, 110, 220), (1.0, 2.0, 4.4), SCALE, 0.06, 0.15, COLD),
 # electric calciner: 5.25 GJ at 90 % = 1.62 MWh/t more; kiln capital unchanged (A)
 "K1E": D("the same with an electric calciner", 5, pt(375), pt(838), KX, pt(1810), Z, Z, Z, Z, pt(1), (60, 110, 220), (1.0, 2.0, 4.4), SCALE, 0.06, 0.25, COLD),
 "K2": D("1 Mt solid amine on steel-works waste heat", 1, (330, 600, 1100), (160, 290, 600), KX, (200, 350, 700), Z, (7, 10, 15), (1, 4, 11), (20, 60, 120), pt(0), (90, 150, 260), (1.9, 2.7, 4.4), pt(1), 0.05, 0.50, pt(1.0)),
}
# floors: storage 40 (new offshore facility at very large scale, A); power 46 = nuclear generation cost of 66 won/kWh if a direct
# contract were allowed (U); gas 10; waste heat 0.5; land 3; equipment at its best and built in Korea at 0.8 (A)
FLOOR = dict(put=40, p=46, gas_p=10, heat_p=0.5, land=3, cf=1.0, loc=0.8, c=0.012, mrv=1.0)
# power: today's average industrial tariff for both (second session; mature was 70 / 100 / 140, but a plant running all hours pays the average)
MATURE = dict(mc=(0.748, 1.0, 1.66), om=(0.028, 0.0365, 0.050), em=(0.95, 1.0, 1.2), p=(100, 128, 145), c=(0.05, 0.15, 0.42), delay=pt(0), u=(0.80, 0.90, 0.92))
FIRST = dict(mc=(1700 / 1412, 3200 / 1412, 4500 / 1412), om=(0.025, 0.04, 0.055), em=(1.0, 1.3, 2.0), p=(100, 128, 145), c=(0.05, 0.15, 0.42), delay=(0, 1, 2.5), u=(0.35, 0.70, 0.90))
TECH = ("Kc", "Kr", "Kx", "el", "gas", "heat", "heat_p", "cons", "wat", "put", "mrv", "gas_p", "sc", "cf", "land")
LINES = ("capital charge", "failed plants' capital", "upkeep, labor, tax", "natural gas", "waste heat", "electricity",
         "sorbent and chemicals", "water", "transport and storage", "monitoring and registry", "land")

def plant(a, d, dead=False, spent=1.0):
    K = d["Kc"] + (d["Kr"] + d["Kx"]) * d["sc"]
    capital = CAPF * d["mc"] * (1 + 0.0556 * d["delay"]) * K
    if dead:
        return [0, spent * capital] + [0] * 9, 0.0
    u, em = d["u"] * d["cf"], d["em"]
    mwh = d["el"] * em / 1000
    stored = 1 + d["gas"] * em * 0.056 * 0.95
    net = max(u * (1 - a["f0"] * em - (mwh + (0.10 if d["gas"] else 0.0)) * d["c"]), 0.0)
    return [capital, 0, d["om"] * d["mc"] * K, u * d["gas"] * em * d["gas_p"], u * d["heat"] * em * d["heat_p"], u * mwh * d["p"],
            u * d["cons"], u * d["wat"], u * d["put"] * stored, net * d["mrv"], d["land"]], net

def fixed(a, mode, first=False):
    base = FIRST if first else MATURE
    d = {k: a[k][1] for k in TECH}
    d.update({k: v[1] for k, v in base.items()})
    if mode == "floor":
        d.update({k: a[k][0] for k in TECH})
        d.update({k: v[0] for k, v in base.items()})
        d.update(put=FLOOR["put"], mrv=FLOOR["mrv"], gas_p=FLOOR["gas_p"], heat_p=FLOOR["heat_p"] if a["heat"][1] else 0,
                 land=FLOOR["land"], cf=FLOOR["cf"], delay=0)
        d["u"] = base["u"][2]
        if not first:
            d.update(p=FLOOR["p"], c=FLOOR["c"])
        d["mc"] = base["mc"][0] * (FLOOR["loc"] if not first else 1.0)
    return d

def point(a, d):
    L, n = plant(a, d)
    return sum(L) / n, [x / n for x in L]

def simulate(a, first):
    rng = random.Random(SEED)
    base = FIRST if first else MATURE
    pdead = a["dead1"] if first else 0.02
    A1, tot, nets, cs = math.sqrt(0.5), [0.0] * len(LINES), 0.0, []
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    for _ in range(N):
        z = rng.gauss(0, 1)
        corr = lambda s=1: Phi(s * A1 * z + A1 * rng.gauss(0, 1))
        d = {k: tri(corr(), base[k]) for k in ("mc", "em", "delay")}
        d["u"] = tri(corr(-1), base["u"])
        for k in ("om", "p", "c"):
            d[k] = tri(rng.random(), base[k])
        for k in TECH:
            d[k] = tri(rng.random(), a[k])
        dead = rng.random() < pdead
        L, n = plant(a, d, dead, tri(rng.random(), (0.5, 1.0, 1.0001)))
        for j, v in enumerate(L): tot[j] += v
        nets += n
        cs.append(sum(L) / n if n > 0 else math.inf)
    cs.sort()
    return dict(e=sum(tot) / nets, lines=[x / nets for x in tot], p10=cs[N // 10], p90=cs[9 * N // 10], hit=sum(c <= T for c in cs) / N)

# first plant: one plant, no site discount, dearer storage chain
ONE = {"K1": dict(sc=pt(1.0), put=(90, 150, 260), mrv=(1.9, 2.7, 4.4)), "K1E": dict(sc=pt(1.0), put=(90, 150, 260), mrv=(1.9, 2.7, 4.4)), "K2": {}}
RES = {}
for k, a in DES.items():
    a1 = dict(a, **ONE[k])
    zero = lambda d: dict(d, Kc=0, Kr=0, Kx=0, land=0)
    RES[k] = {"mature": dict(floor=point(a, fixed(a, "floor")), works=point(a, fixed(a, "central")), exp=simulate(a, False),
                             free_plant=point(a, zero(fixed(a, "floor")))[0]),
              "first": dict(floor=point(a1, fixed(a1, "floor", True)), works=point(a1, fixed(a1, "central", True)), exp=simulate(a1, True),
                            free_plant=point(a1, zero(fixed(a1, "floor", True)))[0])}

rows = []
def ratio_row(design, mat, floor, works, exp, limit):
    f = lambda x: "" if x == "" else sig(x)
    r = lambda x: "" if x == "" else sig(x / C0)
    m = lambda x: "" if x == "" else ("yes" if x <= T_LOW else "no")
    rows.append(["korea", "Ulsan-Pohang-Gwangyang coast, Korea", "A", "969", "859", "model: STRATOS-type hydroxide plant; no plant cost in Korea",
                 sig(T), design, mat, f(floor), f(works), f(exp), r(floor), r(works), r(exp), m(works), m(exp), limit])
LIM = {"K1": "plant capital; offshore storage and LNG", "K1E": "power price; plant capital", "K2": "plant and sorbent; offshore storage"}
for k, r in RES.items():
    for mat in ("first", "mature"):
        x = r[mat]
        ratio_row(k + ": " + DES[k]["name"], "paper case, " + mat + ((" (learning assumed, doublings not estimated)" if k == "K2" else " (12-14 capacity doublings, 3,500-18,000 plants of 0.5 Mt; gulf_t3)") if mat == "mature" else " plant"),
                  x["floor"][0], x["works"][0], x["exp"]["e"], LIM[k])
# carried from checked siblings (not recomputed here, not Korea-priced)
ratio_row("S: ground steel slag in a station outfall (replication/reconcile_slag)", "paper case, carried (floor column: that note's favorable case; expected: pruned_e20, coarse)", 39, 168, 604, "grinding, crew, small scale; slag already sold")
ratio_row("M: by-product magnesia in a station outfall (ocean_t3, priced for Halifax)", "paper case, carried", 70, 340, 433, "bought alkali")
write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(","), rows)
write("results.csv", ["design", "maturity", "floor_best_price", "floor_with_free_equipment_and_land", "if_it_works", "expected", "p10", "p90", "share_of_draws_at_target"],
      [[k, mat, sig(x["floor"][0]), sig(x["free_plant"]), sig(x["works"][0]), sig(x["exp"]["e"]), sig(x["exp"]["p10"]), sig(x["exp"]["p90"]), sig(x["exp"]["hit"])]
       for k, r in RES.items() for mat, x in r.items()])
write("lines.csv", ["design", "maturity", "case"] + list(LINES),
      [[k, mat, case] + [sig(v) for v in vals] for k, r in RES.items() for mat, x in r.items()
       for case, vals in (("floor", x["floor"][1]), ("if it works", x["works"][1]), ("expected", x["exp"]["lines"]))])

# ---------------------------------------------------------------- 3. cost tree and target tree
def group7(names, vals):
    g = dict(zip(names, vals)); get = lambda *k: sum(g.get(x, 0) for x in k)
    return [get("capital charge", "failed plants' capital", "capital: air contactor", "capital: regeneration", "capital: rest of plant"),
            get("upkeep, labor, tax", "upkeep, tax, insurance", "labor and overhead", "land"), get("natural gas", "gas", "waste heat"),
            get("electricity"), get("sorbent and chemicals", "water", "sorbent and water"), get("transport and storage"), get("monitoring and registry")]
GN = ["capital", "upkeep, labor, land", "gas or heat", "electricity", "sorbent, water", "transport and storage", "monitoring and registry"]
ALLOC = [0.20, 0.08, 0.17, 0.12, 0.05, 0.33, 0.05]     # of the target (A)
assert abs(sum(ALLOC) - 1) < 1e-9
cur = group7(CUR, CURR[1][1]["lines"])
tree = [[GN[i], sig(group7(CUR, BASE["lines"])[i]), sig(cur[i]), sig(ALLOC[i] * T), sig(group7(LINES, RES["K1"]["mature"]["floor"][1])[i]),
         sig(group7(LINES, RES["K1"]["mature"]["works"][1])[i]), sig(group7(LINES, RES["K2"]["mature"]["works"][1])[i])] for i in range(7)]
tree.append(["total (mean cost over mean net t)", sig(BASE["mean"]), sig(CURR[1][1]["mean"]), sig(T), sig(RES["K1"]["mature"]["floor"][0]),
             sig(RES["K1"]["mature"]["works"][0]), sig(RES["K2"]["mature"]["works"][0])])
write("cost_tree.csv", ["line", "C0_common", "C0_with_land", "may_cost_at_3pct", "K1_mature_floor", "K1_mature_if_it_works", "K2_mature_if_it_works"], tree)

# ---------------------------------------------------------------- 4. what moves the result (mature, if it works)
sens = []
for k in DES:
    a, d = DES[k], fixed(DES[k], "central")
    for lab, ch in (("as designed", {}), ("storage 40 per t stored", dict(put=40)), ("storage 220 per t stored", dict(put=220)), ("power 46", dict(p=46)),
                    ("gas free", dict(gas_p=0.0)), ("waste heat free", dict(heat_p=0.0)), ("waste heat at the Ulsan incinerator's steam price, 9.2 per GJ", dict(heat_p=9.2)), ("Korean building factor 0.8", dict(mc=d["mc"] * 0.8)),
                    ("sorbent 20 per t", dict(cons=20))):
        if lab == "sorbent 20 per t" and k != "K2": continue
        if lab.startswith("waste heat") and k != "K2": continue
        if lab == "gas free" and k != "K1": continue
        sens.append([k, lab, sig(point(a, dict(d, **ch))[0])])
# night only: equipment idle; capital-linked lines scale with 1/share of hours, cheaper power (A: 10 h a day at 75)
for k in DES:
    a, d = DES[k], fixed(DES[k], "central")
    day = point(a, d)
    night_cost = sum(v * (24 / 10 if LINES[i] in ("capital charge", "upkeep, labor, tax", "land") else 1) for i, v in enumerate(day[1])) - day[1][5] * (1 - 75 / d["p"])
    sens.append([k, "night only, 10 h a day, power 75", sig(night_cost)])
# ---------------------------------------------------------------- second session: why Korea is dearer than Texas, step by step
TX = [("storage chain", dict(store=(12, 24, 35))), ("winter output and building cost", dict(cf=(1, 1, 1), loc=(1, 1, 1))), ("gas", dict(gas=(1.0, 2.0, 3.5))),
      ("power price and its carbon", dict(power=(45, 60, 80), carbon=(0.02, 0.10, 0.37))), ("water", dict(water=(2, 6, 12)))]
gap, over, prev = [["current cost (median)", "Korea", "", sig(BASE["mid"])]], {}, BASE["mid"]
for lab, ch in TX:
    over.update(ch)
    v = current(over)["mid"]
    gap.append(["current cost (median)", lab + " as in Texas (baseline_t3)", "%.0f" % (v - prev), sig(v)]); prev = v
a, d = DES["K1"], fixed(DES["K1"], "central")
prev = point(a, d)[0]
gap.append(["K1 mature, if it works", "Korea", "", sig(prev)])
for lab, ch in (("storage chain", dict(put=10)), ("gas", dict(gas_p=2.7)), ("winter output", dict(cf=1.0)), ("land", dict(land=0)), ("power, its carbon and water", dict(p=35, c=0.04, wat=0))):
    d.update(ch); v = point(a, d)[0]
    gap.append(["K1 mature, if it works", lab + " as in Texas (gulf_t3)", "%.0f" % (v - prev), sig(v)]); prev = v
write("texas_gap.csv", ["figure", "change, cumulative", "step_usd", "usd_per_net_t"], gap)
HEAT = [["continuous heat for 1 Mt a year nameplate at 90 % use, 10 GJ/t", "%.0f" % (1e6 * 0.9 * 10 / 3.15576e7 * 1000), "MW"],
        ["gross CO2 a year per 100 MW of continuous heat at 10 GJ/t", "%.0f" % (0.1 * 3.15576e7 / 10), "t"],
        ["the same at 7 and 15 GJ/t", "%.0f / %.0f" % (0.1 * 3.15576e7 / 7, 0.1 * 3.15576e7 / 15), "t"],
        ["Ulsan incinerator steam 2023: 406,407 t for KRW 14.3 billion, about 2.7 GJ/t", "%.1f" % (14.3e9 / 406407 / 1421 / 2.7), "$ per GJ"],
        ["that steam over a year", "%.0f" % (406407 * 2.7 / 3.15576e7 * 1000), "MW"],
        ["CO2 K1 must store, kiln CO2 included, at 90 % use and winter loss", "%.1f" % (5 * 0.9 * 0.85 * (1 + 5.25 * 0.056 * 0.95)), "Mt a year"],
        ["capture from all slag landfilled in Korea in 2024 (0.11 Mt) at 0.4 t/t, gross", "%.3f" % (0.11 * 0.4), "Mt a year"]]
write("site_checks.csv", ["quantity", "value", "unit"], HEAT)
write("sensitivity.csv", ["design", "test (mature, if it works)", "usd_per_net_t"], sens)
inputs = [[k, t, sig(a[t][0]), sig(a[t][1]), sig(a[t][2])] for k, a in DES.items() for t in TECH]
inputs += [[nm, t, sig(v[0]), sig(v[1]), sig(v[2])] for nm, s in (("mature", MATURE), ("first", FIRST), ("current cost", H)) for t, v in s.items()]
inputs += [["floor override", t, sig(v), "", ""] for t, v in FLOOR.items()]
write("inputs.csv", ["design_or_case", "input", "low", "mode", "high"], inputs)

# ---------------------------------------------------------------- 5. ledger
cols = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
        "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
        "binding_constraint", "source_keys", "tag"]
INC = "capital, upkeep, labor, land, energy, sorbent, water, compression, transport, storage, monitoring, net factor"
led = []
def row(var, val, best, mt, limit, missing="site, permits, a usable store, engineering design, any operation"):
    led.append(["dac_korea", var, "model", 2025, "", "", sig(val), best, "A", sig(mt), INC, ("PAPER CASE: " if val <= 100 else "") + missing, limit,
                "korea;gulf_t3;baseline_t3;hankyung_donghae", "D,N,A,U"])
for k, r in RES.items():
    for mat, x in r.items():
        best = sig(x["floor"][0])
        mt = 1 if mat == "first" else DES[k]["mt"]
        for var, val in (("expected (E20)", x["exp"]["e"]), ("floor (T3)", x["floor"][0]), ("if it works (T3)", x["works"][0])):
            row("%s, %s plant: %s" % (var, mat, DES[k]["name"]), val, best, mt, LIM[k])
row("current cost (T3): hydroxide model plant, as designed", C0, "859", 0.5, "capital; storage", "any built plant or open store in Korea")
write("ledger.csv", cols, led)

SR = [
 ("tariff_policy", "https://m.korea.kr/news/policyNewsView.do?newsId=148960823", "April 2026 industrial time-of-use change: night +5.1 won, peak -16.9 won; night mainly the lowest band; no price levels", "opened (page tool)"),
 ("tariff_asiae", "https://www.asiae.co.kr/en/article/2026041507351225754", "new time bands from 16 April 2026", "opened (page tool)"),
 ("kepco_avg", "https://en.sedaily.com/opinion/2026/06/23/industrial-power-rates-frozen-for-7th-quarter-raising", "page opened by second session: rates frozen, no average given; 181-186 won/kWh stays a search excerpt (baseline_t3)", "opened; figure not on page (U)"),
 ("nuclear_cost", "https://biz.newdaily.co.kr/site/data/html/2026/03/25/2026032500098.amp.html", "nuclear generation cost 66 won/kWh (2024); LNG 175", "search summary (U)"),
 ("smp", "https://blog.haezoom.com/smprec_202611month/", "wholesale price about 133 won/kWh in November 2026", "search summary (U)"),
 ("hankyung_donghae", "https://www.hankyung.com/article/202610092479i", "Donghae project not past review; platform removal ordered; about 200,000 won per t CO2 for the chain; second session: restoration order from the industry ministry to the state oil company, rights expired in July 2026, reuse exemption passed in September", "opened (page tool)"),
 ("kuki_donghae", "https://www.kukinews.com/article/view/kuk202606080150", "June 2026 press citing a 2025 non-profit report: East Sea and West Sea storage work stopped or its review withdrawn", "opened (page tool), second session"),
 ("motie_donghae", "https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/ac121f4fdd43c93838c17f15fd247f0f", "1.2 Mt/y, KRW 2.95 trillion (read by the korea note)", "sibling read (N)"),
 ("cop31_korea", "https://carbonherald.com/cop31-south-korea-pushes-cross-border-ccus-and-global-onboard-capture/", "memorandums with Malaysia, Indonesia, Australia; no final arrangement", "search summary (U)"),
 ("bcg_shipping", "https://www.bcg.com/publications/2024/maritime-transportation-can-help-carbon-capture-sail-ahead", "capture-to-storage $167-287/t Northeast Asia to Australia; storage leg not separated", "opened (page tool)"),
 ("north_sea_ref", "https://www.tweedekamer.nl/downloads/document?id=2026D35282", "EUR 75/t provisional reference for a liquid transport and storage chain", "search summary (U)"),
 ("kier_dac", "https://www.eurekalert.org/news-releases/1115795", "KIER unit 19 kg CO2 a day; 1,000 t/y aimed at 2035", "search summary (U)"),
 ("ulsan_steam", "https://www.asiae.co.kr/en/article/2024012608305257224", "incinerator steam 406,407 t for KRW 14.3 billion, 2023; 203-400 C", "opened (page tool), second session"),
 ("lng_import", "https://www.argusmedia.com/en/news-and-insights/energy-and-commodity-podcasts/korea-lng-market-insights", "LNG import price $9.60/MMBtu, January 2026; page refused the second session (403)", "search summary (U)"),
 ("climate", "https://weatherandclimate.com/south-korea/ulsan", "no verified normals read; winter derate is judged", "search summary (U)"),
 ("land", "https://www.law.go.kr/LSW/flDownload.do?flSeq=164352917", "no industrial land price found; land price is judged", "not read"),
 ("korea", "../korea/README.md", "slag, ash, cooling water, law", "read (N)"),
 ("reconcile_slag", "../replication/reconcile_slag/README.md", "slag in an outfall $168 central, $39 favorable", "read (N)"),
 ("ocean_t3", "../ocean_t3/README.md", "magnesia in an outfall 70 / 340 / 433 (Halifax)", "read (N)"),
 ("baseline_t3", "../baseline_t3/common_c0.csv", "Korea current cost 859 / 969 / 1,100 and its inputs", "read (N)"),
 ("gulf_t3", "../gulf_t3/README.md", "machine line structure, first and mature distributions, capital", "read (N)"),
 ("buydown_e20", "../buydown_e20/README.md", "$289 after about 11 doublings, about 2,900 plants of 0.5 Mt", "read (N)"),
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [[a, b, c, "2027-01-01", d] for a, b, c, d in SR])

for n_, r in CURR: print("C0", n_, sig(r["low"]), sig(r["mid"]), sig(r["high"]))
for k, r in RES.items():
    for mat, x in r.items():
        print(k, mat, "floor", sig(x["floor"][0]), "free", sig(x["free_plant"]), "works", sig(x["works"][0]), "exp", sig(x["exp"]["e"]), "hit", x["exp"]["hit"])
for t in tree: print(t)
for s in sens: print(s)
