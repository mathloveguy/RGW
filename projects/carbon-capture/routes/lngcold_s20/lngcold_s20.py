#!/usr/bin/env python3
"""LNG-cold zeolite capture at a Korean terminal: does it come within 20 % of today's $969 (target $194)?
AI desk model; nothing measured; no expert review. Standard library, deterministic (seed 20261231).
2025 USD per NET tonne of CO2 from ordinary air, capital at 7.5 %, no credits or revenue.
Financial terms, storage, power, grid carbon, monitoring, land and risks: ../korea_t3 and ../korea_s20 (read, never written)."""
import csv, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES_DIR") or os.path.join(HERE, "..")
sys.dont_write_bytecode = True
SEED, N, NS = 20261231, 200_000, 40_000
C0 = 969.0; TGT = 0.20 * C0
src = open(os.path.join(ROUTES, "korea_t3", "korea_t3.py"), encoding="utf-8").read()
K = {"__file__": os.path.join(ROUTES, "korea_t3", "korea_t3.py"), "__name__": "defs"}
exec(compile(src.split("# ---------------------------------------------------------------- 1.")[0], "korea_t3", "exec"), K)
sec = src.split("# ---------------------------------------------------------------- 2. designs")[1].split("TECH = (")[0]
K["LAND"] = (4, 14, 35); exec(compile(sec, "korea_t3", "exec"), K)
tri, CAPF, MATURE, FIRST = K["tri"], K["CAPF"], K["MATURE"], K["FIRST"]

def sig(x, n=3):
    if isinstance(x, str): return x
    if x is None: return ""
    if x == 0: return "0"
    v = round(x, n - 1 - int(math.floor(math.log10(abs(x)))))
    return str(int(v)) if v == int(v) else repr(v)
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ------------------------------------------------------------------ inputs: low, mode, high, best end, tag
I = {
 "capture":  (0.60, 0.75, 0.85, "hi", "A", "share of the air's CO2 taken"),
 "dp_rest":  (300, 530, 850, "lo", "A", "Pa: zeolite contactor, drying wheel both ways, ducts (pebble beds added by formula)"),
 "fan_eff":  (0.60, 0.70, 0.78, "hi", "A", "fan and motor"),
 "vac":      (0.09, 0.15, 0.30, "lo", "D", "MWh/t: 0.04 ideal from 0.05 bar at 270 K, at 40-50 %, plus nitrogen"),
 "comp":     (0.04, 0.08, 0.12, "lo", "A", "MWh/t: to store pressure, helped by spare cold"),
 "aux":      (0.02, 0.04, 0.08, "lo", "A", "MWh/t: loops, controls, defrosting"),
 "K_con":    (250, 400, 800, "lo", "A on N", "$/t-y zeolite contactor, cold shell, fans: two thirds of korea_t3's amine module (600)"),
 "K_vac":    (110, 200, 420, "lo", "A on N", "$/t-y vacuum and release: two thirds of korea_t3's 290"),
 "K_rest":   (90, 153, 199, "lo", "N", "$/t-y CO2 compression and rest of plant: korea_t3"),
 "p_bed":    (250, 450, 900, "lo", "A", "$/m3 installed pebble bed: insulated vessel, stone, valves"),
 "spare":    (1.0, 1.25, 1.5, "lo", "A", "beds built per bed in use (defrosting)"),
 "p_wheel":  (0.4, 0.7, 1.5, "lo", "A", "$ per m3/h of drying wheel"),
 "K_lng":    (60, 100, 200, "lo", "A", "$/t-y LNG exchangers, loop, tie-in, for 28 t LNG per t CO2; scales with LNG used"),
 "sorb":     (1, 4, 15, "lo", "A", "$/gross t zeolite: about 3 kg per yearly t at $2-5/kg, life 2-10 years"),
 "wheel_eff": (0.70, 0.80, 0.90, "hi", "A", "moisture kept out by the drying wheel"),
 "resub":    (0.3, 0.6, 0.8, "hi", "A", "frost carried out again by the returning air"),
 "q_sorb":   (1.6, 2.2, 3.5, "lo", "D", "GJ/t at -78 C: heat of adsorption about 0.9, cooling beds back about 0.7-1.3"),
 "cold_use": (0.60, 0.75, 0.85, "hi", "A", "share of the LNG's cold that can be used"),
 "cold_low": (0.25, 0.35, 0.45, "hi", "A", "share of it below -85 C at pipeline pressure"),
 "p_cold":   (0.0, 0.0, 1.95, "lo", "A on S", "$/t LNG paid to the host: up to half of KOGAS's own value of the cold, $3.9"),
 "put":      (30, 60, 100, "lo", "N", "$/stored t: korea_s20 shared offshore hub"),
 "mrv":      (1.9, 2.7, 4.4, "lo", "N", "$/net t monitoring: korea_t3, amine modules"),
 "land":     (4, 14, 35, "lo", "N", "$/t-y: korea_t3"),
}
TECH = list(I)
F0 = 0.05                          # losses and embodied carbon, share of gross (korea_t3 amine modules)
MON, CLOSE = (0.0, 0.02, 0.05), 0.05
OUT = [("typhoon", (0.0, 0.01, 0.04)), ("store", (0.0, 0.02, 0.10)), ("LNG cold interrupted", (0.0, 0.03, 0.10))]

# ------------------------------------------------------------------ Incheon: weather and send-out by month
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
TEMP = (-1.5, 0.7, 5.6, 11.5, 16.8, 21.3, 24.4, 25.6, 21.5, 15.3, 7.9, 0.7)           # [S] normals
RH = (61.1, 61.2, 63.4, 64.5, 69.8, 75.9, 83.8, 80.1, 72.9, 66.7, 64.3, 61.8)          # [S]
UT = {"Incheon": (33, 33, 27, 21, 21, 18, 20, 20, 16, 19, 23, 29), "Pyeongtaek": (42, 41, 30, 27, 19, 18, 21, 19, 18, 21, 30, 39),
      "KOGAS, five terminals": (40, 39, 31, 25, 22, 19, 22, 22, 19, 21, 28, 36)}        # % of rated, 2025 [S]
RATED = {"Incheon": 3710 / 0.59, "KOGAS, five terminals": 15690.0}                       # t/h [D on S], [S]
RATED["Pyeongtaek"] = 2634 / 0.56
QLNG = 7.9e15 * 4.184 / 39.3e6 / 1e9                                                     # GJ/t LNG: 7.9 Pcal on 39.3 Mt [D on S]
SPARE = 1 - 0.078                                                                        # cold not used in the terminals, 2013 [S]
TAKE = 0.5                                                                               # most of a month's cold the plant may plan on [A]
hum = lambda t, rh: 0.622 * rh / 100 * 6.112 * math.exp(17.62 * t / (243.12 + t)) / 1013.0 # kg/kg
W = [hum(t, r) for t, r in zip(TEMP, RH)]
avg = lambda v: sum(x * d for x, d in zip(v, DAYS)) / 365
TM, WM, TC, CP = avg(TEMP), avg(W), -78.0, 1.006
CO2 = 428e-6 * 44.01 / 28.97                                                             # kg CO2 per kg air

# pebble bed: 10 mm stone, 40 % void, air speed v, depth L
def bed(v, L, dp=0.010, e=0.4, mu=1.55e-5, rho=1.4, k=0.021):
    vv = v * 1.2 / rho                                          # same mass flow at mean cold density
    pd = L * (150 * mu * (1 - e) ** 2 * vv / (e ** 3 * dp ** 2) + 1.75 * rho * (1 - e) * vv ** 2 / (e ** 3 * dp))
    h = (2 + 1.1 * 0.71 ** (1 / 3) * (rho * vv * dp / mu) ** 0.6) * k / dp
    ntu = h * 6 * (1 - e) / dp * L / (v * 1.2 * 1006) / 2
    return pd, ntu / (1 + ntu)
VEL, DEP = 0.25, 1.2

def physics(d, t=None, w=None, v=None, L=None):
    v, L = v or VEL, L or DEP
    t, w = TM if t is None else t, WM if w is None else w
    pd, eff = bed(v, L)
    air = 1 / (CO2 * d["capture"])                              # t air per t CO2
    fan = air * 1000 / 1.2 * (2 * pd + d["dp_rest"]) / d["fan_eff"] / 3.6e9
    low = air * CP * (t - TC) * (1 - eff) / 1000 + d["q_sorb"] + 0.5 * fan * 3.6 * d["fan_eff"] + 0.5
    wet = air * w * (1 - d["wheel_eff"]) * (1 - d["resub"]) * 2.83
    tot = low + wet
    lng = max(low / (QLNG * d["cold_low"]), tot / (QLNG * d["cold_use"]))
    vol = air * 1000 / 1.2 / (8766 * 3600 * 0.9) / v * L * 2    # m3 of bed in use per yearly t
    flow = air * 1000 / 1.2 / (8766 * 0.9)                      # m3/h per yearly t
    return dict(air=air, fan=fan, low=low, wet=wet, cold=tot, lng=lng, vol=vol, flow=flow, pd=pd, eff=eff)

LINES = ("zeolite contactor and vacuum", "pebble beds", "drying wheel", "LNG loop", "compression and rest of plant", "failed or closed plants", "upkeep, labor, tax", "land",
         "fan power", "vacuum, compression and other power", "zeolite", "payment for cold", "storage and transport", "monitoring")
def plant(d, free=(), dead=False, spent=1.0, v=None, L=None, cap_s=None):
    x = physics(d, v=v, L=L)
    cap = [d["K_con"] + d["K_vac"], x["vol"] * d["spare"] * d["p_bed"], x["flow"] * d["p_wheel"], d["K_lng"] * x["lng"] / 28, d["K_rest"]]
    for j, n in enumerate(("con", "bed", "wheel", "lng", "rest")):
        if n in free: cap[j] = 0.0
    m = CAPF * d["mc"] * (1 + 0.0556 * d["delay"]); tot = sum(cap)
    if dead: return [0.0] * 5 + [spent * m * tot] + [0.0] * 8, 0.0
    u = d["u"] * d.get("cf", 1.0); em = d["em"]
    fan, oth = x["fan"] * em, (d["vac"] + d["comp"] + d["aux"]) * em
    net = max(u * (1 - F0 * em - (fan + oth) * d["c"]), 0.0)
    return [c * m for c in cap] + [0.0, d["om"] * d["mc"] * tot, d["land"], u * fan * d["p"], u * oth * d["p"], u * d["sorb"], u * x["lng"] * d["p_cold"],
            u * d["put"], net * d["mrv"]], net

def central(first=False, over=None):
    d = {k: v[1] for k, v in I.items()}; d.update({k: v[1] for k, v in (FIRST if first else MATURE).items()}); d.update(over or {}); return d
def best():
    d = {k: v[2] if v[3] == "hi" else v[0] for k, v in I.items()}; d.update({k: v[0] for k, v in MATURE.items()})
    F = K["FLOOR"]; d.update(u=MATURE["u"][2], p=F["p"], c=F["c"], mrv=F["mrv"], land=F["land"], mc=MATURE["mc"][0] * F["loc"], delay=0); return d
def point(d, **k):
    L, n = plant(d, **k); return sum(L) / n, [x / n for x in L]

def simulate(first=False, over=None, n=N, free=(), base=None, out=OUT, mon=MON, close=CLOSE, capk=None):
    """over: fixed values or ranges; base: replaces MATURE ranges; capk: capture lines multiplied (reading of the published figure)"""
    rng = random.Random(SEED); B = dict(FIRST if first else MATURE, **(base or {}))
    T = {k: v[:3] for k, v in I.items()}
    if first: T["put"] = (90, 150, 260)
    for k, v in (over or {}).items(): (T if k in T else B)[k] = v if isinstance(v, tuple) else (v, v, v)
    A1 = math.sqrt(0.5); Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    pdead = 0.5 if first else close
    tot, nets, cs, lngs, gross = [0.0] * len(LINES), 0.0, [], 0.0, 0.0
    for _ in range(n):
        z = rng.gauss(0, 1); corr = lambda s=1: Phi(s * A1 * z + A1 * rng.gauss(0, 1))
        d = {q: tri(corr(), B[q]) for q in ("mc", "em", "delay")}; d["u"] = tri(corr(-1), B["u"])
        for q in ("om", "p", "c"): d[q] = tri(rng.random(), B[q])
        for q in TECH: d[q] = tri(rng.random(), T[q])
        for _, v in out: d["u"] *= 1 - tri(rng.random(), v)
        wh = tri(rng.random(), mon); dead = rng.random() < pdead
        L, net = plant(d, free, dead, tri(rng.random(), (0.5, 1.0, 1.0001)))
        if capk is not None: L = [v * capk if j < 12 else v for j, v in enumerate(L)]
        net *= 1 - wh
        for j, v in enumerate(L): tot[j] += v
        nets += net; cs.append(sum(L) / net if net > 0 else math.inf)
        if not dead: lngs += physics(d)["lng"] * d["u"]; gross += d["u"]
    cs.sort()
    return dict(e=sum(tot) / nets, cost=sum(tot) / n, net=nets / n, lines=[x / nets for x in tot], p10=cs[n // 10], p90=cs[9 * n // 10],
                hit=sum(c <= TGT for c in cs) / n, lng=lngs / gross)

# ------------------------------------------------------------------ design check: bed speed and depth
scan = sorted((point(central(over=dict(p_cold=0.65)), v=v, L=L)[0], v, L) for v in (0.1, 0.15, 0.2, 0.25, 0.3, 0.4) for L in (0.6, 0.8, 1.0, 1.2, 1.6))
_, VEL, DEP = scan[0]
write("bed_scan.csv", ["usd_per_net_t_if_it_works_with_cold_at_0.65", "air_speed_m_s", "depth_m", "t_lng_per_t_co2"], [[sig(x), v, L, sig(physics(central(), v=v, L=L)["lng"])] for x, v, L in scan])
D = central(); PH = physics(D); b, bl = point(D); a_, al = point(best())
S = simulate(); F1 = simulate(first=True); fw = point(dict(central(True), put=150))[0]
SH = simulate(over=dict(put=(65, 145, 225)))

# (d): cold zeolite shown to work at a terminal 0.6 (cells_e20), learning 0.75, Korean store 0.5, else ships 0.9 [A]
ok = 0.6 * 0.75; PR = [(ok * 0.5, S), (ok * 0.5 * 0.9, SH), (1 - ok * 0.95, F1)]
road = sum(p * x["cost"] for p, x in PR) / sum(p * x["net"] for p, x in PR); never = 1 - ok * 0.5

# ------------------------------------------------------------------ cold and tonnes by month
cold_rows, site = [], {}
for s in UT:
    lim = []
    for i, m in enumerate(MONTHS):
        x = physics(D, TEMP[i], W[i]); lngday = RATED[s] * UT[s][i] / 100 * 24
        co2 = lngday * SPARE / x["lng"]; lim.append(co2)
        cold_rows.append([s, m, TEMP[i], RH[i], sig(W[i] * 1000), sig(lngday * DAYS[i] / 1e6), sig(x["low"]), sig(x["wet"]), sig(x["lng"]), sig(co2 * DAYS[i] / 1e6)])
    yr = sum(RATED[s] * u / 100 * 24 * d for u, d in zip(UT[s], DAYS)) / 1e6
    name = TAKE * min(lim) * 365 / 0.9                                         # nameplate: worst month's half share at 90 % output
    nf = S["net"]
    opts = {}
    for k in (1.0, 1.5, 2.0, 3.0):
        cap = name * k * 0.9 / 365
        cf = avg([min(1.0, TAKE * q / cap) for q in lim]); opts[k] = (name * k, cf)
    site[s] = dict(yr=yr, allco2=sum(q * d for q, d in zip(lim, DAYS)) / 1e6, name=name / 1e6, net=name * nf / 1e6, opts=opts, worst=MONTHS[lim.index(min(lim))])
write("cold_by_month.csv", ["site", "month", "air_C", "humidity_pct", "water_g_per_kg", "lng_sent_out_Mt", "cold_needed_at_minus78_GJ_per_t", "frost_load_GJ_per_t", "t_lng_per_t_co2", "co2_if_all_spare_cold_used_Mt"], cold_rows)
nowheel = [physics(dict(D, wheel_eff=0.0, resub=0.0), TEMP[i], W[i]) for i in range(12)]
NW_AUG, NW_AVG = nowheel[7]["lng"], avg([x["lng"] for x in nowheel])
sz = []
for k, (nm, cf) in site["Incheon"]["opts"].items():
    sz.append([k, sig(nm / 1e6), sig(cf), sig(point(central(over=dict(cf=cf)))[0]), sig(simulate(over=None, n=NS, out=OUT + [("season", (1 - cf,) * 3)])["e"]), sig(nm * S["net"] * cf / 1e6)])
write("sizing.csv", ["size_relative_to_design", "nameplate_Mt_gross", "share_of_year_after_cold_limit", "if_it_works", "steady_expected", "net_Mt_per_year"], sz)
sites = [[s, sig(x["yr"]), sig(x["allco2"]), x["worst"], sig(x["name"]), sig(x["net"])] for s, x in site.items()]
write("sites.csv", ["site", "lng_Mt_per_year_2025", "gross_co2_Mt_if_all_spare_cold_used", "worst_month", "nameplate_Mt_gross_half_of_worst_month", "expected_net_Mt_per_year"], sites)

# ------------------------------------------------------------------ tests
ph_plate = PH["air"] * CP * (TM - TC) * 1e6 / (8766 * 3600 * 0.9) / (40 * 3)   # m2 of plates per yearly t, U 40, 3 K
EX = ("bed", "wheel", "lng")
fr = {k: 0.0 for k in ("p_bed", "p_wheel", "K_lng")}
T = [("as designed", {}, {}), ("pebble beds free", {}, dict(free=("bed",))), ("pebble beds, wheel and LNG loop free", {}, dict(free=EX)),
     ("the same, and storage free", dict(put=0.0), dict(free=EX)), ("storage free", dict(put=0.0), {}), ("power free and carbon free", dict(p=0.0, c=0.0), {}),
     ("all capital and upkeep free", {}, dict(free=EX + ("con", "rest"))), ("cold at KOGAS's full value, $3.9 per t LNG", dict(p_cold=3.9), {}), ("cold free in every draw", dict(p_cold=0.0), {}),
     ("grid carbon at 0.42 t per MWh", dict(c=0.42), {}), ("storage shipped abroad, 145", dict(put=(65, 145, 225)), {}), ("storage at korea_t3's own chain, 110", dict(put=(60, 110, 220)), {}),
     ("capture of 85 % of the CO2", dict(capture=0.85), {}), ("contactor and vacuum at half", dict(K_con=(125, 200, 400), K_vac=(55, 100, 210)), {}),
     ("aluminium plates instead of pebble beds, at the paper's $100 per m2", dict(p_bed=100 * ph_plate / (PH["vol"]), spare=1.0), {}),
     ("drying wheel at a packaged desiccant system's installed price, $5 per m3/h (DOE 2004)", dict(p_wheel=5.0), {}),
     ("only korea_s20's risks; this note's own inputs at their central values", {k: v[1] for k, v in I.items() if v[4] != "N"}, {}),
     ("power at nuclear generation cost, $46, nearly carbon-free", dict(p=46.0, c=0.012), {}),
     ("grouped best case: beds, wheel, loop free; contactor and vacuum at half; storage 30; 85 % taken", dict(K_con=(125, 200, 400), K_vac=(55, 100, 210), put=30.0, capture=0.85), dict(free=EX))]
tests, TV = [], {}
for lab, ov, kw in T:
    c_ = central(over={k: (v[1] if isinstance(v, tuple) else v) for k, v in ov.items()})
    bb, cc = point(c_, **kw)[0], simulate(over=ov, n=NS, **kw)["e"]; TV[lab] = (bb, cc)
    tests.append([lab, sig(bb), sig(cc), sig(cc / C0), "yes" if cc <= TGT else "no"])
# the published model's own cost lines: Kim et al. 2025, accepted copy at OSTI, Fig. 5D (shares of $68.2 per tonne, net of process emissions)
PUB = 68.2
PAP = {"heat exchanger capital": 0.59, "fan capital": 0.13, "sorbent bed capital": 0.07, "fan power": 0.11, "heat": 0.09, "other heat": 0.01}
P_CAP = PUB * (PAP["heat exchanger capital"] + PAP["fan capital"] + PAP["sorbent bed capital"])
P_POW = PUB * PAP["fan power"]; P_EL = 30.0                                  # Fig. 5E: electricity at $30 a MWh
P_REPRICE = P_POW * (D["p"] / P_EL - 1)
P_COMP = D["comp"] * D["p"]                                                  # not in the paper
P_UPKEEP = D["om"] * D["mc"] * P_CAP / CAPF                                   # not listed in the paper
cg = sum(plant(D)[0][:12]) / D["u"]; LAND_G = plant(D)[0][7] / D["u"]
L_, n_ = plant(D); NARROW = {k: v[1] for k, v in I.items() if v[4] != "N"}
def paper_case(lab, gross_lines, over=None):
    kk = gross_lines / cg; pb = (sum(L_[:12]) * kk + sum(L_[12:])) / n_; pc = simulate(n=NS, capk=kk, over=over)["e"]
    tests.append([lab, sig(pb), sig(pc), sig(pc / C0), "yes" if pc <= TGT else "no"]); return pb
# no row without compression and upkeep: the storage price here does not carry compression (charged in the capture lines), and a plant needs upkeep
PB2 = paper_case("the paper's lines repriced, plus compression, upkeep and land", PUB + P_REPRICE + P_COMP + P_UPKEEP + LAND_G)
paper_case("the same, only korea_s20's risks left in (paper's lines with compression and upkeep)", PUB + P_REPRICE + P_COMP + P_UPKEEP + LAND_G, NARROW)
lo, hi = 0.0, 1.0
for _ in range(16):
    m_ = (lo + hi) / 2; lo, hi = (m_, hi) if simulate(n=10_000, capk=m_)["e"] <= TGT else (lo, m_)
NEEDCAP = lo * cg
tests.append(["capture lines may cost, $ per gross t, for (c) = 194", sig(NEEDCAP), "", "", ""]); tests.append(["capture lines here, $ per gross t", sig(cg), "", "", ""])
write("tests.csv", ["case", "if_it_works", "steady_expected", "share_of_C0", "passes"], tests)

# ------------------------------------------------------------------ walks
G = lambda L, *ix: sum(L[i] for i in ix)
nf = n_ / D["u"]
walk = [["published", "modeled capture cost, Zeolite 13X", sig(PUB), sig(PUB), "S"]]
r = PUB
for lab, v, tg in (("electricity at $128 a MWh instead of $30, on the paper's own fan energy", P_REPRICE, "D on S"), ("CO2 compression to store pressure (not in the paper)", P_COMP, "D on A"), ("upkeep at korea_t3's rate (not listed in the paper)", P_UPKEEP, "D on N")):
    r += v; walk.append(["published", lab, sig(v), sig(r), tg])
walk.append(["published", "per net tonne: losses and carbon of the power here", sig(r / nf - r), sig(r / nf), "D"]); r /= nf
for lab, v, tg in (("transport and storage in Korea", bl[12], "N"), ("monitoring", bl[13], "N"), ("land", bl[7], "N")):
    r += v; walk.append(["published", lab, sig(v), sig(r), tg])
capl = [("plant capital", sum(bl[:5]) - P_CAP / nf), ("power", bl[8] + bl[9] - (P_POW + P_REPRICE + P_COMP) / nf), ("upkeep, labor, tax", bl[6] - P_UPKEEP / nf),
        ("zeolite", bl[10]), ("heat (the paper's; this design buys none)", -PUB * (PAP["heat"] + PAP["other heat"]) / nf)]
v = sum(x for _, x in capl); r += v
walk.append(["published", "this design above the paper's lines: " + "; ".join(f"{n} {sig(x)}" for n, x in capl), sig(v), sig(r), "A, D on S"])
mid = lambda q: (q[1],) * 3
base = {k: mid(v) for k, v in MATURE.items()}; ov = {k: mid(v[:3]) for k, v in I.items()}; o, mo, cl = [], (0., 0., 0.), 0.0
run = lambda: simulate(over=ov, base=base, out=o, mon=mo, close=cl, n=NS)["e"]
last = run(); steps = []
for lab, kb, ki in (("plant cost: spread of sites and of where learning ends", ("mc", "om"), ("K_con", "K_vac", "K_rest", "p_bed", "spare", "p_wheel", "K_lng")),
                    ("output, capture share, pressure and energy use", ("u", "em"), ("capture", "dp_rest", "fan_eff", "vac", "comp", "aux")), ("power price and grid carbon", ("p", "c"), ()),
                    ("price of the cold and how much is needed", (), ("p_cold", "wheel_eff", "resub", "q_sorb", "cold_use", "cold_low")), ("zeolite life, land, monitoring and storage prices", (), ("sorb", "land", "mrv", "put")),
                    ("typhoon, store and LNG outages", (), ()), ("monitoring credit withheld", (), ()), ("5 % of plants close early", (), ())):
    for q in kb: base[q] = MATURE[q]
    for q in ki: ov[q] = I[q][:3]
    if lab.startswith("typhoon"): o = OUT
    if lab.startswith("monitoring"): mo = MON
    if lab.startswith("5 %"): cl = CLOSE
    e = run(); steps.append([lab, e - last, e]); last = e
for lab, dv, e in steps: walk.append(["published", "risk: " + lab, sig(dv), sig(e), "A"])
# from the study's rough triage: (b) 220, (c) 286 with the exchanger free, ratio 1.3
b0, c0_ = TV["pebble beds, wheel and LNG loop free"]
walk += [["triage", "rough (c), exchanger free", "286", "286", "rough, unchecked"], ["triage", "the same plant here, beds, wheel and loop free: dearer power, contactor and land", sig(c0_ - 286), sig(c0_), "D"],
         ["triage", "pebble beds, drying wheel and LNG loop paid for", sig(S["e"] - c0_), sig(S["e"]), "A"]]
write("walk.csv", ["from", "step", "change", "usd_per_net_t", "tag"], walk)

# the published model's own physics, beside this one's
imp = [["paper: t LNG per t CO2 with no cold recovery / with 0.9 recovery", "328", "30.1"], ["paper: LNG cold, GJ/t (290.4 GJ over 327.9 t)", sig(290.4 / 327.9), ""], ["paper: fan power, MWh/t (11 % of $68.2 at $30 a MWh)", sig(P_POW / P_EL), ""],
       ["power bill here, $ per gross t, if it works", sig((PH["fan"] + D["vac"] + D["comp"] + D["aux"]) * 128), ""],
       ["world CO2 at this design's LNG use, all of 2025 trade (437 Mt) / 700 Mt", sig(437 * SPARE / PH["lng"]), sig(700 * SPARE / PH["lng"])],
       ["14 doublings from one 5,000 t/y plant, Mt/y", sig(5000 * 2 ** 14 / 1e6), ""],
       ["heat to cool the air for one tonne, GJ", sig(PH["air"] * CP * (TM - TC) / 1000), ""], ["LNG for it with no cold recovery, t", sig(PH["air"] * CP * (TM - TC) / 1000 / (QLNG * D["cold_use"])), ""],
       ["with no drying wheel: t LNG per t CO2, August / year", sig(NW_AUG), sig(NW_AVG)], ["plate area at 3 K and 40 W/m2K, m2 per yearly t", sig(ph_plate), ""],
       ["KOGAS value of the cold, $ per t LNG (KRW 200 billion on its 2025 send-out, 1,400 won)", sig(2e11 / 1400 / (site["KOGAS, five terminals"]["yr"] * 1e6)), ""]]
write("physics.csv", ["item", "value_or_low", "high"], [[k, sig(v), ""] for k, v in (("air, t per t CO2", PH["air"]), ("air, million m3", PH["air"] / 1200), ("bed recovery of cold", PH["eff"]), ("bed pressure drop each way, Pa", PH["pd"]),
      ("fan power, MWh/t", PH["fan"]), ("all power, MWh/t", PH["fan"] + D["vac"] + D["comp"] + D["aux"]), ("cold needed at -78 C, GJ/t", PH["low"]), ("frost load, GJ/t", PH["wet"]), ("t LNG per t CO2, central", PH["lng"]),
      ("t LNG per t CO2, mean of draws", S["lng"]), ("bed volume in use, m3 per yearly t", PH["vol"]), ("LNG cold, GJ/t", QLNG), ("installed capital, $ per yearly gross t", sum(plant(D)[0][:5]) / CAPF), ("net t per gross t, if it works", nf))]
      + imp + [["bed chosen: speed m/s / depth m", str(VEL), str(DEP)]])

# ------------------------------------------------------------------ outputs
GR = [("plant capital (incl. closed plants)", (0, 1, 2, 3, 4, 5), 60), ("upkeep, labor, land", (6, 7), 25), ("heat or cold", (11,), 20), ("electricity", (8, 9), 45), ("zeolite", (10,), 15), ("storage and transport", (12,), 25), ("monitoring", (13,), 4)]
tree = [[n, al_, sig(G(al, *ix)), sig(G(bl, *ix)), sig(G(S["lines"], *ix))] for n, ix, al_ in GR] + [["total", 194, sig(a_), sig(b), sig(S["e"])]]
tree += [["detail: " + n, "", sig(al[i]), sig(bl[i]), sig(S["lines"][i])] for i, n in enumerate(LINES)]
write("cost_tree.csv", ["line", "may_cost_at_20pct", "floor", "if_it_works", "steady_expected"], tree)
q = lambda x: sig(x / C0)
inc = site["Incheon"]["net"] * 1e6
DN = "LNG-cold zeolite at the Incheon terminal, shared Korean offshore store"
PL = "about 14 doublings of capital at 8 % a doubling, as the amine modules of korea_s20 (more than the world's LNG cold could host), plus a store in operation"
write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","),
      [["korea", "Incheon LNG terminal, Korea", "A (paper)", "969", sig(TGT), DN, PL, sig(a_), sig(b), sig(S["e"]), sig(road), sig(never), sig(F1["e"]), q(a_), q(b), q(S["e"]), q(road),
        "yes" if S["e"] <= TGT else "no", "yes" if road <= TGT else "no", sig(inc), "plant capital with upkeep; power for fans; storage"]])
write("results.csv", ["item", "value"], [["floor", sig(a_)], ["if it works", sig(b)], ["steady expected", sig(S["e"])], ["p10", sig(S["p10"])], ["p90", sig(S["p90"])], ["share of draws at target", sig(S["hit"])], ["expected with the road", sig(road)],
      ["chance this state is never reached", sig(never)], ["first plant, if it works", sig(fw)], ["first plant, expected", sig(F1["e"])], ["steady expected, shipped abroad", sig(SH["e"])], ["miss, $", sig(S["e"] - TGT)]])
write("inputs.csv", ["input", "low", "mode", "high", "best_end", "tag", "meaning"], [[k, *map(sig, v[:3]), v[3], v[4], v[5]] for k, v in I.items()] + [["mature " + k, *map(sig, v), "", "N", "korea_t3"] for k, v in MATURE.items()]
      + [["outage: " + n, *map(sig, v), "", "A", "share of the year"] for n, v in OUT] + [["monitoring credit withheld", "0", "0.02", "0.05", "", "N", "korea_s20"], ["plants closing early", "", "0.05", "", "", "N", "korea_s20"],
         ["losses and embodied carbon", "", "0.05", "", "", "N", "korea_t3"], ["share of a month's cold the plant may plan on", "", "0.5", "", "", "A", ""], ["LNG cold, GJ per t", "", sig(QLNG), "", "", "D on S", "7.9 Pcal on 39.3 Mt"],
         ["cold already used in the terminals", "", "0.078", "", "", "S", "2013"], ["chance cold zeolite works at a terminal", "", "0.6", "", "", "N", "cells_e20"], ["chance learning gets there", "", "0.75", "", "", "N", "korea_s20"], ["chance of a Korean store", "", "0.5", "", "", "N", "korea_s20"], ["else ships", "", "0.9", "", "", "N", "korea_s20"]])
cols = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
INC = "capital, upkeep, labor, land, power, zeolite, cold, compression, transport, storage, monitoring, net factor"
write("ledger.csv", cols, [["dac_lngcold_s20", v + ": " + n, "model", 2025, "", "", sig(x), sig(lo_), "A", sig(mt), INC, ("PAPER CASE: " if x <= 100 else "") + "site, consent of the terminal, a usable store, any operation", "plant capital; fan power; storage", "korea_t3;korea_s20;sfoc_brief;kiche_cold;wiki_incheon", "A,D,N,S"]
      for v, n, x, lo_, mt in (("floor (T3)", DN, a_, a_, inc / 1e6), ("if it works (T3)", DN, b, a_, inc / 1e6), ("steady expected (S20)", DN, S["e"], a_, inc / 1e6), ("expected (E20)", DN, road, a_, inc / 1e6), ("current cost (T3)", "hydroxide model plant, as designed", C0, 859, 0.5))])
if __name__ == "__main__":
    for f in ("results", "cost_tree", "physics", "tests", "walk", "sites", "sizing"):
        print("==", f); print(open(os.path.join(HERE, f + ".csv"), encoding="utf-8").read())
    print([(round(x), v, l) for x, v, l in scan[:4]])
