#!/usr/bin/env python3
"""Air-capture architectures from first principles, E20 rules. AI desk model; nothing measured by us; no expert review.
Standard library, deterministic (seed 20261231), no network. Writes every CSV in this folder except sources.csv.
2025 USD per net tonne of CO2, capital at 7.5 % a year, no credits or revenue.
Tags: S source opened, D derived, A assumed or judged, N sibling note, U unverified (search excerpt or recalled)."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
CAPF = (1 + IDC) * (0.075 + 0.10 * SFF)      # yearly charge per $ of installed capital, as in machines_e20 / buydown_e20

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def sig(x, n=3):
    if x is None: return ""
    if x == math.inf: return "no removal"
    if x == 0: return "0"
    v = round(x, n - 1 - int(math.floor(math.log10(abs(x)))))
    return str(int(v)) if v == int(v) else repr(v)

# ------------------------------------------------------------------ 1. physics
R, F, M = 8.314462, 96485.33, 44.0095e-3
T, Y0, SEC = 298.15, 420e-6, 3.15576e7
C0 = Y0 * 101325 / (R * T)                   # mol CO2 per m3 of air
MOLT = 1e6 / 44.0095                         # mol per tonne
def wmin(f):
    """Reversible work, kWh/t, to take fraction f of the CO2 out of air and deliver it pure at 1 atm, 25 C (ideal gas)."""
    y1 = Y0 * (1 - f) / (1 - f * Y0)
    g = lambda y: y * math.log(y) + (1 - y) * math.log(1 - y)
    w = R * T * ((1 - f * Y0) * g(y1) - g(Y0)) / (f * Y0)
    return w * MOLT / 3.6e6
def air(f): return MOLT / (C0 * f)           # m3 of air per tonne
VT = 1.3e-3                                  # m/s, hydroxide film, Keith 2018 [N, cycle note]
DAIR, MU, GAP = 1.6e-5, 1.85e-5, 5e-3        # CO2 in air, viscosity of air [U textbook]; gap between sheets [A]
KG = 7.54 * DAIR / (2 * GAP)                 # laminar gap, constant wall concentration: air side only
def area(f, k):                              # m2 of surface per t/yr, continuous, log-mean driving force
    flow = air(f) / SEC
    return flow * -math.log(1 - f) / k
def film(oh):                                # m/s: reaction-limited uptake by a film with [OH-] in mol/L [U constants]
    liq = 0.83 * math.sqrt(1.7e-9 * 8.5 * oh * 1000)   # dimensionless solubility x sqrt(D k OH); k = 8,500 L/mol/s
    return 1 / (1 / liq + 1 / KG)
phys = []
def P(item, v, unit, tag, note): phys.append([item, sig(v), unit, tag, note])
for f in (1e-6, 0.25, 0.5, 0.75): P(f"reversible work to pure CO2 at 1 atm, capture fraction {f:g}", wmin(f), "kWh/t", "D", "ideal mixture, 25 C, 420 ppm")
WC = R * T * math.log(150) * MOLT / 3.6e6
P("reversible compression 1 to 150 atm, ideal gas", WC, "kWh/t", "D", "upper value; real CO2 condenses and needs less")
P("separation (half captured) plus ideal compression", wmin(0.5) + WC, "kWh/t", "D", "buydown_e20 uses 200 kWh/t")
P("the same at $35/MWh", (wmin(0.5) + WC) * 0.035, "$/t", "D", "perfect machine, 100 % efficient")
P("CO2 in outdoor air", C0 * 44.0095, "g/m3", "D", "420 ppm, 25 C")
for f in (0.25, 0.5, 0.75): P(f"air handled, capture fraction {f:g}", air(f) / 1e6, "million m3 per t", "D", "")
for v in (1.5, 5.0):
    for f in (0.25, 0.5): P(f"contactor face, {v:g} m/s, capture fraction {f:g}", air(f) / SEC / v, "m2 per t/yr", "D", "air through the face all year")
P("air-side transfer velocity, 5 mm gap, laminar", KG * 1000, "mm/s", "D on U", "Sherwood number 7.54")
P("least surface, air side only, half captured", area(0.5, KG), "m2 per t/yr", "D", "a perfectly absorbing wall")
P("surface with a strong hydroxide film (1.3 mm/s), half captured", area(0.5, VT), "m2 per t/yr", "D on N", "")
for oh in (1.0, 0.01, 0.001): P(f"film uptake velocity at [OH-] = {oh:g} mol/L", film(oh) * 1000, "mm/s", "D on U", "literature constants recalled, not opened")
P("surface needed by a soda film at pH 12 over a 1 mol/L hydroxide film", film(1.0) / film(0.01), "times", "D on U", "")
P("surface needed by a soda film at pH 11 over a 1 mol/L hydroxide film", film(1.0) / film(0.001), "times", "D on U", "")
for oh, ph in ((0.01, 12), (0.001, 11)): P(f"the same at pH {ph}, over the hydroxide film as designed (1.3 mm/s)", VT / film(oh), "times", "D on U, N", "used for the rock loop")
P("contactor volume, hydroxide film, 210 m2/m3 packing", area(0.5, VT) / 210, "m3 per t/yr", "D on A", "")
P("contactor volume, air-side limit, 400 m2/m3 (5 mm gap)", area(0.5, KG) / 400, "m3 per t/yr", "D", "")
DP = 12 * MU * 1.5 ** 2 * math.log(2) / (7.54 * DAIR)
P("pressure drop at the air-side limit, 1.5 m/s, half captured", DP, "Pa", "D on U", "laminar gap; wall absorbs perfectly")
P("fan work at that drop, 65 % efficient", DP * air(0.5) / 0.65 / 3.6e6, "kWh/t", "D", "air movement is not what makes capture dear")
P("one coal-mine main fan at 118 m3/s: CO2 at 420 ppm, half captured", 118 * SEC / air(0.5), "t/yr", "D on U", "fan flow from a search excerpt of a 2006 symposium paper")
P("one building, 10 m3/s of exhaust at 800 ppm, half captured", 10 * SEC / air(0.5) * 800 / 420, "t/yr", "D on A", "")
P("1,000 MW cooling tower, 0.5 Mt CO2 a year passing, 12 % captured", 0.5e6 * 0.12, "t/yr", "D on N, U", "12 %: about 50 ppm drop in a prototype tower (excerpt)")
P("alkali electrolysis, reversible, 0.83 V, 1.25 mol base per mol CO2", 1.25 * MOLT * F * 0.83 / 3.6e6, "kWh/t", "D", "1 mol/L acid and base")
P("bought caustic soda at $400/t, 0.8 mol CO2 per mol", 400 * 40.0 / (0.8 * 44.0095), "$/t", "D on U", "price excerpts $259-550/t; its own production emissions not charged")
P("film area a cell stack needs, 1,000 A/m2, 2.5 electrons per CO2", 2.5 * MOLT * F / (1000 * SEC * 0.9), "m2 per t/yr", "D", "")
write("physics.csv", ["quantity", "value", "unit", "tag", "note"], phys)

# ------------------------------------------------------------------ 2. architectures (low, mode, high) per gross tonne
# Kc contactor, Kr regeneration and everything else, Kx compression: installed $ per t/yr of nameplate, mature plant, owner's costs in.
# el kWh/t incl. compression; gas GJ/t; cons sorbent, membranes, chemicals, solids $/t; wat water $/t; put pipeline + storage or placement $/t stored;
# mrv $/net t; f0 life-cycle loss besides purchased power; dead = chance a first plant never reaches steady operation; works = chance the core step works at plant scale.
pt = lambda x: (x, x, x)
CHAIN, MRV = (6, 11.6, 15), (1.9, 2.7, 4.4)
A = {}
def arch(key, name, Kc, Kr, Kx, el, gas, cons, wat, put, mrv, f0, dead, works, um=(0.80, 0.90, 0.92), u1=(0.35, 0.70, 0.90), pw=1.0, small=1.0, basis="", floor_line="", lever="", path=""):
    A[key] = dict(name=name, Kc=Kc, Kr=Kr, Kx=Kx, el=el, gas=gas, cons=cons, wat=wat, put=put, mrv=mrv, f0=f0, dead=dead, works=works, um=um, u1=u1, pw=pw, small=small,
                  basis=basis, floor_line=floor_line, lever=lever, path=path)
arch("ref", "REFERENCE: hydroxide, fans, gas kiln (the study's plant)", pt(375), pt(838), pt(199), pt(190), pt(5.25), pt(0), pt(0), CHAIN, MRV, 0.06, 0.15, 1.0,
     basis="capital split from reconcile_machine central cells [N, D]; chemicals and water inside upkeep")
arch("wind", "Wind-driven hydroxide contactor, gas kiln", (120, 190, 500), pt(838), pt(199), pt(118), pt(5.25), (0, 1, 8), pt(0), CHAIN, MRV, 0.06, 0.20, 0.5,
     basis="contactor: reconcile_lowest and reconcile_machine wind cases [N]; high = wind direction, storm loss, drift [A]; 72 kWh of fans removed [N]",
     floor_line="kiln, pellet plant and compressor (unchanged)", lever="a season of uptake, drift and storm data on a 100 m wind-fed rack", path="none")
arch("cryst", "Evaporating fibres that grow carbonate crystals, electrochemical regeneration", (90, 250, 600), (400, 800, 1600), pt(153), (1400, 2200, 3000), pt(0), (10, 45, 160), (1, 5, 20), CHAIN, MRV, 0.05, 0.30, 0.35,
     basis="module flux over 3 times a conventional contactor for 25 days [S abstract]; frames, harvesting [A]; cells as in row 'cell' without a dilute-liquor penalty [A]",
     floor_line="cell power", lever="cells under about $400 per yearly tonne working on strong potash", path="none below $100")
arch("cell", "Hydroxide contactor, membrane cells on firm clean power", pt(375), (500, 900, 1600), pt(153), (1500, 2400, 3200), pt(0), (10, 45, 160), pt(3), CHAIN, MRV, 0.05, 0.25, 0.6,
     basis="air-type liquor 2,444 kWh/t at 250 A/m2, pure bicarbonate 1,014 [N]; 2.5 electrons, 1,000 A/m2, 2-3 membranes, $100-750/m2, 3-7 years [N, D, A]",
     floor_line="cell power", lever="a cell of about $500 per yearly tonne: one electron per CO2 on air liquor, 5-year membranes", path="none below $100")
arch("curt", "The same cells run only on curtailed power, liquor stored", pt(375), (1200, 2150, 3900), pt(260), (1500, 2400, 3200), pt(0), (10, 45, 160), pt(3), CHAIN, MRV, 0.05, 0.25, 0.5, pw=0.2,
     basis="cells oversized 0.9 / 0.40 (a curtailment-only model finds 0.47 use [S]) plus $125 of tanks [A]; compressor oversized for part-time flow [A]; power at one fifth of price [A]",
     floor_line="idle cells", lever="cells cheap enough to stand idle: under about $150 per yearly tonne at full use", path="none")
arch("vms", "Moisture swing with vacuum release, no heat", (250, 500, 900), (150, 300, 600), pt(153), (480, 830, 2200), pt(0), (8, 35, 130), (0.5, 2, 15), CHAIN, MRV, 0.05, 0.35, 0.35,
     basis="0.2-0.6 kg CO2/kg resin/day and 1-15 MJ/kg from a model on measured isotherms [S abstract]; 1.4-3.5 t water [S abstract]; resin $5-20/kg formed, 1-5 years [N, A]; vacuum shells and vapour pumps from the amine plant's range [N, A]",
     floor_line="vacuum-tight boxes and compressor", lever="a cheap vacuum-tight box holding resin that lasts 5 years outdoors", path="below $100 only with nearly every input at its best end")
arch("msw", "Passive moisture swing, wet release into liquor, heat and compression", (80, 800, 1660), (150, 300, 600), pt(153), (350, 420, 490), (0.5, 1.5, 4.0), (5.5, 40, 119), (1, 8, 26), CHAIN, MRV, 0.06, 0.35, 0.35,
     basis="published pond study: $2,950 (practical) and $325 (aspirational) of capital per yearly tonne, $119 and $0.8 of replacement (check: $0.8 disagrees with the authors' own 0.79 kg at $7/kg, so the low end is $5.5), $26 and $0.7 of water, 490 and 350 kWh [S]; modes between them, heat [A]",
     floor_line="release from liquor, compressor and storage", lever="frames and conveyors at the authors' aspirational cost, with resin that lasts (one outdoor trial kept about 10 % of capacity after 302 days [N])", path="below $100 only on the authors' aspirational inputs")
arch("mssink", "Passive moisture swing, dilute gas blown into mine tailings", (80, 420, 900), (30, 110, 300), pt(0), (20, 60, 200), pt(0), (17, 90, 200), (5, 30, 100), (17, 45, 90), (2.5, 9.9, 27), 0.08, 0.35, 0.25,
     basis="reconcile_lowest resin design, $56 best and $365 central [N], recast in these lines; tailings placement and gas ducts in 'put' [N]",
     floor_line="resin and moving the rock", lever="uptake of 1-5 % CO2 by real tailings, with resin life", path="below $100 only with every input at its best end; limited by reactive tailings")
arch("lime", "Lime looping: thin outdoor layers, capturing kiln", (250, 800, 1700), (560, 1020, 1500), pt(199), (150, 330, 500), (6.1, 7.1, 9.0), (18, 33, 60), (1, 4, 10), CHAIN, MRV, 0.08, 0.20, 0.5,
     basis="replication/looping: 89 km2 and $76/t of ground, $99/t of kiln capital, $26/t of handling, 7.1 GJ [N]",
     floor_line="kiln, heat and prepared ground", lever="75 % carbonation in under 10 days at 1 cm depth, all year", path="none")
arch("tower", "Hydroxide in existing cooling towers, kiln at the site", (80, 200, 450), (838, 1300, 1900), (199, 300, 450), (115, 140, 190), pt(5.25), (5, 25, 80), (0, 3, 10), (11.6, 30, 60), (2, 4, 9), 0.06, 0.25, 0.4, um=(0.55, 0.75, 0.88),
     basis="only fans and shell are saved; fill, drift control and lined basins replaced [A]; plant 60,000-300,000 t/y, so kiln and pipe cost more per tonne [D, A]; chemicals lost in drift and blowdown [A]",
     floor_line="small kiln and lost alkali", lever="sending the liquor to a shared large regeneration plant", path="none")
arch("hvac", "Sorbent boxes on building ventilation", (700, 1300, 2800), (300, 700, 1500), (200, 400, 900), (500, 1100, 2200), (0, 1.0, 4.0), (10, 40, 120), pt(0), (60, 110, 200), (5, 15, 40), 0.07, 0.15, 0.7, um=(0.40, 0.65, 0.85),
     basis="a few hundred tonnes a year per building [D]; published models $94-280/t before small-scale collection and storage [U, excerpts]; trucked CO2 [A]",
     floor_line="many small boxes and collecting their CO2", lever="a building that already needs cold storage of CO2 on site (niche)", path="none")
arch("mine", "Sorbent units on mine ventilation shafts", (600, 1000, 2200), (400, 900, 2000), (200, 400, 900), (600, 900, 1800), (0, 1.0, 4.0), (10, 50, 150), pt(0), (30, 90, 180), (5, 12, 30), 0.07, 0.20, 0.6,
     basis="one 118 m3/s fan carries about 1,400 t/y at half capture [D on U]; saves only the fan; dust and methane rules [A]",
     floor_line="plant scale", lever="none: the flow is too small", path="none")
arch("sea", "Once-through alkali made by electricity, sea as contactor and store", pt(0), (500, 1200, 2600), pt(0), (1000, 1700, 3000), pt(0), (8, 35, 120), (2, 8, 25), (10, 35, 90), (5, 15, 40), 0.05, 0.30, 0.45,
     basis="reversible 636 kWh/t [D]; published full-plant $848-1,076, improved $394 [S abstract]; about 28 m3 of acid per tonne injected in basalt at $0.4-3/m3 [D, A]",
     floor_line="cells, and somewhere to put the acid", lever="cells and seawater plant at $500 per yearly tonne; then an acid sink near $10/t shown not to release CO2", path="just below $100 only with every input at its best end")
arch("amine", "Wind-fed amine fibres, electric heat and vacuum", (350, 800, 1600), (150, 300, 600), pt(153), (1100, 2130, 4300), pt(0), (10, 38, 120), pt(0), CHAIN, MRV, 0.05, 0.25, 0.5,
     basis="Georgia Tech laboratory module: 15 GJ/t measured at best, 7.2 GJ/t modeled, $232 and $191 capture cost, sorbent and bed 16 % each [S]",
     floor_line="heat of the sorbent and its boxes", lever="fibre beds at half the cost, or half the electric heat; then amine life", path="none below $100")
arch("rock", "OWN IDEA: soda loop regenerated by hot basalt, no gas phase", (900, 1900, 4500), (150, 450, 1300), pt(0), (150, 350, 700), pt(0), (5, 30, 150), (1, 5, 20), (2, 6, 15), (2, 6, 15), 0.05, 0.50, 0.05,
     basis="air wash with Na2CO3, bicarbonate pumped through 100-200 C basalt that precipitates carbonate and returns alkali; soda film 4 to 13 times slower than the hydroxide film (physics.csv) [D on U]; well pair 40,000 t/y at $18m [A]; laboratory: bicarbonate speeds basalt alteration at 200-300 C but sodium enters new minerals [S/U]",
     floor_line="contactor: rock returns soda, not hydroxide", lever="a catalyst lifting soda film uptake five-fold outdoors, and sodium loss under 1 % a pass", path="none below $100")

# ------------------------------------------------------------------ 3. plant model and simulation
def inv(p, v):
    lo, m, hi = v
    if hi <= lo: return lo
    f = (m - lo) / (hi - lo)
    return lo + math.sqrt(p * (hi - lo) * (m - lo)) if p < f else hi - math.sqrt((1 - p) * (hi - lo) * (hi - m))
# shared inputs. mature: multipliers and prices of the nth plant; first: STRATOS-based multiplier = machines_e20 K over the reference's 1,412
FIRST = dict(mc=(1700 / 1412, 3200 / 1412, 4500 / 1412), om=(0.025, 0.04, 0.055), em=(1, 1.3, 2.0), p=(35, 67, 90), g=(3, 3.5, 6), c=(0.02, 0.10, 0.37), delay=(0, 1, 2.5), ex=(0, 8, 32), chm=(0.9, 1.6, 2.4), mrm=(0.74, 1.3, 2.6))
MATURE = dict(mc=(0.748, 1.0, 1.66), om=(0.028, 0.0365, 0.050), em=(0.95, 1.0, 1.2), p=(20, 35, 60), g=(3, 3.5, 5), c=(0.01, 0.04, 0.12), delay=pt(0), ex=pt(0), chm=pt(1), mrm=pt(1))
TECH = ("Kc", "Kr", "el", "gas", "cons", "wat", "put", "mrv")
LINES = ("contactor capital", "other plant capital", "compressor capital", "failed plants' capital", "upkeep, labor, tax", "electricity", "gas", "sorbent, membranes, chemicals, solids", "water", "pipeline, storage or placement", "monitoring and registry")
def plant(a, d, dead=False, spent=1.0):
    """Yearly cost lines and net t, per t/yr of nameplate."""
    k = CAPF * d["mc"] * (1 + 0.0556 * d["delay"])
    cap = (a_ := (d["Kc"], d["Kr"], a["Kx"][1] if isinstance(a["Kx"], tuple) else a["Kx"]))
    c, r, x = (k * v for v in cap)
    if dead: return [0, 0, 0, spent * (c + r + x), 0, 0, 0, 0, 0, 0, 0], 0.0
    u, mwh = d["u"], d["el"] * d["em"] / 1000
    net = u * (1 - a["f0"] * d["em"] - (mwh + (0.10 if d["gas"] else 0.0)) * d["c"])
    return [c, r, x, 0, d["om"] * d["mc"] * sum(cap), u * mwh * d["p"] * a["pw"], u * d["gas"] * d["em"] * d["g"], u * (d["cons"] * (1.0 if d["em"] is None else d["cm"]) + d["ex"]),
            u * d["wat"], u * d["put"] * d["chm"], max(net, 0) * d["mrv"] * d["mrm"]], net

rng = random.Random(SEED)
NM = 100_000                                   # first NM draws serve the sensitivities
phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
SH = ("mc", "om", "em", "p", "g", "c", "delay", "ex", "chm", "mrm")
AA = math.sqrt(0.5)
U0 = []
for _ in range(N):
    z = rng.gauss(0, 1)
    q = {s: rng.random() for s in SH + TECH}
    for s in ("mc", "em", "delay"): q[s] = phi(AA * z + AA * rng.gauss(0, 1))
    q["u"] = 1 - phi(AA * z + AA * rng.gauss(0, 1))
    q["Kc"] = phi(AA * z + AA * rng.gauss(0, 1)); q["Kr"] = phi(AA * z + AA * rng.gauss(0, 1))
    q["dead"], q["spent"] = rng.random(), inv(rng.random(), (0.5, 1.0, 1.0001))
    U0.append(q)
def shared(case, n):
    return [{s: inv(q[s], case[s]) for s in SH} for q in U0[:n]]
S1, SM = shared(FIRST, N), shared(MATURE, N)
# Operator's decision (added after the first run, see README): a first plant using 1,000 kWh/t or more signs for clean power.
CLEAN = (0.02, 0.05, 0.15)
C1 = [inv(q["c"], CLEAN) for q in U0]
def run(key, first, n=N, change=None):
    a = dict(A[key]); a.update(change or {})
    base, uu, pd = (S1, a["u1"], a["dead"]) if first else (SM, a["um"], 0.02)
    fixed = {t: a[t][1] for t in TECH if a[t][2] <= a[t][0]}; vary = [t for t in TECH if t not in fixed]
    clean = first and a["el"][1] >= 1000 and not a.get("anypower")
    tot, nets, cs = [0.0] * len(LINES), 0.0, []
    for i in range(n):
        q = U0[i]; d = dict(base[i]); d.update(fixed)
        if clean: d["c"] = C1[i]
        for t in vary: d[t] = inv(q[t], a[t])
        d.update(a.get("override", {}))
        d["u"] = inv(q["u"], uu); d["cm"] = d["em"] if first else 1.0
        L, nt = plant(a, d, q["dead"] < pd, q["spent"])
        for j, v in enumerate(L): tot[j] += v
        nets += nt; cs.append(sum(L) / nt if nt > 0 else math.inf)
    cs.sort()
    e = sum(tot) / nets if nets > 0 else math.inf
    sh = lambda x: sum(1 for c in cs if c <= x) / n
    return dict(e=e, lines=[t / nets for t in tot] if nets > 0 else None, med=cs[n // 2], p10=cs[n // 10], p90=cs[9 * n // 10], s20=sh(20), s50=sh(50), s100=sh(100), none=sum(1 for c in cs if c == math.inf) / n, net=nets / n)
def point(key, which, change=None):
    """Mature plant with every input at one end: floor (best) or central (modes)."""
    a = dict(A[key]); a.update(change or {}); i = {"floor": 0, "central": 1}[which]
    d = {s: MATURE[s][i] for s in SH}; d.update({t: a[t][i] for t in TECH}); d["u"] = a["um"][2] if which == "floor" else a["um"][1]; d["cm"] = 1.0
    L, nt = plant(a, d); return sum(L) / nt, [v / nt for v in L]

LV = 10_000
res = {}
for k in A: res[k] = dict(first=run(k, True), mature=run(k, False), floor=point(k, "floor"), central=point(k, "central"))
order = sorted((k for k in A), key=lambda k: res[k]["mature"]["e"])
rows = []
for k in order:
    r, a = res[k], A[k]
    rows.append([k, a["name"], sig(r["floor"][0]), sig(r["central"][0]), sig(r["mature"]["e"]), sig(r["mature"]["p10"]), sig(r["mature"]["p90"]), sig(r["first"]["e"]), sig(r["first"]["p10"]), sig(r["first"]["p90"]),
                 f"{r['mature']['s20']:.3f}", f"{r['mature']['s50']:.3f}", f"{r['mature']['s100']:.3f}", sig(r["first"]["none"]), a["works"], a["floor_line"], a["lever"], a["path"], sig(r["mature"]["med"]), sig(r["first"]["med"])])
write("results.csv", ["key", "architecture", "floor_every_input_best", "central_if_it_works", "mature_expected_if_core_step_works", "mature_p10", "mature_p90", "first_plant_expected", "first_p10", "first_p90",
      "mature_share_le_20", "mature_share_le_50", "mature_share_le_100", "first_share_no_removal", "judged_chance_core_step_works_at_scale", "line_that_sets_floor", "invention_or_measurement_that_lowers_it_most", "defensible_path", "mature_median", "first_median"], rows)
write("lines.csv", ["key", "case"] + list(LINES) + ["total"], [[k, c] + [sig(v) for v in L] + [sig(sum(L))] for k in order for c, L in (("floor", res[k]["floor"][1]), ("central", res[k]["central"][1]), ("mature expected", res[k]["mature"]["lines"]), ("first expected", res[k]["first"]["lines"]))])
inp = []
for k, a in A.items():
    for t in ("Kc", "Kr", "Kx", "el", "gas", "cons", "wat", "put", "mrv", "um", "u1"): inp.append([k, t, *a[t], a["basis"]])
    for t in ("f0", "dead", "works", "pw"): inp.append([k, t, a[t], a[t], a[t], "A"])
for nm, C in (("first plant, shared", FIRST), ("mature plant, shared", MATURE)):
    for s in SH: inp.append([nm, s, *(float(sig(v, 4)) for v in C[s]), "N, A: machines_e20 and buydown_e20 ranges"])
write("inputs.csv", ["architecture", "input", "low", "mode", "high", "basis"], inp)

# ------------------------------------------------------------------ 4. which single line lowers the mature cost most
lev = []
for k in order:
    b = run(k, False, LV)["e"]; out = []
    for t in TECH:
        lo, m, hi = A[k][t]
        if hi > lo: out.append((run(k, False, LV, {t: pt(lo)})["e"] - b, t, lo))
    out.sort()
    for d, t, lo in out[:3]: lev.append([k, t, lo, sig(b), sig(b + d), sig(d)])
write("levers.csv", ["key", "line_held_at_its_best_value", "value", "mature_before", "mature_after", "change"], lev)

# ------------------------------------------------------------------ 5. specification: how much hardware may a machine cost?
spec = []
for after, nm in ((1.0, "compressed and stored underground"), (0.0, "stored in place, no gas handled")):
    for target in (100, 50, 20):
        for kwh in (400, 1000, 2000):
            for p in (20, 35):
                chain, m, cons, u, om = (11.6 if after else 6.0), 2.7, 5.0, 0.90, 0.0365
                e = kwh + (130 if after else 0)
                nf = 0.95 - e / 1000 * 0.04
                room = (target - m) * nf - chain - cons - e / 1000 * p
                spec.append([nm, target, e, p, sig(room) if room > 0 else "none", sig(room * u / (CAPF + om)) if room > 0 else "none"])
# a perfect machine: reversible work, 100 % efficient, $20 power, no sorbent use, cheapest pipeline, storage and monitoring
for nm, kwh, put in (("PERFECT MACHINE, compressed and stored underground", wmin(0.5) + WC, 6.0), ("PERFECT MACHINE, stored in place, no gas handled", wmin(0.5), 2.0)):
    for target in (100, 50, 20):
        room = (target - 1.9) * 0.97 - put - kwh / 1000 * 20
        spec.append([nm, target, sig(kwh), 20, sig(room), sig(room * 0.92 / (CAPF + 0.028))])
write("spec.csv", ["storage", "target_usd_per_net_t", "kwh_per_t", "power_usd_per_mwh", "left_for_capital_and_upkeep_usd_per_gross_t", "most_installed_capital_usd_per_yearly_tonne_compressor_included"], spec)

# ------------------------------------------------------------------ 6. try them all, keep the best: value of pilots with perfect selection
def best_of(keys, n=10_000, certain=False):
    g, out, wins = random.Random(SEED + 1), [], dict.fromkeys(keys, 0)
    for i in range(n):
        b, w = math.inf, "ref"
        for k in keys:
            a = A[k]; d = dict(SM[i]); ok = g.random() < a["works"] or certain
            for t in TECH: d[t] = inv(g.random(), a[t])
            d["u"] = inv(U0[i]["u"], a["um"]); d["cm"] = 1.0
            L, nt = plant(a, d); c = sum(L) / nt / 0.98
            if ok and c < b: b, w = c, k
        out.append(b); wins[w] += 1
    out.sort(); sh = lambda x: sum(1 for c in out if c <= x) / n
    return [sig(sum(out) / n), sig(out[n // 10]), sig(out[n // 2]), sig(out[9 * n // 10]), f"{sh(100):.3f}", f"{sh(50):.3f}", f"{sh(20):.3f}", "; ".join(f"{k} {v / n:.0%}" for k, v in sorted(wins.items(), key=lambda t: -t[1])[:4])]
UG = [k for k in A if k not in ("mssink", "sea", "rock")]
bst = [["all, underground storage only, core step may fail"] + best_of(UG), ["all, including tailings, sea and hot rock, core step may fail"] + best_of(list(A)), ["all, every core step assumed to work"] + best_of(list(A), certain=True), ["reference alone"] + best_of(["ref"])]
write("best_of.csv", ["set tried", "mean", "p10", "median", "p90", "share_le_100", "share_le_50", "share_le_20", "most often chosen"], bst)

# ------------------------------------------------------------------ 7. profile of each architecture: energy, surface, material
fl = area(0.5, VT)
prof = [["ref", sig(fl), "m2 of wetted packing", "potash and lime kept in the loop"], ["wind", sig(1000 / 31 / 0.70), "m2 of wetted packing (31 kg/m2/y in fresh air, 70 % kept [N])", "as reference, more drift"],
        ["cryst", sig(fl / 3), "m2 of wet fibre (three times the flux [S])", "potash crystals, polypropylene fibre, membranes"], ["cell", sig(fl), "m2 of wetted packing, plus 0.19 m2 of cell", "membranes"], ["curt", sig(fl), "m2 of wetted packing, plus 0.43 m2 of cell", "membranes, tanks of liquor"],
        ["vms", sig(1000 / (0.5 * 365 * 0.9)), "kg of resin", "resin"], ["msw", "", "resin and frames; not given per tonne", "resin, 1-40 $/t and more, and water"], ["mssink", "", "sheets of resin [N]", "resin, 9-40 t of water [N], reactive tailings"],
        ["lime", "89", "m2 of prepared ground [N]", "about 5 t of solid moved [N]"], ["tower", sig(fl), "m2 of fill, in a tower already standing", "alkali lost in drift and blowdown"], ["hvac", "", "sorbent boxes", "sorbent"], ["mine", "", "sorbent boxes", "sorbent"],
        ["sea", "0", "no contactor; sea surface does the work", "salt water, about 28 m3 of 1 mol/L acid to put away"], ["amine", "", "coated fibres", "amine"], ["rock", sig(fl * VT / film(0.01)), "m2 of wetted packing at pH 12", "hot basalt, soda make-up"]]
write("profile.csv", ["key", "contact_surface_or_sorbent_per_yearly_tonne", "what_it_is", "materials", "electricity_kwh_per_t_low", "mode", "high", "gas_gj_per_t_mode", "contactor_capital_mode", "other_capital_mode"],
      [q + [*A[q[0]]["el"], A[q[0]]["gas"][1], A[q[0]]["Kc"][1], A[q[0]]["Kr"][1] + A[q[0]]["Kx"][1]] for q in prof])
zero = [["reference as modeled", sig(res["ref"]["mature"]["e"])]] + [[nm, sig(run("ref", False, 50_000, ch)["e"])] for nm, ch in (("air contactor free and no power for air", dict(Kc=pt(0), el=pt(108))), ("rest of the capture plant free, gas still bought", dict(Kr=pt(0))),
        ("rest of the capture plant and its gas free", dict(Kr=pt(0), gas=pt(0))), ("all of these free: compress, store and monitor only", dict(Kc=pt(0), Kr=pt(0), gas=pt(0), el=pt(108))))]
write("free_parts.csv", ["reference mature plant, expected cost with one part free", "usd_per_net_t"], zero)
any_ = [[k, sig(run(k, True, change={"anypower": 1})["e"]), sig(res[k]["first"]["e"])] for k in A if A[k]["el"][1] >= 1000]
write("changed.csv", ["key", "first_plant_expected_before_clean_power_choice", "after"], any_)


# ------------------------------------------------------------------ 9. checker (second AI session): what drives the figures, and the cheapest hybrids
def counted(k): return dict(dead=max(A[k]["dead"], 1 - A[k]["works"]))   # first plant: a failed core step means no removal
sen = []
for k in order:
    sen.append([k, sig(res[k]["mature"]["e"]), sig(run(k, False, change={"override": {"mc": 1.0}})["e"]), sig(res[k]["first"]["e"]),
                sig(run(k, True, change={"override": {"mc": 1.0, "delay": 0}})["e"]), sig(run(k, True, change={"dead": 0.0})["e"]), sig(run(k, True, change=counted(k))["e"])])
sen.append(["wind, capture share 0.65 / 0.80 / 0.90 instead of 0.80 / 0.90 / 0.92", sig(run("wind", False, change={"um": (0.65, 0.80, 0.90)})["e"]), "", "", "", "", ""])
write("sensitivity.csv", ["key", "mature_expected", "mature_capital_multiplier_fixed_at_1", "first_expected_author_failure_chance", "first_without_cost_overrun_or_delay", "first_never_failing", "first_with_core_step_failure_counted"], sen)
HYB = [("tailings design as scored", {}),
       ("tailings design with the pond study's aspirational resin cost ($5.5/t)", dict(cons=pt(5.5))),
       ("tailings design, gas seeped into a heap where it lies, no rock moved ($2 instead of $17)", dict(put=pt(2))),
       ("both of the above", dict(cons=pt(5.5), put=pt(2))),
       ("both, plus free water and free power", dict(cons=pt(5.5), put=pt(2), wat=pt(0), el=pt(0)))]
write("hybrids.csv", ["checker's cheapest build, every input at its best end", "usd_per_net_t"], [[n, sig(point("mssink", "floor", ch)[0])] for n, ch in HYB])

# ------------------------------------------------------------------ 8. checks and ledger
chk = [["reference mature expected against machines_e20", sig(res["ref"]["mature"]["e"]), 289], ["reference mature central against reconcile_machine", sig(res["ref"]["central"][0]), 249],
       ["reference first plant expected against machines_e20", sig(res["ref"]["first"]["e"]), 916]]
write("checks.csv", ["check", "here", "sibling"], chk)
L = []
for k in order:
    if k == "ref": continue
    a, r = A[k], res[k]
    sink = k in ("mssink", "sea", "rock")
    inc = "installed capital at 7.5 %, construction interest, upkeep, labor, tax, energy, sorbent or membranes, water, " + ("placement or acid disposal" if sink else "compression, pipeline, storage") + ", monitoring and registry, decommissioning, plants that never run"
    scale = {"hvac": "", "mine": "", "tower": "", "sea": "", "rock": "", "mssink": ""}.get(k, None)
    for c, lab in (("first", "first plant ordered today"), ("mature", "mature plant, given that its core step works")):
        q = run(k, True, change=counted(k)) if c == "first" else r[c]; e = q["e"]
        L.append(["air-capture architecture: " + a["name"], f"expected (E20): {lab}", "AI simulation", 2025, "", "", sig(e), sig(q["p10"]), "A", ("0.24" if c == "first" else "0.77") if scale is None else scale, inc,
                  ("PAPER CASE: " if e <= 100 else "paper design: ") + ("failed core step counted; " if c == "first" else "core-step failure NOT counted; ") + "no site, no vendor quote, no permit-refusal cost" + ("; removal needs air-sea exchange not measured" if k == "sea" else ""), a["floor_line"], "sources.csv", "S,N,D,A"])
    f = r["floor"][0]
    L.append(["air-capture architecture: " + a["name"], "floor: every input at its best end (not an expected value)", "AI calculation", 2025, "", "", sig(f), sig(f), "A", "", inc, ("PAPER CASE: " if f <= 100 else "paper design: ") + "every favorable input at once; no site", a["floor_line"], "sources.csv", "S,N,D,A"])
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), L)
if __name__ == "__main__":
    for c in chk + bst + any_ + zero + spec[-6:]: print(c)
    for r in rows: print(r[0].ljust(7), *[str(x).rjust(10) for x in r[2:10]], *r[10:13])
