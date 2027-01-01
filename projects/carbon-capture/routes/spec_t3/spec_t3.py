"""spec_t3: machines designed backwards from 3 % of today's cost. Standard library only.
AI desk work. Tags beside inputs: [S] read, [N] sibling note, [D] derived, [A] judged, [U] excerpt/recalled."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
def sf(x, n=3):
    if x is None: return ""
    if isinstance(x, str): return x
    if x == float("inf"): return "no removal"
    if x == 0: return "0"
    d = n - 1 - math.floor(math.log10(abs(x)))
    v = round(x, d)
    return str(int(v)) if d <= 0 else ("%.*f" % (max(d, 0), v)).rstrip("0").rstrip(".") if d > 0 else str(int(v))
def out(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head)
        for r in rows: w.writerow([sf(c) if isinstance(c, float) else c for c in r])

YR = 3.156e7; MU = 1.8e-5; CO2_AIR = 0.80   # g CO2 per m3 at about 5 C, 420 ppm [D]
# yearly charge on capital: 7.5 % + upkeep (2 % floor, 4 % if it works)
CF, CC = 0.095, 0.115

# ---------- current cost ----------
# Oman [N desert_t3, checked]; Iceland [N geo_basalt_t3]; Quebec: desert_t3's plant (capital 326, upkeep etc 156)
# with Quebec gas (7.5 GJ x $5.5), power, water and a $60 store [N cold_wind_t3; A]
QC = 326 + 156 + 7.5 * 5.5 + 10 + 5 + 60 + 3.5
# check: ratios use the common baseline's Quebec row (Becancour, as designed) [N baseline_t3/common_c0.csv]; QC (602) stays only as the heap operator's build gate
C0 = {"quebec": ("Thetford Mines, Quebec", 1010.0, 616.0, "common baseline: first plant at design, Becancour [baseline_t3/common_c0.csv; cold_wind_t3]"),
      "oman": ("north coast of Oman", 573.0, 304.0, "model: study first hydroxide plant at design [desert_t3, checked]"),
      "iceland": ("Hellisheidi, Iceland", 919.0, 627.0, "Orca as designed [geo_basalt_t3]")}
T = {k: 0.03 * v[1] for k, v in C0.items()}

# ---------- 1 budget ----------
rows = []
for k, (pl, c0, lo, b) in C0.items():
    t = T[k]
    energy, store, fixed = 473 * 0.0129, 4.3, 3.0     # limits_t3 spec lines [N]
    cap = (t * .967 - energy - store - fixed) / .1055     # net factor and yearly charge as limits_t3 [N]
    for nm, sh in (("air contact", .25), ("first sorbent fill", .05), ("regeneration plant", .30), ("compression", .20), ("storage works on site", .05), ("everything else built", .15)):
        rows.append((pl, c0, t, "gas machine", nm, max(cap, 0) * sh, "$ per yearly tonne [A split]", max(cap, 0) * sh * .1055))
    rows.append((pl, c0, t, "gas machine", "WHOLE PLANT", cap, "$ per yearly tonne", cap * .1055))
    rows.append((pl, c0, t, "gas machine", "energy, 473 kWh at $12.9/MWh", "", "", energy))
    rows.append((pl, c0, t, "gas machine", "storage, pipe, registry", "", "", store))
    rows.append((pl, c0, t, "gas machine", "labour, water, sorbent make-up", "", "", fixed))
    for u in (0.1, 0.25, 0.5):
        rows.append((pl, c0, t, "rock used once", "all handling allowed at uptake %.2f t/t" % u, (t - 5) * u, "$ per tonne of rock, after $5 for monitoring and overhead", t - 5))
out("budget.csv", ["place", "C0", "target", "machine", "line", "allowed", "unit", "usd_per_net_t"], rows)

# ---------- 2 screen ----------
# each item: name, qty floor, qty central, unit, price floor, price central, 'K' capital or 'Y' yearly; kWh (floor, central); $/MWh
P = (20, 45)
ARCH = []
def arch(key, name, place, items, kwh, note, p=P): ARCH.append((key, name, place, items, kwh, note, p))
MAG = lambda cyc, conv: 0.916 / (cyc * conv)
arch("S1", "Forced-air heap of looping magnesia, kiln", "oman", [
  ("first magnesia, t", MAG(6, .7), MAG(2, .4), "t", 100, 180, "K"), ("heap ground and air pipe, m2 (2.4 t/m2)", MAG(6, .7)/2.4, MAG(2, .4)/2.4, "m2", 30, 60, "K"),
  ("kiln, CO2-tight", 1, 1, "t/y", 60, 150, "K"), ("compressor", 1, 1, "t/y", 86, 200, "K"), ("heat, GJ", 2.9, 5.0, "GJ", 2, 4, "Y"),
  ("stone moved, t", 3.0, 6.0, "t", 1, 2.5, "Y"), ("stone lost, t", .05, .3, "t", 30, 60, "Y"), ("storage, monitoring, staff", 1, 1, "", 9, 35, "Y")], (250, 600), "kiln and compressor remain")
arch("S2", "New dry heap of brucite tailings (10 % brucite) instead of a wet dam, air blown in", "quebec", [
  ("tailings filtered and stacked, t", 1/.060, 1/.030, "t", 1.5, 4, "Y"), ("air pipe and blower, t of heap", 1/.060, 1/.030, "t", .8, 2, "Y"), ("monitoring, staff", 1, 1, "", 4, 15, "Y")], (150, 600), "tonnes of rock per tonne of CO2")
arch("S3", "Fresh crushed peridotite heap, air blown in, used once", "oman", [
  ("rock quarried, crushed, stacked, t", 1/.10, 1/.03, "t", 3.5, 8, "Y"), ("pad and pipe, t of heap", 1/.10, 1/.03, "t", 2, 5, "Y"), ("monitoring, staff", 1, 1, "", 4, 15, "Y")], (150, 600), "slow rock: little reacts at millimetre size")
arch("S4", "Open alkaline pond, kiln behind it", "oman", [
  ("pond, m2 (30 and 3 kg/m2/y: hydroxide, soda)", 1000/30., 1000/3., "m2", 5.4, 10, "K"), ("regeneration plant", 1, 1, "t/y", 100, 400, "K"), ("compressor", 1, 1, "t/y", 86, 200, "K"),
  ("water, t (2 m/y)", 2000/30., 2000/3., "t", .05, .3, "Y"), ("heat, GJ", 4.5, 6, "GJ", 2, 4, "Y"), ("storage, monitoring, staff", 1, 1, "", 9, 35, "Y")], (150, 350), "pond area and evaporation")
arch("S5", "Acid-base cells on midday sun, base to sea, acid down a well into peridotite", "oman", [
  ("cells, kW (2,190 and 1,750 h/y)", 1300/2190., 2200/1750., "kW", 250, 900, "K"), ("acid wells, brine intake", 1, 1, "t/y", 30, 200, "K"), ("membranes, monitoring, staff", 1, 1, "", 10, 60, "Y")], (1300, 2200), "cell energy and idle cells", (13, 25))
arch("S6", "Glazed sorbent trays cycled by sun and night cold, one cycle a day", "oman", [
  ("sorbent, kg (0.09 and 0.035 kg/kg a day)", 1000/(365*.09), 1000/(365*.035), "kg", 5, 15, "K"), ("sorbent replaced, kg/y", 30/8., 78/2., "kg", 5, 15, "Y"),
  ("glazed vacuum-tight trays, m2", 3, 10, "m2", 20, 80, "K"), ("compressor, day only", 1, 1, "t/y", 120, 300, "K"), ("storage, monitoring, staff", 1, 1, "", 9, 35, "Y")], (170, 400), "one cycle a day makes the sorbent stock large")
arch("S7", "Very small units, factory-made like air conditioners", "oman", [
  ("machine, kg per yearly t", 30, 150, "kg", 5, 10, "K"), ("sorbent replaced, kg/y", 1, 5, "kg", 5, 15, "Y"), ("collecting the gas from many units", 1, 1, "t", 15, 60, "Y"), ("storage, monitoring, service", 1, 1, "", 9, 60, "Y")], (500, 1500), "mass of machine and gathering the gas")
arch("S8", "Borrowed cement or lime kiln in its idle season, slaked lime in outdoor air heaps", "oman", [
  ("oxygen firing and CO2-tight retrofit", 1, 1, "t/y", 60, 150, "K"), ("compressor, part-year", 1, 1, "t/y", 150, 400, "K"), ("heat, GJ", 4.5, 6.5, "GJ", 2, 4, "Y"),
  ("stone moved, t", 3, 6, "t", 1, 2.5, "Y"), ("heap ground, lime stock", 1, 1, "t/y", 15, 120, "K"), ("storage, monitoring, staff", 1, 1, "", 9, 35, "Y")], (250, 500), "heat and a part-year compressor")
WAT = 1e6 / 0.6 / 1.0
arch("S9", "Plain air bubbled into water already going to basalt", "iceland", [("monitoring", 1, 1, "", 3, 10, "Y")], (WAT*0.01, WAT*0.05), "water holds 0.6 g of air's CO2 per m3: 1.7 million m3 a tonne")
arch("S10", "Alkaline groundwater pumped out of peridotite to open pools", "oman", [
  ("wells, m3/d (66 g CO2 per m3)", 1e6/66/365, 1e6/66/365, "m3/d", 5, 50, "K"), ("pools, monitoring", 1, 1, "", 6, 25, "Y")], (1e6/66*.03, 1e6/66*.1), "66 g per m3, and rock refills slowly")
arch("S11", "Freezing CO2 out of polar air", "iceland", [
  ("exchanger, m2", 300, 600, "m2", 5, 20, "K"), ("cold machine, kW", .5, 1.6, "kW", 300, 900, "K"), ("storage, monitoring, staff", 1, 1, "", 9, 35, "Y")], (3740, 11200), "1 % heat leak on 3,130 t of air already takes 3,700 kWh")
arch("S12", "Air blown through stockpiles of crushed concrete", "oman", [
  ("concrete handled extra, t (30 and 12 kg/t, 80 and 40 % additional)", 1/.024, 1/.0048, "t", .5, 1.5, "Y"), ("monitoring, staff", 1, 1, "", 4, 20, "Y")], (100, 300), "most of this uptake is counted already")
# the three chosen designs are also written as quantities, with the release-free ones computed in detail below

def screen(items, kwh, p):
    o = []
    for e in (0, 1):
        K = sum(i[1+e] * i[4+e] for i in items if i[6] == "K"); Y = sum(i[1+e] * i[4+e] for i in items if i[6] == "Y")
        o.append((K, kwh[e], (K * (CF, CC)[e] + Y + kwh[e] * p[e] / 1000) / (0.97, 0.90)[e]))
    return o

# ---------- design A: breathing heap ----------
def heap(k, usd_m, cap_kg_t, take, season, price, charge, life=25., L=40., rho=1.7, rw=.075, eff=.6, fixed=5., dP=None):
    """cost per gross t with paired inlet and outlet holes; returns (cost, capital per yearly t, kWh, dP, t/y per hole, spacing)."""
    best = None
    for p in ([dP] if dP else [50 * 1.12 ** i for i in range(50)]):
        R = 8.0
        for _ in range(40):
            q = 2 * math.pi * k * L * (p / 2) / (MU * math.log(max(R / rw, 3)))      # half the pressure on each of the pair
            u = q * YR * season * CO2_AIR * take / 1e6                                # t CO2/y per inlet hole
            R = math.sqrt(max(u * life / (math.pi * L * rho * cap_kg_t / 1000), .25))
        kwh = (1e6 / (CO2_AIR * take)) * p / eff / 3.6e6
        cap = 2 * (usd_m * (L + 10) + 300) / u + 1500 * kwh / (8766 * season)         # two holes; blowers $1,500/kW
        c = cap * charge + kwh * price / 1000 + fixed
        if best is None or c < best[0]: best = (c, cap, kwh, p, u, R)
    return best
K_BULK = MU * (100e6 / (CO2_AIR * .4) / YR / 1.3e6) / (20 / 50.)    # passive 100 t/y [S], 40 % taken [U], footprint 1.3 km2, 20 Pa over 50 m [A]
K_VENT = MU * .03 / (2 * math.pi * 1.5 * 30)                         # vent of 0.03 m3/s [U], radius 1.5 m, 30 Pa [A]
KC = 3e-10
A_F = heap(1e-9, 40, 27, .95, 1.0, 20, CF, fixed=4.5)
A_C = heap(KC, 120, 14, .6, 8/12., 45, CC, fixed=16)
A_1 = heap(KC, 120, 14, .6 * .84, 8/12., 45, CC * 1.4, fixed=22)
NA = (.99, .97)
# ---------- design B ----------
def rock(mine, haul, kwh, price, media, kcap, sea, land, up, charge, mrv, ovh, net):
    per_rock = mine + haul + kwh * price / 1000 + media + kcap * charge + sea + land
    return ((per_rock / up + mrv) * (1 + ovh)) / net, per_rock, kcap / up, kwh / up
B_in = {"floor": (1.74, .5, 45, 20, 1.0, 12, .5, .2, .87*.65, CF, 1.5, .05, .97),
        "works": (2.5, 2.0, 65, 45, 2.0, 25, 2.0, .5, .87*.40*.70, CC, 8, .12, .87),
        "first": (2.5, 2.0, 65, 45, 2.0, 35, 2.0, .5, .87*.40*.70*.84, CC, 12, .15, .85)}
B = {k: rock(*v) for k, v in B_in.items()}
# ---------- design C ----------
FLUX5 = 2.0e-5 * 44e-3 * YR     # kg/m2/y: 1 M sarcosinate 1.3e-5 to 8e-5 mol/m2/s over -5..45 C [S abstract]; 2e-5 at 5 C [A]
C_items = [("wet net, m2", 1000/(FLUX5*.85*.90*.95), 1000/(FLUX5*.7*.6*.9), "m2", .5, 2, "K"),
  ("basins, pumps, pipe", 1, 1, "t/y", 20, 80, "K"), ("heat exchangers, m2", .09, .13, "m2", 250, 900, "K"),
  ("release vessels, vacuum, controls", 1, 1, "t/y", 30, 200, "K"), ("compressor to 25 bar", 1, 1, "t/y", 45, 110, "K"),
  ("sorbent fill, kg", 10, 20, "kg", 2.5, 4, "K"), ("nets replaced every 8 and 4 years, m2/y", 50/8., 95/4., "m2", .3, 1, "Y"),
  ("solution lost, kg", 1, 4, "kg", 2.5, 4, "Y"), ("rejected heat, MWh", 1.1, 1.5, "MWh", 2, 8, "Y"), ("storage in reinjection water", 1, 1, "", 2.2, 13, "Y"),
  ("monitoring", 1, 1, "", 1.9, 4, "Y"), ("staff", 1, 1, "", 3, 20, "Y")]
C_k = (110, 250); C_p = (35, 50)
cS = screen(C_items, C_k, C_p)
K1, Y1 = cS[1][0], cS[1][2] * .90 - cS[1][0] * CC
C_first = (K1 * 1.4 * CC / .84 + Y1 / .92) / .90

# screening table
rows = []; qrows = []
full = [("A", "Breathing heap: air blown into an existing dry asbestos-residue heap", "quebec", A_F[1], A_F[2], A_F[0]/NA[0], A_C[1], A_C[2], A_C[0]/NA[1], "air permeability of the heap"),
        ("B", "Peridotite ground to 10 micrometres, put in a warm sea", "oman", B["floor"][2], B["floor"][3], B["floor"][0], B["works"][2], B["works"][3], B["works"][0], "CO2 per tonne of rock after secondary minerals"),
        ("C", "Wet nets in the wind, rejected heat, CO2 dissolved in reinjection water", "iceland", cS[0][0], cS[0][1], cS[0][2], cS[1][0], cS[1][1], cS[1][2], "installed equipment price")]
for f in full:
    c0 = C0[f[2]][1]; rows.append(f[:2] + (C0[f[2]][0],) + tuple(float(x) for x in f[3:6]) + (100*f[5]/c0,) + tuple(float(x) for x in f[6:9]) + (100*f[8]/c0, f[9]))
for key, name, pl, items, kwh, note, p in ARCH:
    a, b = screen(items, kwh, p); c0 = C0[pl][1]
    rows.append((key, name, C0[pl][0], float(a[0]), float(a[1]), a[2], 100*a[2]/c0, float(b[0]), float(b[1]), b[2], 100*b[2]/c0, note))
    for i in items: qrows.append((key, i[0], float(i[1]), float(i[2]), i[3], float(i[4]), float(i[5]), "capital" if i[6] == "K" else "yearly", "[D] quantity on [A] or [N] price"))
    qrows.append((key, "electricity", float(kwh[0]), float(kwh[1]), "kWh", float(p[0]), float(p[1]), "yearly, $/MWh", "[D],[A]"))
for i in C_items: qrows.append(("C", i[0], float(i[1]), float(i[2]), i[3], float(i[4]), float(i[5]), "capital" if i[6] == "K" else "yearly", "[D] on [A],[N]"))
qrows.append(("C", "electricity", 110., 250., "kWh", 35., 50., "yearly, $/MWh", "[A]"))
out("architectures.csv", ["id", "architecture", "place", "capital_floor_usd_per_yearly_t", "kwh_floor", "floor_usd_per_net_t", "floor_pct_of_C0", "capital_if_works", "kwh_if_works", "if_works_usd_per_net_t", "if_works_pct_of_C0", "what_decides"], rows)
out("quantities.csv", ["id", "item", "qty_floor", "qty_if_works", "unit", "price_floor", "price_if_works", "kind", "tag"], qrows)
names = "mine_usd_per_t_rock haul grinding_kwh power_usd_per_mwh media_labour mill_capital_usd_per_t_rock_y sea_placement land uptake_t_per_t charge monitoring overhead net_factor".split()
out("rock_inputs.csv", ["input", "floor", "if_it_works", "first_plant"], [(n, float(B_in["floor"][i]), float(B_in["works"][i]), float(B_in["first"][i])) for i, n in enumerate(names)])

# ---------- what A, B, C need for 3 % ----------
def solve(f, target, lo, hi, n=80):      # f falls as x rises
    for _ in range(n):
        m = math.sqrt(lo * hi)
        if f(m) > target: lo = m
        else: hi = m
    return hi if f(hi) <= target * 1.001 else None
dec = []
kF = solve(lambda k: heap(k, 40, 27, .95, 1.0, 20, CF, fixed=4.5)[0]/NA[0], T["quebec"], 1e-11, 1e-6)
kC = solve(lambda k: heap(k, 120, 14, .6, 8/12., 45, CC, fixed=16)[0]/NA[1], T["quebec"], 1e-11, 1e-5)
kM = solve(lambda k: heap(k, 120, 14, .6, 8/12., 45, CC, fixed=4.5)[0]/NA[1], T["quebec"], 1e-11, 1e-5)
dec += [("A", "air permeability, m2", "inferred from passive uptake of the whole heap", "%.1e" % K_BULK), ("A", "", "inferred at a vent", "%.1e" % K_VENT), ("A", "", "used if it works", "%.1e" % KC),
        ("A", "", "needed for 3 %, all else at floor", "%.1e" % kF), ("A", "", "needed for 3 %, all else if-it-works", "%.1e" % kC if kC else "no value reaches it: fixed lines alone are $%s" % sf(16/NA[1])),
        ("A", "", "needed for 3 %, holes and power if-it-works, staff and monitoring at floor", "%.1e" % kM), ("A", "", "missing factor, that / used", sf(kM/KC)),
        ("A", "", "missing factor, that / vent value", sf(kM/K_VENT))]
fB = lambda u, kind: rock(*(B_in[kind][:8] + (u,) + B_in[kind][9:]))[0]
uF = solve(lambda u: fB(u, "floor"), T["oman"], .01, 50); uC = solve(lambda u: fB(u, "works"), T["oman"], .01, 50)
mid = list(B_in["works"]); mid[10] = 1.5; mid[11] = .05
uM = solve(lambda u: rock(*(tuple(mid[:8]) + (u,) + tuple(mid[9:])))[0], T["oman"], .01, 50)
dec += [("B", "t CO2 per t rock", "used at floor", sf(B_in["floor"][8])), ("B", "", "used if it works", sf(B_in["works"][8])), ("B", "", "pure olivine, model, 10 micrometres", "0.87"),
        ("B", "", "needed for 3 %, all else at floor", sf(uF)), ("B", "", "needed for 3 %, all else if-it-works", sf(uC)), ("B", "", "needed for 3 %, handling if-it-works, monitoring and overhead at floor", sf(uM)),
        ("B", "", "missing factor, that / used", sf(uM/B_in["works"][8])), ("B", "handling, $ per t rock", "if it works", sf(B["works"][1])), ("B", "", "floor", sf(B["floor"][1]))]
for u in (.244, .566): dec.append(("B", "handling, $ per t rock", "allowed at 3 %% and %.2f t/t, monitoring and overhead at floor, net factor 0.87" % u, sf((T["oman"]*.87/1.05 - 1.5)*u)))
dec.append(("B", "nickel, kg per t CO2", "if it works, at 2.2 kg per t rock [U, A]", sf(2.2/B_in["works"][8])))
Y0 = cS[0][2] * .97 - cS[0][0] * CF
KF = (T["iceland"] * .97 - Y0) / CF
dec += [("C", "installed plant, $ per yearly t", "floor quantities and prices", sf(cS[0][0])), ("C", "", "if it works", sf(cS[1][0])), ("C", "", "Orca [N]", "3700"),
        ("C", "", "needed for 3 %, yearly lines at floor", sf(KF)), ("C", "", "missing factor, if-it-works / needed", sf(cS[1][0]/KF)), ("C", "yearly lines other than plant, $ per t", "if it works", sf(Y1/.90)), ("C", "", "floor", sf(Y0/.97)),
        ("C", "uptake, kg per m2 wet net a year", "at 5 C before losses", sf(FLUX5))]
out("deciding.csv", ["design", "number", "case", "value"], dec)
# sensitivity
sens = []
for k in (3e-11, 1e-10, K_BULK, 3e-10, 1e-9, K_VENT, 3e-9, 1e-8):
    a = heap(k, 120, 14, .6, 8/12., 45, CC, fixed=16); f = heap(k, 40, 27, .95, 1.0, 20, CF, fixed=4.5)
    sens.append(("A", "permeability %.1e m2" % k, a[0]/NA[1], f[0]/NA[0], a[4], a[3]))
for m in (40, 200): sens.append(("A", "hole $%d per m" % m, heap(KC, m, 14, .6, 8/12., 45, CC, fixed=16)[0]/NA[1], "", "", ""))
for u in (.05, .1, .17, .244, .35, .57, .87): sens.append(("B", "uptake %.2f t/t" % u, fB(u, "works"), fB(u, "floor"), "", ""))
v = list(B_in["works"]); v[2] = 130; sens.append(("B", "grinding 130 kWh/t", rock(*v)[0], "", "", ""))
w = list(B_in["floor"]); w[1] = .5; w[2] = 0; w[4] = 4.67 + 1.13        # Pinto Valley: mining 1.74, milling 4.67, G&A 1.13 [U]
sens.append(("B", "floor, but an operating copper mine's mining, milling and office costs", "", rock(*w)[0], "", ""))
for rate in (.03, .075): sens.append(("B", "tonnes discounted at %s %% over a mean 5-year wait [A]" % sf(100*rate), B["works"][0]*(1+rate)**5, B["floor"][0]*(1+rate)**5, "", ""))
lab = .87 * .40 * .36      # laboratory box model, with / without secondary minerals = 0.21 / 0.58 [S fuhr2022]
sens.append(("B", "secondary-mineral factor 0.36 (laboratory box model) instead of 0.7", fB(lab, "works"), "", "", ""))
sens.append(("B", "secondary-mineral factor 0 (alkalinity fell in the laboratory): no removal", float("inf"), float("inf"), "", ""))
x = list(B_in["floor"]); x[10] = 8; y = list(B_in["works"]); y[10] = 40
sens.append(("B", "monitoring: floor at $8, if-it-works at $40 a tonne", rock(*y)[0], rock(*x)[0], "", ""))
for fct in (.5, 2): sens.append(("C", "all equipment x %s" % fct, (cS[1][0]*fct*CC + Y1)/.90, "", "", ""))
sens.append(("C", "solution lost at 15 kg a tonne", cS[1][2] + 11*4/.90, "", "", ""))
out("sensitivity.csv", ["design", "case", "if_it_works", "floor", "t_per_y_per_inlet_hole", "pressure_Pa"], [(a, b, c if c == "" else float(c), d if d == "" else float(d), e if e == "" else float(e), g if g == "" else float(g)) for a, b, c, d, e, g in sens])

# ---------- expected ----------
rng = random.Random(20261231); N = 200000
tri = lambda a, m, b: rng.triangular(a, b, m)
ln = lambda med, r90: med * math.exp(rng.gauss(0, math.log(r90) / 1.645))
res = {}
def run(name, fn, c0, build_if):
    c = n = 0.; per = []; built = 0
    for _ in range(N):
        cost, net, b = fn(build_if); c += cost; n += net; built += b; per.append(cost/net if net > 0 else float("inf"))
    per.sort(); g = lambda q: per[int(q*(N-1))]
    res[name] = (c/n if n > 0 else float("inf"), g(.1), g(.5), g(.9), built/N, n/N)
# grid for A in log permeability keeps the optimizer fast: cost split into drilling, power, fixed at the optimum
def drawA(gate, fail=True, first=True):
    k = ln(KC, 10); usd = tri(60, 120, 220); take = tri(.2, .6, .95); capk = tri(5, 14, 24); sea = tri(.45, .67, .95); pr = tri(35, 45, 65)
    over = tri(1., 1.3, 2.2) if first else tri(.8, 1., 1.3); fixed = tri(12, 22, 45) if first else tri(8, 16, 30)
    # closed form of heap(): drilling = a/p, power = b p, at spacing R = 9 m
    u1 = 2*math.pi*k*40*.5/(MU*math.log(9/.075))*YR*sea*CO2_AIR*take/1e6
    a = 2*(usd*50+300)/u1*CC*over; b = 1e6/(CO2_AIR*take)/.6/3.6e6*(pr/1000 + 1500*CC*over/(8766*sea)); p = math.sqrt(a/b)
    drill, power = a/p, b*p
    Q = 20000.; pilot = 2e6 * CC if first else 0.
    if fail and rng.random() < .35: return pilot * .5, 0., 0                    # heap owner, asbestos permit
    if drill + power + fixed > gate: return pilot, 0., 0                         # pilot shows permeability
    if fail and rng.random() < .40: return pilot + drill*Q + .25*(power+fixed)*Q, 0., 1   # grains coat over, air short-circuits
    return pilot + (drill+power+fixed)*Q, Q*.97, 1
def drawB(gate, fail=True, first=True, secr=(.2, .7, 1.), refuse=.50):
    oliv = tri(.25, .40, .65); sec = tri(*secr); dis = tri(.5, .9, 1.)
    up = .87*oliv*sec*dis
    over = tri(1., 1.3, 2.2) if first else tri(.8, 1., 1.3)
    hand = tri(1.8, 2.5, 4) + tri(.7, 2, 5) + tri(45, 65, 130)*tri(30, 45, 65)/1000 + tri(1.2, 2, 5) + tri(1, 2, 6) + tri(.2, .5, 2)
    kc = tri(15, 25, 60)*CC*over; rockt = 200000.; ov = tri(1.08, 1.15, 1.3); mrv = tri(5, 12, 40) if first else tri(3, 8, 20)
    pilot = 5e6*CC if first else 0.
    if fail and rng.random() < refuse: return pilot, 0., 0                          # sea-dumping rules, nickel
    if fail and rng.random() < .40: return pilot + rockt*(kc + .2*hand)*ov, 0., 1  # no measurable added alkalinity; stops after 5 of 25 years
    g = rockt*up; return pilot + (rockt*(hand+kc) + mrv*g)*ov, g*tri(.75, .87, .95), 1
def drawC(gate, fail=True, first=True):
    over = tri(1., 1.4, 2.5) if first else tri(.8, 1., 1.5); rate = tri(.4, .8, .95) if first else tri(.75, .92, 1.)
    K = (tri(50, 95, 250)*tri(1, 2, 6) + tri(40, 80, 200) + tri(.09, .13, .3)*tri(500, 900, 1600) + tri(80, 200, 500) + tri(60, 110, 200) + 80)*over
    Y = 95/4.*tri(.5, 1, 3) + tri(1, 4, 20)*4 + tri(1.1, 1.5, 3)*tri(2, 8, 20) + tri(5, 13, 30) + 4 + tri(10, 20, 50) + tri(150, 250, 600)*.05
    Q = 50000.
    if fail and rng.random() < .40: return K*CC*Q, 0., 1
    return (K*CC + Y*rate)*Q, Q*rate*tri(.82, .9, .95), 1
run("A first", lambda g: drawA(g), QC, QC); run("A first, strict gate $150", lambda g: drawA(g), QC, 150)
run("A mature", lambda g: drawA(g, False, False), QC, QC); run("B first", lambda g: drawB(g), 573, 0); run("B mature", lambda g: drawB(g, False, False), 573, 0)
run("C first", lambda g: drawC(g), 919, 0); run("C mature", lambda g: drawC(g, False, False), 919, 0)
# check: run after the others so their draws do not change
run("check: B mature, secondary factor from the laboratory test (0, 0.36, 1)", lambda g: drawB(g, False, False, (0., .36, 1.)), 573, 0)
run("check: B first, secondary factor from the laboratory test (0, 0.36, 1)", lambda g: drawB(g, True, True, (0., .36, 1.)), 573, 0)
run("check: B first, refusal 90 % instead of 50 %", lambda g: drawB(g, refuse=.9), 573, 0)
out("expected.csv", ["case", "expected_usd_per_net_t", "p10", "median", "p90", "share_built", "mean_net_t_per_y"], [(k,) + tuple(float(x) for x in v) for k, v in res.items()])

# ---------- ratios, ledger ----------
D = [("A", "quebec", "breathing heap (air blown into existing chrysotile residue)", A_F[0]/NA[0], A_C[0]/NA[1], A_1[0]/NA[1], "A", "drilled holes: air permeability of the heap", .02),
     ("B", "oman", "peridotite ground to 10 micrometres into a warm sea", B["floor"][0], B["works"][0], B["first"][0], "B", "tonnes of rock handled per tonne of CO2", .05),
     ("C", "iceland", "wet-net amino-acid machine on rejected heat", cS[0][2], cS[1][2], C_first, "C", "installed equipment; staff, solution and storage", .05)]
rr, led, summ = [], [], []
for d, pl, nm, fl, wk, fi, r, lim, mt in D:
    p, c0, lo, basis = C0[pl]; t = T[pl]
    for mat, w, e in (("mature", wk, res[r+" mature"][0]), ("first plant", fi, res[r+" first"][0])):
        rr.append((pl, p, "A", c0, lo, basis, t, nm, mat, float(fl), float(w), float(e), fl/c0, w/c0, e/c0, "yes" if w <= t else "no", "yes" if e <= t else "no", lim))
        summ.append((d, p, c0, t, mat, float(fl), 100*fl/c0, float(w), 100*w/c0, float(e), 100*e/c0, 100*fl/lo, 100*w/lo, 100*e/lo))
    for var, val in (("current cost (T3)", c0), ("floor (T3)", fl), ("if it works (T3): mature", wk), ("if it works (T3): first plant", fi), ("expected (E20): mature", res[r+" mature"][0]), ("expected (E20): first plant", res[r+" first"][0])):
        led.append(("spec (T3), "+nm+", "+p, var, "AI calculation", 2025, "", "", float(val), float(fl) if var[:3] != "cur" else float(lo), "A", mt if var[:3] != "cur" else "", "capital 7.5 %, upkeep, energy, materials, staff, storage, monitoring, net factor", ("PAPER CASE: no site, owner or permit" if val <= 100 else "no site, owner or permit") + "; nothing measured", lim, "sources.csv", "A,D,N,S,U"))
out("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(","), rr)
out("results.csv", ["design", "place", "C0", "target", "maturity", "floor", "floor_pct", "if_it_works", "works_pct", "expected", "expected_pct", "floor_pct_of_low_C0", "works_pct_of_low_C0", "expected_pct_of_low_C0"], summ)
out("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
# cost trees
ct = []
for lab, h, ch, pr, fx, nf in (("floor", A_F, CF, 20, 4.5, NA[0]), ("if it works", A_C, CC, 45, 16, NA[1])):
    ct += [("A", lab, "holes and blowers", h[1]*ch/nf), ("A", lab, "electricity", h[2]*pr/1000/nf), ("A", lab, "staff, monitoring, water, permits", fx/nf), ("A", lab, "(pressure, Pa)", h[3]), ("A", lab, "(t a year per inlet hole)", h[4]), ("A", lab, "(spacing radius, m)", h[5])]
for lab, key in (("floor", "floor"), ("if it works", "works")):
    m, ha, kw, pr, med, kc, sea, la, up, ch, mr, ov, nf = B_in[key]
    for n_, x in (("quarry", m), ("haul", ha), ("grinding power", kw*pr/1000), ("media, labour", med), ("mill capital", kc*ch), ("sea placement, land", sea+la)): ct.append(("B", lab, n_, x/up/nf))
    ct += [("B", lab, "monitoring", mr/nf), ("B", lab, "overhead", B[key][0]*(1 - 1/(1+ov)))]
for e, lab in ((0, "floor"), (1, "if it works")):
    nf = (.97, .90)[e]
    for i in C_items: ct.append(("C", lab, i[0], i[1+e]*i[4+e]*((CF, CC)[e] if i[6] == "K" else 1)/nf))
    ct.append(("C", lab, "electricity", C_k[e]*C_p[e]/1000/nf))
out("cost_tree.csv", ["design", "case", "line", "usd_per_net_t"], [(a, b, c, float(d)) for a, b, c, d in ct])
if __name__ == "__main__":
    for f in ("results.csv", "architectures.csv", "deciding.csv", "expected.csv", "sensitivity.csv", "cost_tree.csv"):
        print("==", f); print(open(os.path.join(HERE, f)).read())
