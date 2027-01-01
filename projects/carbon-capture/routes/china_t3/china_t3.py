#!/usr/bin/env python3
"""Air capture where equipment is cheapest to build: Ordos Basin (China) and Gujarat (India).
AI desk model; nothing measured; no expert review. Standard library, deterministic (seed 20261231).
2025 USD per net tonne, capital at 7.5 % a year, no credits or revenue.
Current-cost formulas follow ../baseline_t3 (H, STRATOS copy); design mechanics follow ../gulf_t3.
Tags: S source opened, D derived, A assumed or judged, N sibling note, U search summary only."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N, RATIO = 20261231, 200_000, 0.03
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
CAPF = (1 + IDC) * (0.075 + 0.10 * SFF)

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def sig(x, n=3):
    if x is None or x == "": return ""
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

pt = lambda x: (x, x, x)

# ------------------------------------------------------------ 1. current cost: STRATOS copy as designed
# K $/t-y at US prices (S), loc location factor, u output/nameplate, cf climate factor, om upkeep share,
# staff, wage $, gas $/GJ, power $/MWh, carbon t/MWh, chem, store, mrv, water $/t
H_COMMON = dict(K=(2900, 3600, 4300), u=(0.85, 0.90, 1.00), om=(0.02, 0.03, 0.04), staff=(60, 90, 140),
                carbon=(0.02, 0.10, 0.37), chem=(0, 8, 32), store=(12, 24, 35), mrv=(2.0, 3.5, 7.0), water=(1, 4, 10))
C0SPEC = {
 "permian (check of code against baseline_t3)": dict(H_COMMON, loc=pt(1.0), cf=pt(1.0), wage=(100e3, 130e3, 160e3), gas=(1.0, 2.0, 3.5), power=(45, 60, 80), water=(2, 6, 12)),
 "ordos": dict(H_COMMON, loc=(0.50, 0.65, 0.85), cf=(0.50, 0.65, 0.85), wage=(20e3, 30e3, 45e3), gas=(7, 9, 12), power=(35, 56, 70), carbon=(0.02, 0.15, 0.60), chem=(0, 14, 45), water=(2, 6, 15)),
 "gujarat": dict(H_COMMON, loc=(0.65, 0.80, 1.00), cf=(0.95, 1.0, 1.05), wage=(15e3, 25e3, 40e3), gas=(9, 12, 16), power=(45, 65, 85), carbon=(0.05, 0.20, 0.70), chem=(0, 12, 40), water=(3, 8, 15), store=(15, 30, 60)),
}
C0_LINES = ("capital charge", "upkeep, labor, overhead", "kiln fuel", "electricity", "chemicals and water", "transport and storage", "monitoring and registry")

def c0_plant(d):
    cap = d["K"] * d["loc"]
    g = d["u"] * d["cf"]
    lab = d["staff"] * d["wage"] / 500_000
    net = g * (1 - 0.06 - 0.294 * d["carbon"])
    return [cap * CAPF, d["om"] * cap + 1.25 * lab, g * 5.25 * d["gas"], g * 0.194 * d["power"],
            g * (d["chem"] + d["water"]), g * d["store"], net * d["mrv"]], net

def c0_sim(spec):
    rng = random.Random(SEED)
    tot, nets, cs = [0.0] * len(C0_LINES), 0.0, []
    for _ in range(N):
        d = {k: tri(rng.random(), v) for k, v in spec.items()}
        L, n = c0_plant(d)
        for j, v in enumerate(L): tot[j] += v
        nets += n
        cs.append(sum(L) / n)
    cs.sort()
    return dict(low=cs[N // 10], mid=cs[N // 2], high=cs[9 * N // 10], lines=[x / nets for x in tot])

C0 = {k: c0_sim(v) for k, v in C0SPEC.items()}
ROUTES = os.environ.get("ROUTES", os.path.join(HERE, ".."))
with open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv"), newline="") as f:
    COMMON = {r["situation"]: r for r in csv.DictReader(f)}
SORB_ORDOS = float(COMMON["ordos"]["C0_middle"])
TEXAS = dict(c0=617.0, floor=108.0, works=199.0, exp=236.0, first_floor=224.0, first_works=507.0, first_exp=809.0, c0_note=528.0)   # N gulf_t3, baseline_t3
PLACES = {"ordos": "Ordos Basin, Inner Mongolia", "gujarat": "Gujarat (Cambay / Deccan), India"}
BASE = {k: dict(c0=min(C0[k]["mid"], SORB_ORDOS if k == "ordos" else 1e9), low=C0[k]["low"]) for k in PLACES}
for k in PLACES:
    BASE[k]["T"] = RATIO * BASE[k]["c0"]
    BASE[k]["Tlow"] = RATIO * BASE[k]["low"]

# ------------------------------------------------------------ 2. designs
# Kc, Kr, Kx: installed $/t-y at US prices (mature mode of gulf_t3 PH / GA); loc multiplies all three.
MATURE = dict(mc=(0.748, 1.0, 1.66), om=(0.028, 0.0365, 0.050), em=(0.95, 1.0, 1.2), c=(0.01, 0.04, 0.12), delay=pt(0), ua=(0.80, 0.90, 0.92))
FIRST = dict(mc=(1700 / 1412, 3200 / 1412, 4500 / 1412), om=(0.025, 0.04, 0.055), em=(1.0, 1.3, 2.0), c=(0.02, 0.05, 0.15), delay=(0, 1, 2.5), ua=(0.35, 0.70, 0.90))
SCALE = (0.62, 0.75, 0.90)
HUB, MRVH = (5, 10, 17), (1.0, 2.0, 4.4)
Z = pt(0)
TECH = ("Kc", "Kr", "Kx", "loc", "cf", "el", "fuel", "ef", "fuel_p", "p", "cons", "wat", "put", "mrv", "sc", "leak")
CN = dict(loc=(0.50, 0.65, 0.85), cf=(0.50, 0.65, 0.85), put=HUB, mrv=MRVH, sc=SCALE)
PH = dict(CN, Kc=pt(375), Kr=pt(838), Kx=(90, 153, 199), el=pt(190), fuel=pt(5.25), ef=pt(0.056), fuel_p=(7, 9, 12), p=(35, 56, 70), cons=(0, 8, 25), wat=(2, 5, 12), leak=(0.04, 0.06, 0.10))
DES = {
 "CG": dict(PH, place="ordos", name="5 Mt hydroxide and gas-kiln complex at Chinese prices, shared wells", mt=5, dead1=0.15),
 "CC": dict(PH, place="ordos", name="same with oxygen-fired coal kiln on mine-mouth coal", mt=5, dead1=0.30,
            Kr=pt(922), fuel=(5.5, 6.0, 7.0), ef=pt(0.095), fuel_p=(2.5, 3.4, 5.0), cons=(5, 20, 60), leak=(0.05, 0.08, 0.14)),
 "CE": dict(PH, place="ordos", name="same with electric kiln and heat store on wind and solar", mt=5, dead1=0.30,
            Kx=(70, 115, 150), el=(1400, 1650, 2100), fuel=Z, ef=Z, fuel_p=Z, p=(40, 56, 70), leak=(0.01, 0.02, 0.04)),
 "CF": dict(CN, modules=True, place="ordos", name="factory-made solid-sorbent modules, heat pump, wind and solar all year", mt=1, dead1=0.50,
            loc=(0.36, 0.50, 0.70), cf=(0.95, 1.0, 1.05), sc=pt(1.0), mrv=(1.9, 2.7, 4.4),
            Kc=(330, 600, 1100), Kr=(160, 290, 600), Kx=(90, 153, 199), el=(1100, 1500, 2100), fuel=Z, ef=Z, fuel_p=Z,
            p=(35, 56, 70), cons=(14, 42, 84), wat=Z, leak=(0.02, 0.04, 0.08)),
 "IG": dict(PH, place="gujarat", name="5 Mt hydroxide and gas-kiln complex at Indian prices, basalt or Cambay store", mt=5, dead1=0.30,
            loc=(0.65, 0.80, 1.00), cf=(0.95, 1.0, 1.05), fuel_p=(9, 12, 16), p=(30, 45, 65), wat=(3, 8, 15), put=(8, 15, 40)),
}
DES["CFc"] = dict(DES["CF"], name="the modules run only on curtailed power", p=(0, 10, 20), hours=(0.15, 0.30, 0.45))
DES = {k: DES[k] for k in ("CG", "CC", "CE", "CF", "CFc", "IG")}
LINES = ("capital charge", "failed plants' capital", "upkeep, labor, tax", "kiln fuel", "electricity", "sorbent, chemicals, water", "transport and storage", "monitoring and registry")
LIMIT = {"CG": "plant capital with upkeep; dear gas and cold output", "CC": "plant capital with upkeep; storage of coal CO2",
         "CE": "electricity (1.65 MWh/t); plant capital", "CF": "module capital; electricity and sorbent",
         "CFc": "module capital spread over few hours", "IG": "plant capital with upkeep; imported gas"}

def plant(d, dead=False, spent=1.0):
    K = (d["Kc"] + (d["Kr"] + d["Kx"]) * d["sc"]) * d["loc"]
    capital = CAPF * d["mc"] * (1 + 0.0556 * d["delay"]) * K
    if dead:
        return [0, spent * capital, 0, 0, 0, 0, 0, 0], 0.0
    u, em = d["ua"] * d["cf"] * d.get("hours", 1.0), d["em"]
    mwh = d["el"] * em / 1000
    stored = 1 + d["fuel"] * em * d["ef"] * 0.95
    net = max(u * (1 - d["leak"] * em - mwh * d["c"]), 0.0)
    return [capital, 0, d["om"] * d["mc"] * K, u * d["fuel"] * em * d["fuel_p"], u * mwh * d["p"],
            u * (d["cons"] + d["wat"]), u * d["put"] * stored, net * d["mrv"]], net

def keys(a):
    return TECH + (("hours",) if "hours" in a else ())

def fixed(a, which, single=False):
    i = 0 if which == "floor" else 1
    d = {k: a[k][i] for k in keys(a)}
    d["_modules"] = a.get("modules", False)
    d.update({k: v[i] for k, v in MATURE.items()})
    if which == "floor":
        d["cf"] = a["cf"][2]; d["ua"] = MATURE["ua"][2]
        if "hours" in a: d["hours"] = a["hours"][2]
    if single:
        for k in ("mc", "om", "em", "c"):
            d[k] = FIRST[k][i]
        d["sc"] = 1.0
        d["put"] = a["put"][i] + (3 if which == "floor" else 2)
        d["mrv"] = 1.9 if which == "floor" else 2.7
        if d.get("_modules"):
            for k, v in FIRSTCAP.items():
                d[k] = v[i]
    return d

# a first module plant cannot have a factory's price: today's sorbent plant (baseline_t3) at Chinese building cost
FIRSTCAP = dict(Kc=(2800, 3300, 5500), Kr=pt(0), Kx=pt(0), loc=(0.50, 0.65, 0.85), mc=(0.9, 1.0, 1.4))

def point(d):
    L, n = plant(d)
    return sum(L) / n, [x / n for x in L]

def simulate(a, first):
    rng = random.Random(SEED)
    base = FIRST if first else MATURE
    pdead = a["dead1"] if first else 0.02
    A1, tot, nets, cs = math.sqrt(0.5), [0.0] * len(LINES), 0.0, []
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    T = BASE[a["place"]]["T"]
    tk = keys(a)
    for _ in range(N):
        z = rng.gauss(0, 1)
        corr = lambda s=1: Phi(s * A1 * z + A1 * rng.gauss(0, 1))
        d = {k: tri(corr(), base[k]) for k in ("mc", "em", "delay")}
        d["ua"] = tri(corr(-1), base["ua"])
        for k in ("om", "c"):
            d[k] = tri(rng.random(), base[k])
        for k in tk:
            d[k] = tri(rng.random(), a[k])
        if first:                                   # one plant, no site discount (as gulf_t3)
            d["sc"] = 1.0; d["put"] += 2; d["mrv"] += 0.7
            if a.get("modules"):
                for k in ("Kc", "Kr", "Kx", "loc", "mc"):
                    d[k] = tri(rng.random(), FIRSTCAP[k])
        dead = rng.random() < pdead
        L, n = plant(d, dead, tri(rng.random(), (0.5, 1.0, 1.0001)))
        for j, v in enumerate(L): tot[j] += v
        nets += n
        cs.append(sum(L) / n if n > 0 else math.inf)
    cs.sort()
    return dict(e=sum(tot) / nets, lines=[x / nets for x in tot], p10=cs[N // 10], p90=cs[9 * N // 10], hit=sum(c <= T for c in cs) / N)

RES = {}
for k, a in DES.items():
    fl, fll = point(fixed(a, "floor"))
    wk, wkl = point(fixed(a, "central"))
    free = point(dict(fixed(a, "floor"), Kc=0, Kr=0, Kx=0))[0]
    RES[k] = dict(floor=fl, floor_l=fll, works=wk, works_l=wkl, free=free, nth=simulate(a, False), first=simulate(a, True),
                  f_floor=point(fixed(a, "floor", True))[0], f_works=point(fixed(a, "central", True))[0])

# Floor as CONVENTIONS_T3 part 4 defines it, same recipe as cold_wind_t3 (check, 1 Jan 2027): reversible work 205 kWh/t at the lowest power price,
# lowest storage price, 1 kg of sorbent at $5, equipment at $100 per t/yr (about its material cost, bought at world prices), 2 % upkeep [A]
def physics_floor(a):
    net = 0.95 * 0.97
    return (100 * CAPF + 2 + 0.95 * (0.205 * {"ordos": 35, "gujarat": 30}[a["place"]] + 5 + a["put"][0])) / net + a["mrv"][0]
for k, a in DES.items(): RES[k]["phys"] = physics_floor(a)
# ------------------------------------------------------------ 3. outputs
write("c0.csv", ["place", "plant", "C0_low_p10", "C0_middle", "C0_high_p90", "target_3pct_middle", "target_3pct_low"] + list(C0_LINES),
      [[k, "STRATOS copy, 500,000 t/y", sig(v["low"]), sig(v["mid"]), sig(v["high"]), sig(RATIO * v["mid"]), sig(RATIO * v["low"])] + [sig(x) for x in v["lines"]] for k, v in C0.items()]
      + [["ordos", "solid sorbent, 50,000 t/y (N baseline_t3)", COMMON["ordos"]["C0_low"], COMMON["ordos"]["C0_middle"], COMMON["ordos"]["C0_high"], sig(RATIO * SORB_ORDOS), ""] + [""] * len(C0_LINES)])

def cost_group(line):
    g = dict(zip(LINES, line))
    return [g["capital charge"] + g["failed plants' capital"], g["upkeep, labor, tax"], g["kiln fuel"], g["electricity"],
            g["sorbent, chemicals, water"], g["transport and storage"], g["monitoring and registry"]]
ALLOC = (0.22, 0.09, 0.18, 0.09, 0.0, 0.35, 0.07)      # share of the 3 % budget per line (A, as gulf_t3)
tree = []
for place, des in (("ordos", "CG"), ("gujarat", "IG")):
    r = RES[des]
    for j, l in enumerate(C0_LINES):
        tree.append([place, des, l, sig(C0[place]["lines"][j]), sig(ALLOC[j] * BASE[place]["T"]), sig(cost_group(r["floor_l"])[j]),
                     sig(cost_group(r["works_l"])[j]), sig(cost_group(r["nth"]["lines"])[j]), sig(cost_group(r["first"]["lines"])[j])])
    tree.append([place, des, "total", sig(BASE[place]["c0"]), sig(BASE[place]["T"]), sig(r["floor"]), sig(r["works"]), sig(r["nth"]["e"]), sig(r["first"]["e"])])
write("cost_tree.csv", ["place", "design", "line", "C0_as_designed", "may_cost_at_3pct", "floor", "if_it_works_mature", "expected_mature", "expected_first"], tree)

MAT = "paper case, mature (learning 12-14 doublings, 3,500-18,000 plants, as gulf_t3), if learning succeeds"
rows, res_rows = [], []
for k, a in DES.items():
    r, b = RES[k], BASE[a["place"]]
    m = "paper case, mature: factory price and about 17 doublings (8 % each) below today's sorbent plant, if both succeed" if a.get("modules") else MAT
    for mat, fl, wk, ex in ((m, r["phys"], r["works"], r["nth"]["e"]), ("paper case, first plant", r["phys"], r["f_works"], r["first"]["e"])):
        rows.append([a["place"], PLACES[a["place"]], "A", sig(b["c0"]), sig(b["low"]), "study model: STRATOS copy at local prices; no plant cost at the place",
                     sig(b["T"]), k + ": " + a["name"], mat, sig(fl), sig(wk), sig(ex), sig(fl / b["c0"]), sig(wk / b["c0"]), sig(ex / b["c0"]),
                     "yes" if wk <= b["T"] else "no", "yes" if ex <= b["T"] else "no", LIMIT[k]])
    res_rows.append([k, a["place"], a["name"], sig(r["phys"]), sig(r["phys"] / b["c0"]), sig(r["floor"]), sig(r["works"]), sig(r["nth"]["e"]), sig(r["nth"]["p10"]), sig(r["nth"]["p90"]),
                     sig(r["f_floor"]), sig(r["f_works"]), sig(r["first"]["e"]), sig(r["first"]["p10"]), sig(r["first"]["p90"]),
                     sig(r["free"]), sig(r["nth"]["hit"])])
write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(","), rows)
write("results.csv", ["design", "place", "name", "floor_physics_and_materials", "ratio_floor", "best_ends", "works_mature", "expected_mature", "mature_p10", "mature_p90", "first_floor", "first_works", "first_expected", "first_p10", "first_p90",
                      "floor_with_equipment_free", "share_mature_draws_at_target"], res_rows)

# against Texas, dollars and percent of own C0
cmpr = [["Texas, Ector County (N gulf_t3 PH; C0 617 baseline_t3)", "617", "18.5", sig(TEXAS["floor"]), sig(TEXAS["works"]), sig(TEXAS["exp"]), sig(TEXAS["first_works"]), sig(TEXAS["first_exp"]),
         sig(TEXAS["floor"] / 617), sig(TEXAS["works"] / 617), sig(TEXAS["exp"] / 617), sig(TEXAS["first_works"] / 617), sig(TEXAS["first_exp"] / 617)]]
for k in DES:
    r, b = RES[k], BASE[DES[k]["place"]]
    vals = (r["floor"], r["works"], r["nth"]["e"], r["f_works"], r["first"]["e"])
    cmpr.append([k + " (" + DES[k]["place"] + ")", sig(b["c0"]), sig(b["T"])] + [sig(v) for v in vals] + [sig(v / b["c0"]) for v in vals])
write("compare.csv", ["case", "C0", "target", "best_ends", "works_mature", "expected_mature", "first_works", "first_expected", "r_best_ends", "r_works", "r_expected", "r_first_works", "r_first_expected"], cmpr)

write("lines.csv", ["design", "case"] + list(LINES),
      [[k, case] + [sig(x) for x in v] for k, r in RES.items()
       for case, v in (("floor", r["floor_l"]), ("if it works", r["works_l"]), ("expected mature", r["nth"]["lines"]), ("expected first", r["first"]["lines"]))])

# what 3 % would need, and single changes
budget = []
for k, a in DES.items():
    d = fixed(a, "floor"); T = BASE[a["place"]]["T"]
    zero = dict(d, Kc=0, Kr=0, Kx=0)
    cz = point(zero)[0]; n = plant(d)[1]
    room = (T - cz) * n / (CAPF + 0.0365)
    have = (d["Kc"] + (d["Kr"] + d["Kx"]) * d["sc"]) * d["loc"] * d["mc"]
    budget.append([k, sig(T), sig(cz), sig(max(room, 0)), sig(have)])
write("budget.csv", ["design", "target", "floor_with_zero_capital", "installed_capital_allowed_usd_per_t_y", "installed_capital_in_floor"], budget)

sens = []
cg = fixed(DES["CG"], "central")
for label, ch in (("as stated", {}), ("location factor 1.0 (US building cost)", dict(loc=1.0)), ("location factor 0.36 (electrolyser ratio)", dict(loc=0.36)),
                  ("no winter output loss (cf 1.0)", dict(cf=1.0)), ("gas at Waha $2.7/GJ", dict(fuel_p=2.7)), ("gas at the regulated city gate, $4.6/GJ", dict(fuel_p=4.6)), ("gas at a nearby city tariff, $11.5/GJ", dict(fuel_p=11.5)), ("power free", dict(p=0.0)),
                  ("storage free", dict(put=0.0)), ("capital at a tenth", dict(Kc=37.5, Kr=83.8, Kx=15.3))):
    sens.append(["CG", label, sig(point(dict(cg, **ch))[0])])
for label, spec in (("C0 with no winter output loss", dict(C0SPEC["ordos"], cf=pt(1.0))), ("C0 with US building cost", dict(C0SPEC["ordos"], loc=pt(1.0))),
                    ("C0 with location factor 0.36", dict(C0SPEC["ordos"], loc=pt(0.36)))):
    sens.append(["C0 ordos", label, sig(c0_sim(spec)["mid"])])
for label, ch in (("gas at the regulated city gate, $4.6/GJ", dict(gas=pt(4.6))), ("gas at a nearby city tariff, $11.5/GJ", dict(gas=pt(11.5))), ("gas at Texas $2", dict(gas=pt(2.0))),
                  ("Texas in all but building cost", dict(C0SPEC["permian (check of code against baseline_t3)"], loc=(0.50, 0.65, 0.85))),
                  ("Texas in all but building cost and cold", dict(C0SPEC["permian (check of code against baseline_t3)"], loc=(0.50, 0.65, 0.85), cf=(0.50, 0.65, 0.85)))):
    sens.append(["C0 ordos", label, sig(c0_sim(dict(C0SPEC["ordos"], **ch))["mid"])])
ce = fixed(DES["CE"], "central"); w56 = point(ce)[0]; w0 = point(dict(ce, p=0.0))[0]
for pw in (30, 35, 45):
    sens.append(["CE", "power at $%d/MWh" % pw, sig(point(dict(ce, p=pw))[0])])
sens.append(["CE", "power price at which the electric kiln equals the gas kiln as stated, $/MWh", sig((point(cg)[0] - w0) / (w56 - w0) * 56)])
sens.append(["CF", "power at $30/MWh", sig(point(dict(fixed(DES["CF"], "central"), p=30))[0])])
cfc = fixed(DES["CFc"], "central")
for h in (0.15, 0.30, 0.45, 0.60, 0.90):
    sens.append(["CFc", "hours fraction %.2f, power $10" % h, sig(point(dict(cfc, hours=h))[0])])
write("sensitivity.csv", ["design", "test", "usd_per_net_t"], sens)

write("changes.csv", ["change after a first result", "CG works / expected", "CF works / expected", "reason"], [
    ["first run", "249 / 298", "201 / 261", ""],
    ["CF electricity mode 1.30 -> 1.50 MWh/t", "249 / 298", "213 / 273", "heat pump is poorer in Ordos winter"],
    ["first module plant priced as today's sorbent plant, not at a factory price (was first works 385, first expected 785)", "first %s / %s" % (sig(RES["CG"]["f_works"]), sig(RES["CG"]["first"]["e"])), "first %s / %s" % (sig(RES["CF"]["f_works"]), sig(RES["CF"]["first"]["e"])), "the first version gave a first plant the factory discount"],
    ["design power mode 45 -> 56 $/MWh (documented Ordos green price)", sig(RES["CG"]["works"]) + " / " + sig(RES["CG"]["nth"]["e"]), sig(RES["CF"]["works"]) + " / " + sig(RES["CF"]["nth"]["e"]), "45 was below the one local document"],
])

inputs = [["first module plant", k, v[0], v[1], v[2]] for k, v in FIRSTCAP.items()]
inputs += [["C0 " + p, k, v[0], v[1], v[2]] for p, s in C0SPEC.items() for k, v in s.items()]
inputs += [[k, t, a[t][0], a[t][1], a[t][2]] for k, a in DES.items() for t in keys(a)]
inputs += [[nm, t, sig(v[0]), sig(v[1]), sig(v[2])] for nm, s in (("mature", MATURE), ("first", FIRST)) for t, v in s.items()]
write("inputs.csv", ["design", "input", "low", "mode", "high"], inputs)

# does cheaper building move the ratio, or only the target? same places and designs, one factor changed
loc_rows = []
for lf, what in ((0.36, "electrolyser price ratio"), (0.50, "factory modules, central"), (0.65, "Ordos central"), (0.85, "China high"), (1.00, "US building cost")):
    c = c0_sim(dict(C0SPEC["ordos"], loc=pt(lf)))["mid"]
    use_c = min(c, SORB_ORDOS) if lf == 0.65 else c
    row = [lf, what, sig(use_c), sig(RATIO * use_c)]
    for k in ("CG", "CF"):
        w = point(dict(fixed(DES[k], "central"), loc=lf))[0]
        row += [sig(w), sig(w / use_c)]
    # the same when energy and storage get as cheap as building does (the "fixed" lines scaled by lf / 0.65)
    f = lf / 0.65
    c2 = c0_sim(dict(C0SPEC["ordos"], loc=pt(lf), gas=tuple(x * f for x in (7, 9, 12)), power=tuple(x * f for x in (35, 56, 70)), store=tuple(x * f for x in (12, 24, 35)), chem=tuple(x * f for x in (0, 14, 45)), water=tuple(x * f for x in (2, 6, 15)), wage=tuple(x * f for x in (20e3, 30e3, 45e3))))["mid"]
    g_ = fixed(DES["CG"], "central")
    w2 = point(dict(g_, loc=lf, fuel_p=9 * f, p=56 * f, put=10 * f, cons=8 * f, wat=5 * f))[0]
    row.append(sig(w2 / c2))
    loc_rows.append(row)
write("location.csv", ["building_cost_factor", "meaning", "C0_H_plant", "target", "CG_mature_works", "CG_ratio", "CF_mature_works", "CF_ratio", "CG_ratio_if_all_prices_scale_too"], loc_rows)

# plants before "mature": doublings from a first plant built at the same local prices
mat_rows = []
for what, start, k in (("CG from a STRATOS copy at Ordos prices", 3600 * 0.65, "CG"), ("IG from a STRATOS copy at Indian prices", 3600 * 0.80, "IG"),
                       ("CF from today's sorbent plant (3,300 $/t-y, baseline_t3) at Ordos prices", 3300 * 0.65, "CF")):
    d = fixed(DES[k], "central")
    m = (d["Kc"] + (d["Kr"] + d["Kx"]) * d["sc"]) * d["loc"]
    for lr in (0.05, 0.08, 0.15):
        n = math.log(m / start) / math.log(1 - lr)
        mat_rows.append([what, sig(start), sig(m), lr, sig(n), sig(0.55 * (2 ** n - 1) / 0.5)])
write("maturity.csv", ["case", "start_usd_per_t_y", "mature_usd_per_t_y", "learning_per_doubling", "doublings", "plants_of_500kt"], mat_rows)

# the same question on the whole-cost learning path of routes/buydown_e20 (path.csv), as the other T3 notes use it: first expected -> mature expected
B_COST = (917, 770, 667, 589, 528, 478, 437, 401, 370, 342, 318, 296, 277, 260, 245)
pr = []
for k, r in RES.items():
    t = 917 * r["nth"]["e"] / r["first"]["e"]; n = None
    for i in range(14):
        if B_COST[i] >= t >= B_COST[i + 1]: n = i + (B_COST[i] - t) / (B_COST[i] - B_COST[i + 1])
    pr.append([k, sig(r["first"]["e"]), sig(r["nth"]["e"]), sig(n) if n else "beyond 14", sig(0.55 * (2 ** n - 1) / 0.5) if n else "over 18000"])
write("maturity_path.csv", ["design", "first_expected", "mature_expected", "doublings", "plants_of_500kt"], pr)

# documented per-unit capital, China against elsewhere
fx = 7.1
write("analogues.csv", ["item", "china", "elsewhere", "ratio_china_to_elsewhere", "unit", "tag", "source_key"], [
    ["process plant location factor (China coast against US Gulf, 2016 basis)", "<0.6", "1.0", "<0.6", "index", "S", "ihs_brochure"],
    ["alkaline electrolyser installed, 2025 (factory-made equipment)", "500-1100", "1900-2500", sig(800 / 2200), "$/kW", "U", "iea_ghr2026_summary"],
    ["flue-gas capture, Taizhou planned 455m yuan against Petra Nova about $1bn", sig(455e6 / fx / 500_000) + "-" + sig(455e6 / fx / 130_000), sig(1e9 / 1.4e6), sig(455e6 / fx / 500_000 / (1e9 / 1.4e6)) + "-" + sig(455e6 / fx / 130_000 / (1e9 / 1.4e6)), "$/t-y; scope unclear, not like for like", "U,A", "taizhou_2022;petra_recalled"],
    ["air capture, Ningdong (next to Ordos): 180m yuan, solar included, for 5,000 t/y; about 70 % built; against Orca about $3,700", sig(180e6 / fx / 5000), "3720", sig(180e6 / fx / 5000 / 3720), "$/t-y; one press profile seen in a search summary, page refused", "U", "ningdong_dac"],
    ["regulated city-gate gas, Inner Mongolia, 1.22 yuan/m3 with tax, at 37.5 MJ/m3", sig(1.22 / fx / 0.0375), "", "", "$/GJ", "U", "citygate"],
    ["non-household pipeline gas, Baotou (next to Ordos), 3.049 yuan/m3", sig(3.049 / fx / 0.0375), "", "", "$/GJ", "U", "citygate"],
    ["Ordos 100,000 t/y coal-liquefaction CO2 storage demonstration, 210m yuan", sig(210e6 / fx / 100_000), "", "", "$/t-y, 2010 yuan", "U", "mit_ordos"],
    ["green power, Ordos investment guide 2025 (used as design mode)", sig(0.4 / fx * 1000), "", "", "$/MWh", "S", "ordos_guide"],
    ["thermal coal at mine mouth, Ordos, August 2026, at an assumed 23 GJ/t", sig(546.88 / fx / 23), "", "", "$/GJ", "S,A", "sxcoal"],
    ["LNG ex-plant Inner Mongolia, August 2026, at about 52 GJ/t (a high-price month; design uses 9)", sig(5727.5 / fx / 52), "", "", "$/GJ", "S,A", "sxcoal"],
    ["solar PV installed, 2024", "591", "691 (world average)", sig(591 / 691), "$/kW", "U", "irena_2024_summary"],
])

led = []
cols = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t",
        "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]
INC = "capital, upkeep, fuel, power, sorbent, water, compression, transport, storage, monitoring, net factor"
for k, a in DES.items():
    r = RES[k]
    for var, val in (("expected (E20), mature plant", r["nth"]["e"]), ("expected (E20), first plant", r["first"]["e"]), ("floor (T3)", r["phys"]), ("if it works (T3)", r["works"])):
        led.append(["dac_" + a["place"], var + ": " + a["name"], "model", 2025, "", "", sig(val), sig(r["phys"]), "A", sig(a["mt"]), INC,
                    ("PAPER CASE: " if val <= 100 else "") + "site, permits, engineering design, any operation, any documented plant cost", LIMIT[k],
                    "ihs_brochure;sxcoal;ordos_guide;gulf_t3;passive_e20", "D,N,A"])
for p in PLACES:
    led.append(["dac_" + p, "current cost (T3): STRATOS copy at local prices", "model", 2025, "", "", sig(C0[p]["mid"]), "", "A", "0.5", INC,
                "no plant cost documented at the place", "installed capital", "ihs_brochure;baseline_t3", "D,A"])
write("ledger.csv", cols, led)

for k, v in C0.items(): print("C0", k, sig(v["low"]), sig(v["mid"]), sig(v["high"]))
for r in res_rows: print(r[0], r[3:])
for r in cmpr: print(r)
for r in budget: print(r)
for r in sens: print(r)
for r in tree: print(r)
for r in loc_rows + mat_rows + pr: print(r)
