#!/usr/bin/env python3
"""Air capture in cold, windy places: design against 3 % of current cost (T3).
AI desk model; nothing measured; nobody contacted; no expert review. Standard library, deterministic.
2025 USD per net tonne, capital at 7.5 % a year, no credits or revenue.
Tags: S source read, D derived, A assumed or judged, N sibling note, U search excerpt or page-tool summary only."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
CAPF = (1 + IDC) * (0.075 + 0.10 * SFF)
KILN = 1 + 5.25 * 0.0503                        # t stored per t taken from air when a 5.25 GJ/t gas kiln's CO2 is caught too (check, 1 Jan 2027)
CADUSD = 0.72                                   # [A]

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
def r3(x):
    if x == math.inf: return "no removal"
    if x == 0: return 0
    v = round(x, 2 - int(math.floor(math.log10(abs(x)))))
    return int(v) if v == int(v) else v
def inv(p, v):
    lo, m, hi = v
    if hi <= lo: return lo
    f = (m - lo) / (hi - lo)
    return lo + math.sqrt(p * (hi - lo) * (m - lo)) if p < f else hi - math.sqrt((1 - p) * (hi - lo) * (hi - m))
pt = lambda x: (x, x, x)

# ---------------- places: $/MWh, $/GJ gas, transport+storage $/t stored (compressor capital is in the plant)
PL = {
 "norway":    dict(place="Norway west coast (Oygarden, Mongstad)", p=(30, 50, 70), g=(8, 11, 16), st=(35, 80, 170)),
 "quebec":    dict(place="Quebec (Becancour, north shore)", p=(40, 47, 94), g=(3, 5, 8), st=(25, 60, 150)),
 "alberta":   dict(place="Alberta (Innisfail)", p=(30, 50, 80), g=(1.5, 2.5, 5), st=(12, 24, 45)),
 "patagonia": dict(place="Patagonia (Punta Arenas, Santa Cruz)", p=(30, 45, 75), g=(2, 4, 8), st=(15, 30, 70)),
 "wyoming":   dict(place="Wyoming (southwest)", p=(25, 40, 60), g=(2, 3.5, 6), st=(12, 20, 35)),
}
# Yearly output of a hydroxide contactor against its design, by climate: it slows in the cold and stops when the liquor freezes near -2 C.
# One modeled plant gave 0.28 Mt at the coldest US site (43 N, 110 W, Wyoming), 0.76 on average, 1.07 at best (Brooks 2024, opened by the checker) [A on S].
# Replaces the author's contactor-capital factor of 1.0-2.2. Applies to liquid designs WK and EC and to the baseline plant.
CF = {"norway": (0.65, 0.8, 0.95), "quebec": (0.4, 0.55, 0.75), "alberta": (0.45, 0.6, 0.8), "patagonia": (0.65, 0.8, 0.95), "wyoming": (0.45, 0.6, 0.8)}
LIQ = ("WK", "EC")
CARBON = (0.02, 0.05, 0.15)                     # t/MWh: design choice, contract clean power [A]

# ---------------- designs: installed $ per t/yr of nameplate (mature), kWh/t, GJ/t, $/t
DS = {
 "WF": dict(name="Wind-fed amine frames, electric heat and vacuum", Kc=(350, 800, 1600), Kr=(150, 300, 600), Kx=pt(153), el=(900, 1900, 4000), heat=pt(0), hp=None, cons=(10, 38, 120), works=0.5),
 "WH": dict(name="Wind-fed amine frames on waste heat", Kc=(350, 800, 1600), Kr=(200, 380, 750), Kx=pt(153), el=(250, 450, 800), heat=(4, 7, 12), hp=(0, 1.5, 4), cons=(10, 38, 120), works=0.45),
 "WK": dict(name="Wind-driven hydroxide contactor, gas kiln", Kc=(120, 190, 500), Kr=pt(838), Kx=pt(199), el=pt(118), heat=pt(5.25), hp="gas", cons=(0, 8, 32), works=0.5),
 "EC": dict(name="Wind-fed contactor, membrane cells", Kc=(120, 250, 500), Kr=(500, 900, 1600), Kx=pt(153), el=(1500, 2400, 3200), heat=pt(0), hp=None, cons=(10, 45, 160), works=0.45),
}
WHERE = {"WF": list(PL), "WH": ["norway", "quebec", "alberta"], "WK": list(PL), "EC": list(PL)}
F0 = 0.05

# ---------------- draws
rng = random.Random(SEED)
KEYS = ("mc", "om", "u", "delay", "Kc", "Kr", "el", "heat", "hp", "cons", "p", "st", "c", "mrv", "em", "g", "dead", "spent", "cold")
phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
AA = math.sqrt(0.5)
cols = {k: [] for k in KEYS}
for _ in range(N):
    z = rng.gauss(0, 1)
    for k in KEYS: cols[k].append(rng.random())
    for k in ("mc", "em", "delay", "Kc", "Kr"): cols[k][-1] = phi(AA * z + AA * rng.gauss(0, 1))
    cols["u"][-1] = 1 - phi(AA * z + AA * rng.gauss(0, 1))
cache = {}
def draws(k, tri):
    if (k, tri) not in cache: cache[(k, tri)] = [inv(q, tri) for q in cols[k]]
    return cache[(k, tri)]
SPENT = draws("spent", (0.5, 1.0, 1.0001))

def simulate(K, el, heat, hp, cons, p, st, u, mc, om, em, delay, mrv, dead, f0, gas=False):
    """E20: total cost over total net tonnes. K is a list of capital columns (per t/yr)."""
    D = [draws(k, t) for k, t in (("u", u), ("mc", mc), ("om", om), ("em", em), ("delay", delay), ("el", el), ("heat", heat), ("hp", hp), ("cons", cons), ("p", p), ("st", st), ("c", CARBON), ("mrv", mrv))]
    cost = nets = 0.0
    for i, (uu, m, o, e, dl, ee, h, pr, cs, pw, s, c, mv) in enumerate(zip(*D)):
        cap = K[i]
        if cols["dead"][i] < dead:
            cost += SPENT[i] * cap * m * CAPF * (1 + 0.0556 * dl); continue
        mwh = ee * e / 1000
        net = uu * (1 - f0 * e - (mwh + (0.10 if gas else 0.0)) * c)
        if net <= 0: net = 0.0
        cost += cap * m * (CAPF * (1 + 0.0556 * dl) + o) + uu * (mwh * pw + h * e * pr + cs + s * (KILN if gas else 1.0)) + net * mv
        nets += net
    return cost / nets

def point(K, el, heat, hp, cons, p, st, u, om, mrv, em=1.0, f0=F0, mc=1.0, c=0.02, carbon_gas=False):
    mwh = el * em / 1000
    net = u * (1 - f0 - (mwh + (0.10 if carbon_gas else 0.0)) * c)
    lines = dict(capital=K * mc * CAPF / net, upkeep=K * mc * om / net, electricity=u * mwh * p / net, heat_or_gas=u * heat * em * hp / net,
                 sorbent_chemicals=u * cons / net, transport_storage=u * st * (KILN if carbon_gas else 1.0) / net, monitoring=mrv)
    return sum(lines.values()), lines, net

HEATFREE = (0, 1.5, 4)                          # waste heat carries no gas carbon
MCAP, MOM, MEM, MMRV = (0.75, 1.0, 1.66), (0.028, 0.0365, 0.05), (0.95, 1.0, 1.2), (1.9, 2.7, 4.4)
FCAP, FOM, FEM, FMRV, FDEL = (1.2, 2.27, 3.2), (0.025, 0.04, 0.055), (1, 1.3, 2.0), (2, 3.5, 7), (0, 1, 2.5)
MU, FU = (0.6, 0.78, 0.9), (0.3, 0.6, 0.85)     # share of nameplate; icing and calm cost winter days [A]

# ---------------- current cost C0: first hydroxide plant (machines_e20 inputs), at the place
def c0_model(p, g, st, cf=(1, 1, 1)):
    K = draws("Kc", (1700, 3200, 4500))
    return simulate(K, pt(190), pt(5.25), g, (0, 8, 32), p, st, tuple(a * b for a, b in zip((0.35, 0.70, 0.90), cf)), pt(1.0), FOM, FEM, FDEL, FMRV, 0.15, 0.06, gas=True)
generic = c0_model((35, 67, 90), (3, 3.5, 6), (12, 24, 35))
C0E = {k: c0_model(v["p"], v["g"], v["st"], CF[k]) for k, v in PL.items()}      # expected, failures counted: context only
# Baseline per CONVENTIONS_T3 part 3: the same first plant AS DESIGNED (0.9 of nameplate, no overrun, no failure)
def c0_designed(v, i, cf=1.0):
    return point((1700, 3200, 4500)[i], 190, 5.25, v["g"][i], (0, 8, 32)[i], v["p"][i], v["st"][i], 0.90 * cf, (0.025, 0.04, 0.055)[i], (2, 3.5, 7)[i], f0=0.06, c=(0.02, 0.10, 0.15)[i], carbon_gas=True)
C0M = {k: c0_designed(v, 1, CF[k][1])[0] for k, v in PL.items()}     # designed for this climate
C0L = {k: c0_designed(v, 1)[0] for k, v in PL.items()}               # strict: full nameplate output in spite of the cold
C0X = {k: c0_designed(v, 0)[0] for k, v in PL.items()}               # every input at its low end
# Alberta documented: Deep Sky Alpha, a test centre of several makers
def alpha(capex_cad, t=3000):
    K = capex_cad * CADUSD / t
    return point(K, 1000, 0, 0, 30, 50, 40, 1.0, 0.04, 10, f0=0.08, c=0.05)
A_lo, A_hi, A_p1 = alpha(39.2e6)[0], alpha(50e6)[0], alpha(34.4e6, 1500)[0]
rate_delivered = 2.96 / 23 * 365                # certificates over 18 April - 11 May 2026 (commissioning)
A_deliv = 39.2e6 * CADUSD * (CAPF + 0.04) / rate_delivered
BASE = {k: (C0M[k], C0L[k], "study first-plant model as designed, at this place; no plant with a documented cost") for k in PL}

c0rows = []
for k in PL:
    c0rows.append([k, PL[k]["place"], r3(C0M[k]), r3(0.03 * C0M[k]), r3(C0L[k]), r3(0.03 * C0L[k]), r3(C0X[k]), r3(C0E[k]), BASE[k][2]])
write("c0.csv", ["situation", "place", "current_cost_as_designed", "target", "current_cost_strict_no_cold_loss", "target_on_strict", "all_inputs_low", "first_plant_expected_with_failures", "basis"], c0rows)
write("c0_alberta.csv", ["quantity", "value", "tag"], [
    ["capital CAD, low (provincial listing, U)", 39200000, "U"], ["capital CAD, high (press, U)", 50000000, "U"], ["nameplate t/yr (30,000 t over 10 years, S)", 3000, "S"],
    ["energy kWh/t (partners' target, S)", 1000, "S"], ["as designed, low", r3(A_lo), "D"], ["as designed, high", r3(A_hi), "D"],
    ["phase 1, CAD 34.4m project value for four units and about 1,500 t/yr (page opened by the checker, S)", r3(A_p1), "D on S"],
    ["certificates t per year rate in commissioning", r3(rate_delivered), "D on S(N)"], ["as delivered, capital and upkeep only", r3(A_deliv), "D"],
    ["check: generic first plant rebuilt (machines_e20 gives 916)", r3(generic), "D"]])

# ---------------- physics and materials floor: reversible work at the lowest power price, lowest storage price, equipment at its material cost
def materials_floor(v): return point(100, 205, 0, 0, 5, v["p"][0], v["st"][0], 0.95, 0.02, 1.9, f0=0.03, c=0.0)[0]
# learning path of routes/buydown_e20 (path.csv): expected cost, lifetime net Mt, average cost on the way, at 0-14 doublings from 0.55 Mt/yr [N]
B_COST = (917, 770, 667, 589, 528, 478, 437, 401, 370, 342, 318, 296, 277, 260, 245)
B_MT = (0, 6.88, 21.9, 53.8, 120, 258, 541, 1120, 2290, 4650, 9440, 19100, 38500, 77600, 156000)
B_AVG = (917, 832, 749, 674, 608, 551, 501, 458, 420, 387, 357, 331, 308, 288, 269)
def learn(first, mature):
    """Doublings, 0.5 Mt plants, $bn spent in all and above the mature cost, if the design falls along that path."""
    t = 917 * mature / first
    for n in range(14):
        if B_COST[n] >= t >= B_COST[n + 1]:
            f = (B_COST[n] - t) / (B_COST[n] - B_COST[n + 1]); d = n + f
            mt = B_MT[n] + f * (B_MT[n + 1] - B_MT[n]); av = (B_AVG[n] + f * (B_AVG[n + 1] - B_AVG[n])) * first / 917
            return d, 0.55 * (2 ** d - 1) / 0.5, mt * av / 1000, mt * (av - mature) / 1000
    return None
# ---------------- designs
matur, u9 = [], []
res, ratios, ledger, trees, floors = [], [], [], [], {}
best = {}
for d, a in DS.items():
    for k in WHERE[d]:
        v = PL[k]
        hp = v["g"] if a["hp"] == "gas" else (a["hp"] or pt(0))
        Kc, Kr = draws("Kc", a["Kc"]), draws("Kr", a["Kr"])
        cf = CF[k] if d in LIQ else None
        mu = tuple(x * y for x, y in zip((0.80, 0.90, 0.92), cf)) if cf else MU
        fu = tuple(x * y for x, y in zip((0.35, 0.70, 0.90), cf)) if cf else FU
        K = [x + y + a["Kx"][0] for x, y in zip(Kc, Kr)]
        mature = simulate(K, a["el"], a["heat"], hp, a["cons"], v["p"], v["st"], mu, MCAP, MOM, MEM, pt(0), MMRV, 0.02, F0, gas=a["hp"] == "gas")
        first = simulate(K, a["el"], a["heat"], hp, a["cons"], v["p"], v["st"], fu, FCAP, FOM, FEM, FDEL, FMRV, max(0.15, 1 - a["works"]), F0, gas=a["hp"] == "gas")
        carbon_gas = a["hp"] == "gas"
        works = point(a["Kc"][1] + a["Kr"][1] + a["Kx"][1], a["el"][1], a["heat"][1], hp[1], a["cons"][1], v["p"][1], v["st"][1], mu[1], MOM[1], MMRV[1], c=0.04, carbon_gas=carbon_gas)
        floor = point(a["Kc"][0] + a["Kr"][0] + a["Kx"][0], a["el"][0], a["heat"][0], hp[0], a["cons"][0], v["p"][0], v["st"][0], mu[2], MOM[0], MMRV[0], c=0.01, carbon_gas=carbon_gas, mc=MCAP[0])
        works1 = point((a["Kc"][1] + a["Kr"][1] + a["Kx"][1]), a["el"][1], a["heat"][1], hp[1], a["cons"][1], v["p"][1], v["st"][1], mu[1], FOM[1], FMRV[1], mc=FCAP[1], c=0.04, carbon_gas=carbon_gas)[0]
        at09 = point(a["Kc"][1] + a["Kr"][1] + a["Kx"][1], a["el"][1], a["heat"][1], hp[1], a["cons"][1], v["p"][1], v["st"][1], 0.90, MOM[1], MMRV[1], c=0.04, carbon_gas=carbon_gas)[0]
        mf = materials_floor(v)
        if k not in floors or floor[0] < floors[k][1]: floors[k] = (d, floor[0])
        c0_, c0lo_, basis_ = BASE[k]
        for mat, fw, fe in (("mature (n in maturity.csv)", works[0], mature), ("first plant", works1, first)):
            ratios.append([k, v["place"], "A", r3(c0_), r3(c0lo_), basis_, r3(0.03 * c0_), d + " " + a["name"], mat, r3(mf), r3(fw), r3(fe),
                           r3(mf / c0_), r3(fw / c0_), r3(fe / c0_), "yes" if fw <= 0.03 * c0_ else "no", "yes" if fe <= 0.03 * c0_ else "no",
                           "capital of contactor and regenerator; " + ("electric heat" if d in ("WF", "EC") else "transport and storage")])
        L_ = learn(first, mature)
        matur.append([k, d, r3(first), r3(mature)] + ([r3(x) for x in L_] if L_ else ["beyond 14 doublings", "over 18000", "", ""]))
        res.append([k, d, a["name"], r3(mf), r3(floor[0]), r3(works[0]), r3(at09), r3(works1), r3(mature), r3(first)])
        if k not in best or mature < best[k][1]: best[k] = (d, mature, floor, works, first, works1, mf)
        for nm, src in (("best ends", floor), ("if it works", works)):
            for ln, val in src[1].items(): trees.append([k, d, nm, ln, r3(val)])
write("results.csv", ["situation", "design", "name", "floor_physics_and_materials", "best_ends", "if_it_works_nth", "if_it_works_nth_at_0.9_of_nameplate", "if_it_works_first_plant", "expected_nth", "expected_first_plant"], res)
write("ratios.csv", ["situation", "place", "class", "current_cost_usd_per_net_t", "current_cost_low", "current_cost_basis", "target_usd_per_net_t", "design", "maturity",
                     "floor", "if_it_works", "expected", "ratio_floor", "ratio_works", "ratio_expected", "meets_if_it_works", "meets_expected", "main_limit"], ratios)
write("lines.csv", ["situation", "design", "case", "line", "usd_per_net_t"], trees)
write("best.csv", ["situation", "design", "current_cost", "target", "floor_physics_and_materials", "best_ends", "works_nth", "expected_nth", "works_first", "expected_first",
                   "pct_floor", "pct_best_ends", "pct_works_nth", "pct_expected_nth", "pct_works_first", "pct_expected_first", "pct_floor_on_low_C0", "lowest_best_ends_any_design", "design_of_that"],
      [[k, b[0], r3(BASE[k][0]), r3(0.03 * BASE[k][0])] + [r3(x) for x in (b[6], b[2][0], b[3][0], b[1], b[5], b[4])] + [r3(100 * x / BASE[k][0]) for x in (b[6], b[2][0], b[3][0], b[1], b[5], b[4])]
       + [r3(100 * b[6] / BASE[k][1]), r3(floors[k][1]), floors[k][0]] for k, b in best.items()])
write("maturity.csv", ["situation", "design", "first_plant_expected", "mature_expected", "doublings", "plants_of_0.5_Mt", "total_spend_usd_bn", "spend_above_mature_cost_usd_bn"], matur)

# ---------------- target tree and the list that would reach it (paper requirements, not a design)
tree = []
for k, v in PL.items():
    c0 = BASE[k][0]; T = 0.03 * c0
    st_lo = v["st"][0]
    need_st = min(st_lo, 10.0)
    e_kwh, e_p = 300, v["p"][0]
    energy = e_kwh / 1000 * e_p
    other = 1.9 + 3.0                             # monitoring, sorbent
    left = T - need_st - energy - other
    kmax = max(0.0, left) * 0.92 * (1 - F0 - 0.003) / (CAPF * 1.0 + 0.02)
    got = point(100, e_kwh, 0, 0, 3, e_p, need_st, 0.92, 0.02, 1.9, c=0.01)[0]
    for line, base_c0, allowed, floorv in (("transport and storage", None, need_st, st_lo), ("energy (300 kWh at lowest price)", None, energy, energy),
                                            ("monitoring and sorbent", None, other, ""), ("capital and upkeep", None, left, "")):
        tree.append([k, r3(T), line, r3(allowed), r3(floorv) if floorv != "" else ""])
    tree.append([k, r3(T), "most installed capital, $ per yearly tonne", r3(kmax), ""])
    tree.append([k, r3(T), "cost with all required changes (100 $ per yearly tonne, 300 kWh, 10 $ storage, 3 $ sorbent)", r3(got), ""])
# the shortest list: every line held to a level no examined equipment or price reaches today
need = []
for k, v in PL.items():
    T = 0.03 * BASE[k][0]
    old = point(40, 250, 0, 0, 2, v["p"][0], 8, 0.92, 0.02, 1.9, c=0.01)[0]
    new = point(20, 220, 0, 0, 1, v["p"][0], 4, 0.92, 0.02, 1.9, c=0.01)[0]
    need.append([k, r3(T), r3(old), "yes" if old <= T else "no", r3(new), "yes" if new <= T else "no", r3(point(20, 220, 0, 0, 1, v["p"][0], v["st"][0], 0.92, 0.02, 1.9, c=0.01)[0])])
write("required.csv", ["situation", "target", "capital40_250kWh_storage8_sorbent2", "meets", "capital20_220kWh_storage4_sorbent1", "meets_", "second_list_but_lowest_storage_price"], need)
write("target_tree.csv", ["situation", "target", "line", "allowed_at_3pct", "lowest_input_assumed_today"], tree)

# ---------------- wind: how much frontage
R, T_, Y0, SEC = 8.314462, 268.15, 420e-6, 3.15576e7
conc = Y0 * 101325 / (R * T_) * 44.0095e-6       # t CO2 per m3 at -5 C
wind = []
for sp in (5, 7, 10):
    for f in (0.2, 0.4):
        face = 1 / (conc * f * sp * SEC)
        wind.append([sp, f, r3(face), r3(face * 2), r3(face * 2 * 100), r3(face * 2 * 500)])
write("wind.csv", ["wind_m_per_s", "share_captured", "face_m2_per_t_yr", "face_with_spacing_and_direction_factor_2", "structure_usd_per_t_yr_at_100_per_m2", "at_500_per_m2"], wind)

# Check: air does not pass a packing at the free wind speed. Wind head 0.5 rho V2 against the packing's loss (7.4 v^2.14 Pa/m, 210 m2/m3, 1.3 mm/s; Keith 2018 [U, recalled])
thru = []
for sp in (5, 7, 10):
    for depth in (1.5, 3, 7):
        vel = (0.5 * 1.3 * sp ** 2 / (7.4 * depth)) ** (1 / 2.14)
        cap_ = 1 - math.exp(-1.3e-3 * 210 * depth / vel); face = 1 / (conc * cap_ * vel * SEC)
        thru.append([sp, depth, r3(vel), r3(cap_), r3(face), r3(2 * face), r3(face * depth * 210)])
write("wind_through.csv", ["wind_m_per_s", "packing_depth_m", "speed_inside_m_per_s", "share_captured", "face_m2_per_t_yr", "face_with_factor_2", "wet_area_m2_per_t_yr"], thru)

# ---------------- variants on the best design of each place
var = []
for k, v in PL.items():
    a = DS[best[k][0]]
    hp = v["g"] if a["hp"] == "gas" else (a["hp"] or pt(0))
    base = dict(K=a["Kc"][1] + a["Kr"][1] + a["Kx"][1], el=a["el"][1], heat=a["heat"][1], hp=hp[1], cons=a["cons"][1], p=v["p"][1], st=v["st"][1], u=(0.9 * CF[k][1] if best[k][0] in LIQ else MU[1]), om=MOM[1], mrv=MMRV[1], c=0.04, carbon_gas=a["hp"] == "gas")
    for nm, ch in (("central", {}), ("free power and heat", dict(p=0, hp=0)), ("free transport and storage", dict(st=0)), ("free contactor and regenerator", dict(K=a["Kx"][1])), ("all three free", dict(p=0, hp=0, st=0, K=a["Kx"][1]))):
        x = dict(base); x.update(ch); var.append([k, best[k][0], nm, r3(point(**x)[0])])
write("free_parts.csv", ["situation", "design", "case", "usd_per_net_t"], var)

sea = []
for k, v in PL.items():
    def wk(u, st): return point(190 + 838 + 199, 118, 5.25, v["g"][1], 8, v["p"][1], st, u, MOM[1], 2.7, c=0.04, carbon_gas=True)[0]
    sea.append([k, r3(wk(0.9 * CF[k][1], v["st"][1])), r3(wk(0.9, v["st"][1])), r3(wk(0.9 * CF[k][0], v["st"][1])), r3(wk(0.9 * CF[k][1], 150))])
write("season_and_ship.csv", ["situation", "WK_if_it_works_in_this_climate", "no_cold_loss", "cold_loss_at_worst_end", "ship_route_at_150_per_t_stored"], sea)
c0l = []
for k, v in PL.items():
    tot, ln, _ = c0_designed(v, 1, CF[k][1])
    for n_, val in ln.items(): c0l.append([k, n_, r3(val), r3(val / tot), r3(0.03 * val)])
    c0l.append([k, "total, as designed", r3(tot), 1, r3(0.03 * tot)])
write("c0_tree_by_place.csv", ["situation", "line", "usd_per_net_t", "share", "line_if_cut_97pct"], c0l)
S = [
 ["deep_sky_alpha", "https://www.deepskyclimate.com/alpha", "30,000 t over 10 years; up to 10 units; 1,000 kWh/t partner target; trucked CO2", "opened (page tool)"],
 ["deep_sky_loan", "https://www.bnnbloomberg.ca/business/company-news/2026/12/09/carbon-removal-firm-deep-sky-receives-national-bank-green-loan/", "loan only; no cost", "opened (page tool)"],
 ["deep_sky_phase1", "https://www.eralberta.ca/?p=28413", "project value CAD 34,400,000; four units; about 1,500 t/yr expected", "opened by the checker (page tool)"],
 ["deep_sky_cost", "https://www.eralberta.ca/?p=28413", "CAD 39.2m listing and CAD 50m press figure seen in search summaries only", "search excerpt (U)"],
 ["deep_sky_certs", "https://registry.isometric.com/issuance/iss_1KW8ZDHGB1S0HPKN", "2.96 certificates 18 April-11 May 2026, as read by machines_e20", "sibling note (N)"],
 ["nl_annual", "https://norlights.com/wp-content/uploads/2026/04/Northern-Lights-Annual-Report-2025.pdf", "ship, terminal, 110 km pipe, injection from August 2025; no tariff", "opened"],
 ["ns_price", "https://table.media/en/climate/news-en/ccs-transportation-and-storage-likely-to-be-even-more-expensive-than-expected", "EUR 100-150 transport and storage forecast", "search excerpt (U)"],
 ["nl_parts", "https://cleantechnica.com/2025/04/12/beneath-the-fjord-inside-northern-lights-carbon-storage-core/", "storage EUR 22-27 and shipping about EUR 30 estimate", "search excerpt (U)"],
 ["ssb", "https://www.ssb.no/en/energi-og-industri/energi/statistikk/elektrisitetspriser", "energy-intensive industry 46.3 ore/kWh, Q3 2026, excluding taxes", "opened (page tool)"],
 ["hq_rate", "https://hydroquebec.com/business/customer-space/rates/rate-l-industrial-rate-large-power-customers.html", "redirected to a restricted page; Quebec power price is assumed", "could_not_open"],
 ["hq_release", "https://www.regjeringen.no/en/aktuelt/longship-goes-into-operation-a-global-breakthrough-for-carbon-capture-and-storage/id3109272", "Longship release: HTTP 403, not read", "could_not_open"],
 ["ab_pool", "https://www.albertamsa.ca/assets/Documents/Wholesale-Market-Report-Q4-2025.pdf", "2025 average pool price CAD 43.68/MWh", "search excerpt (U)"],
 ["bison", "https://www.eenews.net/articles/project-bison-fails-whats-next-for-the-carbon-removal-megaproject", "Wyoming Project Bison dropped for lack of carbon-free power", "search excerpt (U)"],
 ["haru_oni", "https://industrydecarbonization.com/news/hype-and-e-fuels-the-haru-oni-pilot-plant.html", "Patagonia DAC unit announced, reported not built", "search excerpt (U)"],
 ["norway_planned", "https://www.gasworld.com/story/sirona-launches-10000-tonnes-per-annum-dac-plant-in-norway/2250841.article/", "Norway projects are planned; no built cost found", "search excerpt (U)"],
 ["encore", "https://assets.publishing.service.gov.uk/media/695cf2d4f41883f4e50ed996/Equinor_ENCORE_GGR_Phase_2_Report_for_publication.pdf", "Equinor demonstrator in England, 180 t/y; below GBP 200 is a claim; not used", "opened"],
 ["brooks", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1394728/pdf", "1 Mt solvent plant: 1.07 Mt/yr best US site, 0.76 mean, 0.28 coldest (43.15 N, 109.55 W); liquor freezes near -2 C and contactors stop", "opened by the checker (page tool)"],
 ["cold_amine", "https://pubs.rsc.org/en/content/articlehtml/2024/ta/d3ta07909k", "amine sorbent uptake 1.88 mmol/g at 0 C, 1.40 at -20 C", "search excerpt (U)"],
 ["machines_e20", "../machines_e20/README.md", "first-plant inputs and check value 916", "sibling note (N)"],
 ["passive_e20", "../passive_e20/README.md", "design capital, energy, sorbent ranges", "sibling note (N)"],
]
write("sources.csv", ["key", "url", "what_was_read", "status", "date_opened"], [x + ["2027-01-01"] for x in S])
for k, b in best.items():
    d = b[0]
    for variant, cost, note in (("current cost (T3)", BASE[k][0], ""), ("floor (T3)", b[6], ""), ("if it works (T3)", b[3][0], " nth plant"), ("if it works (T3)", b[5], " first plant"), ("expected (E20)", b[1], " nth plant"), ("expected (E20)", b[4], " first plant")):
        miss = "permits; site data; cold-weather operation"
        if not variant.startswith("current"): miss = "PAPER CASE: " + miss
        ledger.append([f"cold_wind_t3 {k} {d}", variant + note, "AI desk model", 2025, "", "", r3(cost), r3(b[6]), "A", "0.1-1",
                       "capture; compression; transport; storage; monitoring; upkeep", miss, "contactor and regenerator capital; energy; storage route", "see sources.csv", "D on A"])
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
                     "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"], ledger)
def tri(t): return "/".join(str(x) for x in t)
inp = [[k, "power $/MWh", tri(v["p"])] for k, v in PL.items()] + [[k, "gas $/GJ", tri(v["g"])] for k, v in PL.items()] + [[k, "transport and storage $/t stored", tri(v["st"])] for k, v in PL.items()]
inp += [[d, q, tri(a[q])] for d, a in DS.items() for q in ("Kc", "Kr", "Kx", "el", "heat", "cons")]
inp += [["WH", "waste heat $/GJ", tri(HEATFREE)], ["all", "clean power t CO2/MWh", tri(CARBON)], ["nth", "share of nameplate", tri(MU)], ["first", "share of nameplate", tri(FU)],
        ["first", "capital overrun multiplier", tri(FCAP)], ["nth", "capital multiplier", tri(MCAP)]] + [[d, "chance core step works", a["works"]] for d, a in DS.items()]
inp += [[k, "liquid contactor yearly output against design, cold climate", tri(CF[k])] for k in PL]
write("changes.csv", ["change", "why", "best design if_it_works/expected before: norway;quebec;alberta;patagonia;wyoming"], [
    ["kiln gas no longer counted as emitted in the net factor (oxy-fired kiln, as in sibling notes)", "error in first run; generic rebuild gave 1610 against 916", "C0 1870;1740;1590;1640;1590"],
    ["cold penalty on the hydroxide contactor", "no winter effect had been priced for the winning design", "364/454;309/400;257/331;271/352;257/329"],
    ["independent check: current cost is the first plant as designed, not with failures; Alberta on the model, not the test site", "CONVENTIONS_T3 part 3", "C0 1010;943;1480;889;861"],
    ["independent check: cold cuts the yearly output of every liquid plant, baseline included, in place of a contactor-capital factor", "the liquor freezes near -2 C (Brooks 2024)", "design figures as in the previous rows"],
    ["independent check: storage also charged on the kiln's own CO2 (1.26 t stored per t from air), in C0 and design", "its compressor was already sized for it", "369/467;322/432;268/359;278/367;267/350"]])
write("inputs.csv", ["where", "input", "low/likely/high or value"], inp)
for f in ("c0.csv", "best.csv", "results.csv", "free_parts.csv", "target_tree.csv", "wind_through.csv", "c0_alberta.csv", "required.csv", "maturity.csv", "c0_tree_by_place.csv", "season_and_ship.csv", "lines.csv"):
    print("==", f); print(open(os.path.join(HERE, f)).read())
