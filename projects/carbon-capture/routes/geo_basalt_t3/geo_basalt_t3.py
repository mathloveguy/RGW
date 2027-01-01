#!/usr/bin/env python3
"""Cost of air capture at geothermal-with-basalt places (Hellisheidi, Iceland; Olkaria-Naivasha, Kenya)
against a target of 3 % of today's cost. AI desk model; nothing measured. Standard library,
deterministic (seed 20261231). 2025 USD per net tonne, class A storage, capital at 7.5 % a year.
Tags: S source opened 1 Jan 2027, N sibling note, D derived, A assumed, U search excerpt or recalled."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
N, SEED = 200_000, 20261231
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
ANN = (1 + IDC) * (0.075 + 0.10 * SFF)          # yearly charge per $ of installed capital, as machines_e20
LINES = ["capital", "upkeep and labor", "sorbent or solvent", "electricity", "heat", "storage", "monitoring", "water"]

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def sig(x, n=3):
    if x == math.inf: return "no removal"
    if x == 0: return "0"
    d = n - 1 - int(math.floor(math.log10(abs(x)))); v = round(x, d)
    return str(int(v)) if v == int(v) else str(v)

# ---------------------------------------------------------------- 1. current cost, as designed
# (low, mid, high) for each input
ORCA = dict(capex=(10e6, 12.5e6, 15e6), defl=1.19, gross=4000, net=3000)
MAMM = dict(capex=(100e6, 200e6, 300e6), defl=1.07, gross=36000, net=22000)
PLANT_IN = dict(om=(0.03, 0.04, 0.05), kg=(3, 5, 7.5), el=(0.5, 0.575, 0.65), heat=(2.0, 2.25, 2.5),
                pel=(30, 45, 60), pheat=(5, 10, 15), sto=(5, 10, 25), mrv=(3, 6, 12))
KEN = dict(PLANT_IN, pel=(60, 75, 120), sto=(25, 30, 60))
SORB = 27 * 1.24                                  # $/kg in 2025 dollars [N]

def designed(cap_total, gross, net, inp, i):
    """Yearly cost lines per net tonne of a documented or model plant running as designed."""
    return [cap_total * ANN / net, inp["om"][i] * cap_total / net, inp["kg"][i] * SORB * gross / net,
            inp["el"][i] * inp["pel"][i] * gross / net, inp["heat"][i] * inp["pheat"][i] * gross / net,
            inp["sto"][i] * gross / net, inp["mrv"][i], 0.0]

def orca(i): return designed(ORCA["capex"][i] * ORCA["defl"], ORCA["gross"], ORCA["net"], PLANT_IN, i)
def mamm(i): return designed(MAMM["capex"][i] * MAMM["defl"], MAMM["gross"], MAMM["net"], PLANT_IN, i)
def kenya(i): return designed((1500, 3500, 8300)[i] * 36000, 36000 * 0.9, 36000 * 0.75, KEN, i)

base_rows = []
for name, f, basis in (("Orca, Hellisheidi", orca, "built plant: capital and capacity as stated by the operator"),
                       ("Mammoth, Hellisheidi", mamm, "built in part: 12 of 72 units in 2025; full-build design"),
                       ("Kenya first plant, 36,000 t/y", kenya, "study's first-plant model at design output; no plant built")):
    for i, lab in enumerate(("low", "mid", "high")):
        L = f(i)
        base_rows.append([name, lab] + [sig(v) for v in L] + [sig(sum(L)), sig(0.03 * sum(L)), basis])
write("current_cost.csv", ["plant", "case"] + LINES + ["total_usd_per_net_t", "three_percent", "basis"], base_rows)
C0 = {"Iceland": (sum(orca(0)), sum(orca(1)), orca(1)), "Kenya": (sum(kenya(0)), sum(kenya(1)), kenya(1))}

# ---------------------------------------------------------------- 2. as delivered so far
def delivered(cap_total, om, net_y, gross_y, extra_t):
    return (cap_total * (ANN + om) + gross_y * (5 * SORB + 0.575 * 45 + 2.25 * 10) + extra_t * net_y) / net_y
q = 366 / 91
deliv = [
    ["Orca, Dec 2023 to Feb 2024 (verified)", sig(158.55 * q), sig(241.64 * q), sig(delivered(12.5e6 * 1.19, 0.04, 158.55 * q, 241.64 * q, 16)), "S Puro audit 00004-2024"],
    ["Orca, Sep to Oct 2025 (search excerpt)", sig(205 * 6), sig(205 * 6 / 0.66), sig(delivered(12.5e6 * 1.19, 0.04, 205 * 6, 205 * 6 / 0.66, 16)), "U excerpt of a Puro output audit; gross from the 2024 net factor"],
    ["Mammoth, first half 2026, capital 100 million", "1350", "", sig(100e6 * 1.07 * (ANN + 0.04) / 1350), "S operator figure of 675 t; capital and upkeep only"],
    ["Mammoth, first half 2026, capital 300 million", "1350", "", sig(300e6 * 1.07 * (ANN + 0.04) / 1350), "S operator figure of 675 t; capital and upkeep only"],
]
# second session: the same with seven staff counted separately, as baseline_t3 does (upkeep 3 %, loaded pay $115,000, overhead 25 %)
STAFF = 1.25 * 7 * 115e3
for lab, net_y, gross_y in (("Dec 2023 to Feb 2024 (verified)", 158.55 * q, 241.64 * q), ("Sep to Oct 2025 (search excerpt)", 205 * 6, 205 * 6 / 0.66)):
    deliv.append(["Orca, " + lab + ", staff counted separately", sig(net_y), sig(gross_y), sig(delivered(12.5e6 * 1.19, 0.03, net_y, gross_y, 16) + STAFF / net_y), "D on S or U tonnes, staff A (baseline_t3)"])
write("delivered.csv", ["plant_and_period", "net_t_per_year", "gross_t_per_year", "usd_per_net_t", "tag"], deliv)

# ---------------------------------------------------------------- 3. designs (per t/yr of gross nameplate)
D = {
 "G": dict(name="brine-heated wind racks", Kc=(350, 800, 1600), Kr=(150, 300, 600), Kh=(20, 50, 120), Kx=(50, 90, 160),
           el=(200, 350, 600), heat=(2.0, 2.8, 4.2), cons=(10, 38, 120), wt=(0, 0, 0), dead=0.5),
 "L": dict(name="brine-heated amino-acid tower", Kc=(200, 400, 900), Kr=(150, 350, 700), Kh=(20, 50, 120), Kx=(50, 90, 160),
           el=(300, 450, 700), heat=(2.0, 2.8, 4.0), cons=(10, 30, 100), wt=(1, 1, 1), dead=0.4),
}
SITE = {"Iceland": dict(pel=(25, 40, 60), carbon=(0.01, 0.02, 0.04), kc=1.0, kcL=1.3, sto=(8, 15, 30), water=(0.3, 1.5, 5)),
        "Kenya": dict(pel=(60, 75, 120), carbon=(0.03, 0.08, 0.15), kc=1.3, kcL=1.3, sto=(12, 22, 45), water=(5, 15, 50))}
COM = dict(om=(0.028, 0.0365, 0.05), pheat=(2, 6, 12), mrv=(1.9, 2.7, 6.0))
MAT = dict(mc=(0.748, 1.0, 1.66), delay=(0, 0, 0), u=(0.80, 0.90, 0.92), dead=0.02)
FIRST = dict(mc=(1.2, 2.27, 3.19), delay=(0, 1, 2.5), u=(0.2, 0.5, 0.85))
HIGH_GOOD = ("u",)

def plant(d, dead=False, spent=1.0, f0=0.05):
    K = (d["Kc"] + d["Kr"] + d["Kh"] + d["Kx"]) * d["mc"] * (1 + 0.0556 * d["delay"])
    if dead: return [spent * K * ANN, 0, 0, 0, 0, 0, 0, 0], 0.0
    u = d["u"]; mwh = d["el"] / 1000
    net = u * (1 - f0 - mwh * d["carbon"] - d["heat"] * 0.005)
    return [K * ANN, d["om"] * K, u * d["cons"], u * mwh * d["pel"], u * d["heat"] * d["pheat"], u * d["sto"], max(net, 0) * d["mrv"], u * d["water"] * d["wt"]], net

def point(k, site, mat, i):
    """All inputs at their best end (i=0) or their mode (i=1), no failure."""
    a, s = D[k], SITE[site]
    def pick(name, v): return v[1] if i == 1 else (v[2] if name in HIGH_GOOD else v[0])
    d = {n: pick(n, a[n]) for n in ("Kc", "Kr", "Kh", "Kx", "el", "heat", "cons", "wt")}
    d.update({n: pick(n, v) for n, v in COM.items()}); d.update({n: pick(n, s[n]) for n in ("pel", "carbon", "sto", "water")})
    d.update({n: pick(n, mat[n]) for n in ("mc", "delay", "u")}); d["Kc"] *= s["kcL"] if k == "L" else s["kc"]      # kcL: cold air slows the amino-acid solution in Iceland (check, 1 Jan 2027)
    L, net = plant(d); return [v / net for v in L], net

def tri(p, v):
    lo, m, hi = v
    if hi <= lo: return lo
    f = (m - lo) / (hi - lo)
    return lo + math.sqrt(p * (hi - lo) * (m - lo)) if p < f else hi - math.sqrt((1 - p) * (hi - lo) * (hi - m))

NAMES = ("water", "wt", "Kc", "Kr", "Kh", "Kx", "el", "heat", "cons", "om", "pheat", "mrv", "pel", "carbon", "sto", "mc", "delay", "u")
phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
rng = random.Random(SEED); a2 = math.sqrt(0.5); U = []
for _ in range(N):
    z = rng.gauss(0, 1); q_ = {n: rng.random() for n in NAMES}
    for n, sgn in (("Kc", 1), ("Kr", 1), ("mc", 1), ("delay", 1), ("u", -1)):
        q_[n] = phi(a2 * sgn * z + a2 * rng.gauss(0, 1))
    q_["dead"] = rng.random(); q_["spent"] = tri(rng.random(), (0.5, 1.0, 1.0)); U.append(q_)

def sim(k, site, mat, pdead):
    a, s = D[k], SITE[site]
    spec = {n: a[n] for n in ("Kc", "Kr", "Kh", "Kx", "el", "heat", "cons", "wt")}
    spec.update(COM); spec.update({n: s[n] for n in ("pel", "carbon", "sto", "water")}); spec.update({n: mat[n] for n in ("mc", "delay", "u")})
    tot = [0.0] * len(LINES); nets = 0.0; cs = []
    for q_ in U:
        d = {n: tri(q_[n], v) for n, v in spec.items()}; d["Kc"] *= s["kcL"] if k == "L" else s["kc"]
        L, net = plant(d, q_["dead"] < pdead, q_["spent"])
        for j, v in enumerate(L): tot[j] += v
        nets += net; cs.append(sum(L) / net if net > 0 else math.inf)
    cs.sort()
    return dict(e=sum(tot) / nets, lines=[t / nets for t in tot], med=cs[N // 2], p10=cs[N // 10], p90=cs[9 * N // 10],
                below=sum(1 for c in cs if c <= 0.03 * C0[site][1]) / N)

# commodity floor: physics and bought-in materials only, perfect build
def commodity_floor(site):
    K = 20 * 2.5 * 2                     # 20 kg steel and polymer per t/yr at $2.5/kg, fabrication doubles it [A]
    u, net = 0.95, 0.95 * 0.97
    L = [K * ANN, 0.02 * K, u * 1 * 5, u * 0.15 * SITE[site]["pel"][0], 0, u * 2, net * 1.9]
    return [v / net for v in L] + [0.0]

R = {}
for site in SITE:
    for k in D:
        R[site, k] = dict(floor=commodity_floor(site), best=point(k, site, MAT, 0)[0], works=point(k, site, MAT, 1)[0],
                          works1=point(k, site, dict(mc=(1.2, 2.27, 3.19), delay=(0, 0, 0), u=(0.9, 0.9, 0.9)), 1)[0],
                          exp=sim(k, site, MAT, MAT["dead"]), first=sim(k, site, FIRST, D[k]["dead"]))

# ---------------------------------------------------------------- 4. outputs
rows = []
for (site, k), r in R.items():
    low, mid = C0[site][0], C0[site][1]
    for case, L in (("floor, physics and materials", r["floor"]), ("best ends", r["best"]), ("if it works, nth plant", r["works"]), ("if it works, first plant", r["works1"]),
                    ("expected, nth plant", r["exp"]["lines"]), ("expected, first plant", r["first"]["lines"])):
        t = sum(L)
        rows.append([site, k, D[k]["name"], case] + [sig(v) for v in L] + [sig(t), sig(t / mid, 2), sig(t / low, 2), "yes" if t <= 0.03 * mid else "no"])
write("results.csv", ["place", "design", "name", "case"] + LINES + ["usd_per_net_t", "ratio_to_mid_C0", "ratio_to_low_C0", "meets_3pct_of_mid"], rows)

rat = []
for (site, k), r in R.items():
    low, mid = C0[site][0], C0[site][1]
    f = sum(r["floor"])
    place = "Hellisheidi, Iceland" if site == "Iceland" else "Olkaria-Naivasha, Kenya"
    for mat, w, e in (("mature (n in maturity.csv)", sum(r["works"]), r["exp"]["e"]), ("first plant", sum(r["works1"]), r["first"]["e"])):
        rat.append([site + " geothermal with basalt", place, "A", sig(mid), sig(low), "Orca as designed: company-stated capital and capacity, study inputs for the rest" if site == "Iceland" else "first-plant model, as designed",
                    sig(0.03 * mid), k + " " + D[k]["name"], mat, sig(f), sig(w), sig(e),
                    sig(f / mid, 2), sig(w / mid, 2), sig(e / mid, 2), "yes" if w <= 0.03 * mid else "no", "yes" if e <= 0.03 * mid else "no",
                    "equipment capital with its upkeep; sorbent or solvent consumption"])
write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(","), rat)

# learning path of routes/buydown_e20 (path.csv): expected cost, lifetime net Mt, average cost on the way, 0-14 doublings from 0.55 Mt/yr [N]
B_COST = (917, 770, 667, 589, 528, 478, 437, 401, 370, 342, 318, 296, 277, 260, 245)
B_MT = (0, 6.88, 21.9, 53.8, 120, 258, 541, 1120, 2290, 4650, 9440, 19100, 38500, 77600, 156000)
B_AVG = (917, 832, 749, 674, 608, 551, 501, 458, 420, 387, 357, 331, 308, 288, 269)
def learn(first, mature, start=0.1):
    t = 917 * mature / first
    for n in range(14):
        if B_COST[n] >= t >= B_COST[n + 1]:
            g = (B_COST[n] - t) / (B_COST[n] - B_COST[n + 1]); d_ = n + g
            mt = (B_MT[n] + g * (B_MT[n + 1] - B_MT[n])) * start / 0.55; av = (B_AVG[n] + g * (B_AVG[n + 1] - B_AVG[n])) * first / 917
            return [sig(d_), sig(2 ** d_ - 1), sig(mt * av / 1000), sig(mt * (av - mature) / 1000)]
    return ["beyond 14", "over 16000", "", ""]
write("maturity.csv", ["place", "design", "first_plant_expected", "mature_expected", "doublings_from_one_plant", "plants_of_100000_t", "total_spend_usd_bn", "spend_above_mature_cost_usd_bn"],
      [[site, k, sig(R[site, k]["first"]["e"]), sig(R[site, k]["exp"]["e"])] + learn(R[site, k]["first"]["e"], R[site, k]["exp"]["e"]) for (site, k) in R])

stat = [[site, k, m, sig(R[site, k][m]["e"]), sig(R[site, k][m]["p10"]), sig(R[site, k][m]["med"]), sig(R[site, k][m]["p90"]), sig(R[site, k][m]["below"], 2)]
        for (site, k) in R for m in ("exp", "first")]
write("spread.csv", ["place", "design", "maturity", "expected", "p10", "median", "p90", "share_of_draws_at_3pct"], stat)

# cost tree: current, allowed at 3 %, design, and the stop
TGT = dict(zip(LINES, (0.32, 0.12, 0.16, 0.20, 0.04, 0.08, 0.05, 0.03)))   # shares of the target [D on A]
WHY = ("today's engineering; materials alone are far below", "today's engineering: follows capital; labor falls with size",
       "today's engineering: sorbent life and price", "commodity price; physics needs about 50-150 kWh with compression to 25 bar",
       "heat otherwise rejected: only exchanger and pipe", "existing wells and reinjection water; pumping is small", "today's practice: fees and audits", "local water price; evaporation in dry air (liquid design only)")
tree = []
for site, key in (("Iceland", "G"), ("Kenya", "L")):
    k = min(D, key=lambda x: sum(R[site, x]["works"]))
    mid = C0[site][1]
    for j, ln in enumerate(LINES):
        tree.append([site, ln, sig(C0[site][2][j]), sig(0.03 * mid * TGT[ln]), k, sig(R[site, k]["floor"][j]), sig(R[site, k]["works"][j]), WHY[j]])
write("tree.csv", ["place", "line", "current_cost_mid", "allowed_at_3pct", "best_design", "floor", "if_it_works", "what_stops_it"], tree)

# one change at a time, then stacked, on design if-it-works
def stack(site, k):
    L = list(R[site, k]["works"]); out = [["as designed", sig(sum(L)), sig(sum(L) / C0[site][1], 2)]]
    u = D[k]
    t = 0.03 * C0[site][1]
    def tot(x): return [site, k] and sum(x)
    for label, idx, val in (("equipment at $100 installed per t/yr (capital and upkeep)", (0, 1), (100 * ANN / 0.87, 100 * 0.0365 / 0.87)),
                            ("sorbent plus bed $4 a tonne", (2,), (4,)), ("electricity 150 kWh a tonne", (3,), (None,)),
                            ("heat free", (4,), (0,)), ("storage $2 and monitoring $1.9", (5, 6), (2, 1.9)),
                            ("equipment down to $60 installed per t/yr", (0, 1), (60 * ANN / 0.87, 60 * 0.0365 / 0.87))):
        for i_, v in zip(idx, val):
            L[i_] = v if v is not None else L[i_] * 150 / D[k]["el"][1]
        out.append([label, sig(sum(L)), sig(sum(L) / C0[site][1], 2)])
    return out
def tests(site, k):
    base = sum(R[site, k]["works"]); w = R[site, k]["works"]; mid = C0[site][1]
    cases = (("sorbent consumption as dear as in the current-cost plant", base - w[2] + C0[site][2][2]),
             ("heat bought at $30 per MWh", base + 0.9 / 0.87 * 2.8 * 30 - w[4]),
             ("equipment twice the central figure", base + w[0] + w[1]))
    return [[lab, sig(v), sig(v / mid, 2)] for lab, v in cases]
ch = []
for site in SITE:
    k = min(D, key=lambda x: sum(R[site, x]["works"]))
    for r in stack(site, k): ch.append([site, k] + r)
    for r in tests(site, k): ch.append([site, k, "test: " + r[0], r[1], r[2]])
    base = R[site, k]["works"]
    for j, ln in enumerate(LINES):
        ch.append([site, k, "only this line remains: " + ln, sig(base[j]), sig(base[j] / C0[site][1], 2)])
write("changes.csv", ["place", "design", "change_stacked_in_order", "usd_per_net_t", "ratio"], ch)

inp = []
def add(group, name, v, tag): inp.append([group, name] + [sig(x) if x else "0" for x in v] + [tag])
for k in D:
    for n in ("Kc", "Kr", "Kh", "Kx"): add("design " + k, n + " installed $ per t/yr gross", D[k][n], "N passive_e20 (G Kc, Kr); A others")
    add("design " + k, "electricity kWh/t", D[k]["el"], "A"); add("design " + k, "heat MWh/t", D[k]["heat"], "N (7.2 modeled, 15 GJ measured) for G; A for L")
    add("design " + k, "sorbent or solvent $/t", D[k]["cons"], "N passive_e20 for G; A for L")
for s in SITE:
    add(s, "power $/MWh", SITE[s]["pel"], "A; Kenya near a 7 US cent geothermal tariff (U)")
    add(s, "storage $/t stored", SITE[s]["sto"], "A; about $25 a tonne of gas mixture quoted for CarbFix2 (U)")
    add(s, "t CO2 per MWh of power", SITE[s]["carbon"], "A"); add(s, "water $/t CO2, liquid design", SITE[s]["water"], "A: evaporation in dry or humid air")
add("both", "heat $/MWh", COM["pheat"], "A: rejected heat, exchanger pumping only"); add("both", "upkeep share of capital a year", COM["om"], "N")
add("both", "monitoring $/net t", COM["mrv"], "N"); add("mature", "capital multiplier", MAT["mc"], "N"); add("mature", "use of nameplate", MAT["u"], "N")
add("first", "capital multiplier", FIRST["mc"], "N: STRATOS-based"); add("first", "use of nameplate", FIRST["u"], "A: Mammoth-like")
add("first", "chance never runs G, L", (D["G"]["dead"], D["L"]["dead"], D["G"]["dead"]), "A")
add("design L", "contactor capital factor Iceland, Kenya", (1.3, 1.3, 1.3), "check: cold slows uptake (ksar_flux); thin air")
for n, v in PLANT_IN.items(): add("current cost Iceland", n, v, "A except capital and capacity (see README)")
add("current cost Kenya", "installed capital $ per t/yr gross", (1500, 3500, 8300), "N machines_e20 first solid-sorbent plant")
write("inputs.csv", ["group", "input", "low", "mid", "high", "tag"], inp)

HDR = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
led = []
INC = "capture capital, upkeep, sorbent, electricity, heat, water, storage, monitoring"
def lr(variant, cls, usd, low, scale, missing, tag):
    led.append(["geo_basalt_t3", variant, cls, 2025, "", "", sig(usd), sig(low), "A", scale, INC, missing, "equipment capital and sorbent consumption", "puro_orca;machines_e20;passive_e20", tag])
for site in SITE:
    mid, low = C0[site][1], C0[site][0]
    lr("current cost (T3) " + site + ", as designed", "company-stated plant" if site == "Iceland" else "model", mid, low, 0.003 if site == "Iceland" else 0.027,
       "audited cost; measured design energy" if site == "Iceland" else "PAPER CASE: no plant at this scale", "D")
    for k in D:
        r = R[site, k]
        for v, usd, l in (("floor (T3)", sum(r["floor"]), sum(r["floor"])), ("if it works (T3)", sum(r["works"]), sum(r["best"])),
                          ("if it works (T3) first plant", sum(r["works1"]), sum(r["floor"])), ("expected (E20) first plant", r["first"]["e"], r["first"]["p10"]), ("expected (E20) mature", r["exp"]["e"], r["exp"]["p10"])):
            lr(v + " " + site + " " + k, "AI calculation", usd, l, 0.1, "PAPER CASE: no such plant; permits, land, grid connection, demonstration cost", "D")
write("ledger.csv", HDR, led)

src = [
 ("puro_orca", "https://my.puro.earth/website/listing/audit_pdf/100", "Orca Dec 2023-Feb 2024: 241.64 t captured, 241.47 stored, 82.90 project emissions, 158.55 removed; no MWh given", "opened"),
 ("ksar_flux", "https://www.osti.gov/pages/biblio/2474761-sub-ambient-performance-potassium-sarcosinate-direct-air-capture-applications-co2-flux-viscosity-measurements", "1 M potassium sarcosinate: 1.3e-5 to 8.0e-5 mol/m2/s over -5 to 45 C", "abstract opened by the checker"),
 ("waterfall", "https://climeworks.com/uploads/documents/20231129_publication_climeworks-releases-carbon-removal-production-waterfall-1701074164.pdf", "Orca nameplate up to 4,000 t, net capacity up to 3,000 t", "opened"),
 ("heimildin", "https://heimildin.is/FGY3", "Iceland total about 2,400 t; best year about 1,000 t; Mammoth up to 5,000-6,000 kWh/t", "opened"),
 ("kenya_mittr", "https://www.technologyreview.com/2025/12/22/1130153/geothermal-energy-carbon-capture-kenya-climate-solution/", "Kenya pilots; no tonnes, energy or cost reported", "opened"),
 ("hummingbird", "https://carbonherald.com/octavia-carbon-unveils-project-hummingbird-global-souths-first-dac-plant/", "250 t rising to 1,000 t a year planned; no cost", "opened"),
 ("kengen", "https://pangea.stanford.edu/ERE/db/GeoConf/papers/SGW/2026/Nyawir.pdf", "Olkaria plants and wells; all separated brine reinjected", "opened"),
 ("beuttler", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2019.00010/full", "projected 400 kWh electricity and 1,600 kWh heat at 80-120 C (company authors)", "opened"),
 ("orca_cost", "https://www.bloomberglinea.com/2021/09/12/worlds-largest-carbon-sucking-plant-starts-making-tiny-dent-in-emissions/", "$10-15m including site and storage, operator statement, as read by machines_e20", "sibling read"),
 ("mammoth_cost", "https://www.canarymedia.com/articles/carbon-capture/worlds-largest-direct-air-capture-plant-starts-sucking-co2-from-the-sky", "low triple-digit millions, as read by machines_e20", "sibling read"),
 ("mammoth_h1", "https://www.cleanthinking.de/climeworks-mammoth-durchsatz-kosten-2026/", "675 t net in first half 2026, as read by machines_e20", "sibling read"),
 ("mammoth_puro", "https://puro.earth/cdr-credit-suppliers/facilities/mammoth/", "36,000 t capture capacity, about 22,000 t effective at full ramp", "opened"),
 ("puro_2025", "search excerpt (puro.earth output audits)", "Orca 205 CORCs Sep-Oct 2025", "excerpt only"),
 ("puro_links", "https://my.puro.earth/document/download/338/ (and 339, 342, 910, 911) and puro.earth/documents/content/", "later output audits", "could_not_open (404)"),
 ("carbfix2", "https://discovery-pp.ucl.ac.uk/id/eprint/10061583/", "about $25 a tonne of gas mixture seen in a search excerpt only", "could_not_open (403)"),
 ("carbfix_water", "https://en.wikipedia.org/wiki/Carbfix", "about 25 t of water per t CO2", "excerpt only"),
 ("kenya_tariff", "https://www.thinkgeoenergy.com/kenya-seeks-tax-breaks-to-keep-geothermal-power-prices-low/", "geothermal about 7 US cents per kWh", "excerpt only"),
 ("olkaria_brine", "https://orkustofnun.is/gogn/unu-gtp-report/UNU-GTP-2018-10.pdf", "separated brine near 156 C", "excerpt only"),
]
write("sources.csv", ["key", "url", "what_was_read", "status"], src)
facts = [
 ["Orca stated capital, $ million, low / mid / high", "10 / 12.5 / 15", "S operator statement, sibling read"],
 ["Orca nameplate and stated net capacity, t/y", "4000 / 3000", "S operator"],
 ["Mammoth stated capital, $ million, low / mid / high", "100 / 200 / 300", "S 'low triple-digit millions'; the split is A"],
 ["Mammoth capture capacity and full-ramp effective, t/y", "36000 / 22000", "S operator, Puro page"],
 ["Mammoth net removal first half 2026, t", "675", "S operator"],
 ["Orca Dec 2023-Feb 2024 captured / stored / project emissions / removed, t", "241.64 / 241.47 / 82.9 / 158.55", "S Puro audit"],
 ["Orca net removed per captured, that quarter", sig(158.55 / 241.64), "D"],
 ["water to dissolve 100,000 t CO2 a year at 25 t/t, kg/s", sig(100000 * 25 * 1000 / 3.156e7, 2), "D on U"],
 ["isothermal ideal compression 1 to 25 bar, kWh/t", sig(8.314 * 300 * math.log(25) / 0.044009 / 3600, 2), "D"],
 ["design G installed equipment, central mature, $ per t/yr gross", sig(sum(D["G"][n][1] for n in ("Kc", "Kr", "Kh", "Kx"))), "D on N, A"],
 ["design L installed equipment, central mature, $ per t/yr gross", sig(sum(D["L"][n][1] for n in ("Kc", "Kr", "Kh", "Kx"))), "D on A"],
 ["Orca installed capital per t/yr gross, 2025 $, mid", sig(12.5e6 * 1.19 / 4000), "D"],
 ["materials floor equipment, $ per t/yr", "100", "A: 20 kg at $2.5, fabrication doubles"],
 ["check: sarcosinate CO2 flux 1.3e-5 (-5 C) to 8.0e-5 mol/m2/s (45 C); at 5 C, log-interpolated", sig(1.3e-5 * (8 / 1.3) ** (10 / 50)), "D on S (abstract; CO2 pressure not stated there)"],
 ["check: wetted area at 5 C, fresh solution all year, m2 per t/yr", sig(1 / (1.3e-5 * (8 / 1.3) ** (10 / 50) * 0.044009 * 3.156e7 / 1000)), "D"],
 ["check: plastic packing for that area, 0.35 mm sheet wet on both sides, kg per t/yr", sig(0.35e-3 * 1400 / 2 / (1.3e-5 * (8 / 1.3) ** (10 / 50) * 0.044009 * 3.156e7 / 1000) * 1000 / 1000, 2), "D on A"],
 ["check: reversible work, separation at 420 ppm plus compression to 25 bar, kWh/t", sig(8.314 * 298 * (math.log(1 / 420e-6) + 0) / 0.044009 / 3600 + 8.314 * 300 * math.log(25) / 0.044009 / 3600), "D; part of it can come from the brine heat"]]
write("facts.csv", ["quantity", "value", "tag"], facts)
for r in rat: print(r[1], r[7], "C0", r[3], r[4], "F", r[9], r[12], "W", r[10], r[13], "E", r[11], r[14])
for f in ("maturity.csv", "facts.csv", "ratios.csv", "current_cost.csv", "delivered.csv", "results.csv", "changes.csv", "spread.csv", "tree.csv"):
    print("==", f); print(open(os.path.join(HERE, f)).read())
