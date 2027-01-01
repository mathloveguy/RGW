#!/usr/bin/env python3
"""Composite air-capture machines: the best checked element of each T3 note, put together where they fit.
AI desk model; nothing measured; no expert review. Standard library, deterministic (seed 20261231).
2025 USD per net tonne, class A, capital at 7.5 % a year, no credits or revenue.
The cost functions are those of the sibling notes, read by relative path and run with their file output sent to a
temporary directory, so no sibling folder is written to.
Tags: S source opened, U search summary, D derived, A judged, N sibling note."""
import csv, math, os, random, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES", os.path.join(HERE, ".."))
SEED, N = 20261231, 200_000
TMP = tempfile.mkdtemp()
os.environ["ROUTES"] = ROUTES

def load(note, stop=None):
    src = open(os.path.join(ROUTES, note, note + ".py"), encoding="utf-8").read()
    if stop:
        i = src.index(stop); src = src[:i]
    ns = {"__name__": "sibling", "__file__": os.path.join(TMP, note + ".py")}
    exec(compile(src, note, "exec"), ns)
    return ns

geo = load("geo_basalt_t3", "\nR = {}\n")
spec = load("spec_t3", "\n# screening table")
china = load("china_t3", "\nRES = {}\n")
gulf = load("gulf_t3", "\nRES = {}\n")
desert = load("desert_t3")
cold = load("cold_wind_t3", "\n# ---------------- draws")
shutil.rmtree(TMP)
sig = gulf["sig"]

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
def read(note, name):
    with open(os.path.join(ROUTES, note, name), newline="") as f: return list(csv.DictReader(f))
mean = lambda t: sum(t) / 3
scale = lambda t, f: tuple(x * f for x in t)

COMMON = {r["situation"]: r for r in read("baseline_t3", "common_c0.csv")}
def c0(s): return float(COMMON[s]["C0_middle"]), float(COMMON[s]["C0_low"])
ORDOS = (china["C0"]["ordos"]["mid"], china["C0"]["ordos"]["low"])     # hydroxide copy, 661: china_t3's harder baseline; common table has 788 for a sorbent plant
PLACE = {"iceland": ("Hellisheidi, Iceland",) + c0("iceland"), "kenya": ("Olkaria, Kenya",) + c0("kenya"), "ordos": ("Ordos, Inner Mongolia",) + ORDOS,
         "permian": ("Ector County, Texas",) + c0("permian"), "oman": ("Interior Oman",) + c0("oman")}

# ------------------------------------------------ elements shared by composites
SHARE, PRICE, FREIGHT, DUTY_US = (0.4, 0.5, 0.6), china["DES"]["CF"]["loc"], (0.08, 0.12, 0.25), (0.15, 0.30, 0.50)   # A, N, A, A on U
def shipped(fr):
    """Installed-cost factor for goods made in Chinese factories and erected elsewhere: (best, central, worst, mean)."""
    b = SHARE[2] * PRICE[0] * (1 + fr[0]) + 1 - SHARE[2]; m = SHARE[1] * PRICE[1] * (1 + fr[1]) + 1 - SHARE[1]; w = SHARE[0] * PRICE[2] * (1 + fr[2]) + 1 - SHARE[0]
    return b, m, w, (b + m + w) / 3
SHIP, SHIP_US = shipped(FREIGHT), shipped(DUTY_US)
P_PRICE = 0.30                                   # chance that the factory price does not materialise abroad or at all [A]
CH = dict(nets=0.40, brine=geo["D"]["L"]["dead"], wind=1 - 0.50, hyd=gulf["DES"]["PH"]["dead1"], module=china["DES"]["CF"]["dead1"],
          wasteheat=gulf["DES"]["GA"]["dead1"], host=0.30, sheets=0.65, store=1 - (1 - china["DES"]["IG"]["dead1"]) / (1 - china["DES"]["CG"]["dead1"]))

def states(names, rho=0.5):
    """Shares of draws by the set of failed elements; normal copula."""
    rng = random.Random(SEED + 3); nd = {}
    inv = {n: _probit(CH[n]) for n in names}
    a, b = math.sqrt(rho), math.sqrt(1 - rho)
    for _ in range(N):
        z = rng.gauss(0, 1)
        k = tuple(n for n in names if a * z + b * rng.gauss(0, 1) < inv[n])
        nd[k] = nd.get(k, 0) + 1
    return {k: v / N for k, v in nd.items()}
def _probit(p):
    lo, hi = -8.0, 8.0
    for _ in range(80):
        m = (lo + hi) / 2
        if 0.5 * (1 + math.erf(m / math.sqrt(2))) < p: lo = m
        else: hi = m
    return lo
def p_any(names): return 1 - states(names).get((), 0.0)
def p_indep(names):
    q = 1.0
    for n in names: q *= 1 - CH[n]
    return 1 - q
def p_tied(names): return max(CH[n] for n in names)

def physics_floor(power, store, mrv):
    """Recipe of cold_wind_t3 and china_t3: reversible work 205 kWh, $100 of equipment at material cost, 1 kg sorbent, 2 % upkeep [N]."""
    return (100 * gulf["CAPF"] + 2 + 0.95 * (0.205 * power + 5 + store)) / (0.95 * 0.97) + mrv

GROUP = ("equipment capital", "upkeep and staff", "sorbent, nets, chemicals", "electricity", "heat or kiln gas", "water", "transport and storage", "monitoring")
OUT, STEPS, CHECK = {}, [], []

# ------------------------------------------------ C1 wet nets on brine
g0 = geo["plant"]; STAFF = {"v": None, "x": 1.0}
def g_plant(d, dead=False, spent=1.0, f0=0.05):
    L, n = g0(d, dead, spent, f0)
    if STAFF["v"] is not None and not dead: L[1] += STAFF["v"]
    return L, n
geo["plant"] = g_plant
FLUX = lambda T: 1.3e-5 * (8 / 1.3) ** ((T + 5) / 50)           # mol/m2/s, 1 M sarcosinate, log-interpolated as geo_basalt_t3 [D on S]
Q = {i[0]: i for i in spec["C_items"]}
net_m2, net_p = Q["wet net, m2"][2], Q["wet net, m2"][5]
AREA = {"Iceland": 1.0, "Kenya": 2.0e-5 / (FLUX(17) * 0.80)}     # Olkaria about 17 C and 0.80 atm at 2,000 m [A]; spec_t3 uses 2.0e-5 at 5 C
rng = random.Random(SEED + 1)
pr = sorted(rng.triangular(50, 250, 95) * rng.triangular(1, 6, 2) for _ in range(N))      # spec_t3 drawC area x price
NET_LO, NET_HI, NET_MEAN = pr[N // 100], pr[99 * N // 100], sum(pr) / N
def c1_design(site, f):
    r = AREA[site]; L = geo["D"]["L"]; other = Q["basins, pumps, pipe"][2] * Q["basins, pumps, pipe"][5] + Q["sorbent fill, kg"][2] * Q["sorbent fill, kg"][5]
    mode = net_m2 * net_p * r + other
    hi = 3 * (NET_MEAN * r + 100 + 80) - mode - (NET_LO * r + 40 + 80)           # keeps the mean of spec_t3's draws
    rep = Q["nets replaced every 8 and 4 years, m2/y"][2]; sol = Q["solution lost, kg"][2] * Q["solution lost, kg"][5]
    return dict(name="nets", Kc=(NET_LO * r + 120, mode, hi), Kr=scale(L["Kr"], f), Kh=scale(L["Kh"], f), Kx=scale(L["Kx"], f), el=(150, 250, 600), heat=L["heat"],
                cons=(0.5 * rep * r + 4, rep * r + sol, 3 * rep * r + 80), wt=(1, 1, 1), dead=0)
OM1 = (0.02, 0.03, 0.04)                                          # upkeep without staff, baseline_t3 [N]; staff apart as spec_t3
def c1_eval(site, f_c, f_m, pd):
    k = site.lower()
    staff = (20.0, 26.7) if site == "Iceland" else (10.0, 13.3)   # spec_t3 $20 (10-50); Kenya half of it for local pay [A]
    com = dict(geo["COM"]); geo["COM"]["om"] = OM1; r = {}
    for tag, f, mat, st in (("works", f_c, geo["MAT"], staff[0]), ("works1", 1.0, dict(mc=(1.2, 2.27, 3.19), delay=(0, 0, 0), u=(0.9, 0.9, 0.9)), staff[0])):
        geo["D"]["N"] = c1_design(site, f); STAFF["v"] = st
        r[tag], r[tag + "_net"] = geo["point"]("N", site, mat, 1)
    STAFF["v"] = staff[1]; geo["C0"] = {site: (1, 1, 1)}
    geo["D"]["N"] = c1_design(site, f_m); m1 = geo["sim"]("N", site, geo["MAT"], 0.02)
    geo["D"]["N"] = c1_design(site, 1.0); m2 = geo["sim"]("N", site, geo["MAT"], 0.02)
    r["mature"] = (1 - P_PRICE) * m1["e"] + P_PRICE * m2["e"]; r["p10"], r["p90"] = m1["p10"], m2["p90"]
    r["first"] = {t: geo["sim"]("N", site, geo["FIRST"], p)["e"] for t, p in pd.items()}
    d = c1_design(site, f_c); r["K"] = sum(d[x][1] for x in ("Kc", "Kr", "Kh", "Kx")) + (geo["SITE"][site]["kc"] - 1) * d["Kc"][1]
    STAFF["v"] = None; geo["COM"].update(com)
    return r
def geo_lines(L): return [L[0], L[1], L[2], L[3], L[4], L[7], L[5], L[6]]
def pds(names): return {"tied 0.5": p_any(names), "independent": p_indep(names), "fully tied": p_tied(names)}

GS = {}
for site in ("Iceland", "Kenya"):
    geo["C0"] = {site: (1, 1, 1)}
    for k in ("L", "G"): GS[site, k] = (sum(geo["point"](k, site, geo["MAT"], 1)[0]), geo["sim"](k, site, geo["MAT"], 0.02)["e"])
    CHECK.append(["geo_basalt_t3 L " + site + ", mature works / expected", sig(GS[site, "L"][0]) + " / " + sig(GS[site, "L"][1]), {"Iceland": "236 / 333", "Kenya": "283 / 401"}[site]])
CHECK.append(["spec_t3 C Iceland, mature works", sig(spec["cS"][1][2]), "212"])
def programme(names, good, rule):
    """Mature, every element's chance counted: failed states cost what the fallback design costs."""
    return sum(s * (good if not k else rule(k)) for k, s in states(names).items())
for site, key, el in (("Iceland", "iceland", ("nets", "brine")), ("Kenya", "kenya", ("nets", "brine", "store"))):
    r = c1_eval(site, SHIP[1], SHIP[3], pds(el))
    Lm, Gm = GS[site, "L"][1], GS[site, "G"][1]
    rule = lambda k: (r["mature"] if k == ("store",) else Gm if "brine" in k else Lm) + (45 if "store" in k else 0)   # no basalt store: $60 as the worst Kenyan store [N], 38 dearer per t stored
    r["prog"] = programme(el, r["mature"], rule)
    r.update(floor=sum(geo["commodity_floor"](site)), lines=geo_lines(r["works"]), w=sum(r["works"]), w1=sum(r["works1"]), el=el, place=key, name="C1 wet nets on brine, factory-built release plant", size=0.1, capnet=r["K"] / r["works_net"] * 0.9 / 0.9)
    OUT["C1 " + key] = r
    L = geo["point"]("L", site, geo["MAT"], 1)[0]
    a = c1_eval(site, 1.0, 1.0, {})
    STEPS += [["C1", key, "best tower design of geo_basalt_t3", sig(sum(L))], ["C1", key, "nets in the wind instead of tower and fans; staff counted apart", sig(sum(a["works"]))],
              ["C1", key, "release plant and compressor from Chinese factories, shipped", sig(r["w"])]]

# ------------------------------------------------ C2 factory amine boxes on waste heat (china_t3 plant function; heat enters its fuel line, no fuel carbon)
CF, GA = china["DES"]["CF"], gulf["DES"]["GA"]
K2HEAT = (1, 4, 11)                                               # $/GJ, korea_t3 [N]
c2 = dict(CF, el=GA["el"], fuel=scale(GA["heat"], 1.15), ef=(0, 0, 0), fuel_p=K2HEAT)
def ch_exp(a):
    good = china["simulate"](a, False); bad = china["simulate"](dict(a, loc=(0.65, 0.85, 1.0)), False)
    return (1 - P_PRICE) * good["e"] + P_PRICE * bad["e"], good["p10"], bad["p90"]
fx = china["fixed"](c2, "central"); w, wl = china["point"](fx)
el = ("module", "host")
r = dict(w=w, lines=[wl[0], wl[2], wl[5], wl[4], wl[3], 0.0, wl[6], wl[7]], w1=china["point"](china["fixed"](c2, "central", True))[0])
r["mature"], r["p10"], r["p90"] = ch_exp(c2)
r["first"] = {t: china["simulate"](dict(c2, dead1=p), True)["e"] for t, p in pds(el).items()}
cf_m, cg_m = ch_exp(CF)[0], china["simulate"](china["DES"]["CG"], False)["e"]
r["prog"] = programme(el, r["mature"], lambda k: cf_m if k == ("host",) else cg_m)
r["K"] = (fx["Kc"] + fx["Kr"] + fx["Kx"]) * fx["loc"]
r.update(floor=physics_floor(35, 5, 1.9), el=el, place="ordos", name="C2 factory amine boxes on waste heat", size=1, capnet=r["K"] / china["plant"](fx)[1])
OUT["C2 ordos"] = r
cfw = china["point"](china["fixed"](CF, "central"))[0]
CHECK.append(["china_t3 CF Ordos, mature works", sig(cfw), "231"])
STEPS += [["C2", "ordos", "factory modules of china_t3 (heat pump)", sig(cfw)], ["C2", "ordos", "waste heat instead of the heat pump", sig(w)]]

# ------------------------------------------------ C3 wind-fed hydroxide hub (gulf_t3 plant function)
PH, WK = gulf["DES"]["PH"], cold["DS"]["WK"]
DS0 = desert["SITE0"]["oman"]
LOCAL = {"permian": {}, "oman": dict(gas_p=DS0["gas"], put=scale(desert["STORE"]["oman"], 10 / 12), wat=tuple(a * b for a, b in zip(DS0["wt"], DS0["wp"])))}
PWR = {"permian": None, "oman": dict(p=DS0["power"], c=(0.02, 0.10, 0.37))}
def hub(place, wind, f, over=None):
    a = dict(PH, **LOCAL[place])
    if wind: a.update(Kc=WK["Kc"], el=WK["el"])
    a.update(Kc=scale(a["Kc"], f), Kr=scale(a["Kr"], f), Kx=scale(a["Kx"], f)); a.update(over or {})
    return a
def with_prices(place, fn):
    keep = [dict(gulf["MATURE"]), dict(gulf["FIRST"])]
    if PWR[place]: gulf["MATURE"].update(PWR[place]); gulf["FIRST"].update(PWR[place])
    out = fn(); gulf["MATURE"].update(keep[0]); gulf["FIRST"].update(keep[1])
    return out
def hub_point(place, a): return with_prices(place, lambda: gulf["point"](a, gulf["fixed"](a, "central")))
def hub_sim(place, a, first=False):
    gulf["DES"]["X"] = a
    return with_prices(place, lambda: gulf["simulate"]("X", first))
HUBF = {}
for place, sh, el in (("permian", SHIP_US, ("wind", "hyd")), ("oman", SHIP, ("wind", "hyd", "store"))):
    a = hub(place, True, sh[1]); w, wl = hub_point(place, a)
    r = dict(w=w, lines=[wl[0], wl[2], wl[6], wl[5], wl[3], wl[7], wl[8], wl[9]])
    def first_works():
        d = gulf["fixed"](hub(place, True, 1.0), "central"); F = gulf["FIRST"]
        d.update(sc=1.0, mrv=2.7, p=F["p"][1], c=F["c"][1], om=F["om"][1], mc=F["mc"][1], put=d["put"] * 1.2)
        return gulf["point"](hub(place, True, 1.0), d)[0]
    r["w1"] = with_prices(place, first_works)
    mix = lambda wind: (1 - P_PRICE) * hub_sim(place, hub(place, wind, sh[3]))["e"] + P_PRICE * hub_sim(place, hub(place, wind, 1.0))["e"]
    r["mature"] = mix(True); HUBF[place] = mix(False)
    r["p10"], r["p90"] = hub_sim(place, hub(place, True, sh[3]))["p10"], hub_sim(place, hub(place, True, 1.0))["p90"]
    one = dict(sc=(1, 1, 1), put=scale(hub(place, True, 1)["put"], 1.2), mrv=(1.9, 2.7, 4.4))
    r["first"] = {t: hub_sim(place, hub(place, True, 1.0, dict(one, dead1=p)), True)["e"] for t, p in pds(el).items()}
    tech = tuple(e for e in el if e != "hyd")                     # 0.15 is a plant's own risk, kept as 2 % in a mature plant
    r["prog"] = programme(tech, r["mature"], lambda k: (HUBF[place] if "wind" in k else r["mature"]) + (48 if "store" in k else 0))   # $60 store instead of $25, 1.28 t stored, net 0.93
    fx = with_prices(place, lambda: gulf["fixed"](a, "central")); r["K"] = fx["Kc"] + (fx["Kr"] + fx["Kx"]) * fx["sc"]
    r.update(floor=physics_floor(20, 5, 1.0) if place == "permian" else physics_floor(10, 12, 1.0), el=el, place=place, name="C3 wind-fed hydroxide hub, factory-built plant", size=5, capnet=r["K"] / with_prices(place, lambda: gulf["plant"](a, fx)[1]))
    OUT["C3 " + place] = r
    p0 = hub_point(place, hub(place, False, 1.0))[0]
    STEPS += [["C3", place, "5 Mt hydroxide hub of gulf_t3 at local prices", sig(p0)], ["C3", place, "wind contactor instead of fans and shell", sig(hub_point(place, hub(place, True, 1.0))[0])],
              ["C3", place, "plant from Chinese factories, shipped", sig(w)]]
    if place == "permian":
        CHECK.append(["gulf_t3 PH Permian, mature works", sig(p0), "199"])
        PH_E = hub_sim(place, hub(place, False, 1.0))["e"]; CHECK.append(["gulf_t3 PH Permian, mature expected", sig(PH_E), "236"])

# ------------------------------------------------ C4 dry sheets, factory-made, at a hub (desert_t3 d2)
def sheets(f, hubbed, resin):
    def fin(s):
        d = dict(desert["d2_inputs"](s)); sc = gulf["SCALE"] if hubbed else (1, 1, 1)
        d["sheet"] = scale(d["sheet"], f); d["rel"] = tuple(x * f * y for x, y in zip(d["rel"], sc)); d["resin"] = scale(d["resin"], resin)
        if hubbed: d["store"] = scale(d["store"], 10 / 12)
        return d
    return fin
OVER = desert["DESIGNS"]["D2 wet-release sheets into rock"][4]
ev = lambda fin, p: desert["evaluate"]("oman", fin, desert["d2"], p, OVER)
el = ("sheets", "store")
c4, c4m, c4b, c41 = sheets(SHIP[1], True, 0.7), sheets(SHIP[3], True, 0.7), sheets(1.0, True, 1.0), sheets(1.0, False, 1.0)
e0 = ev(c4, 0.0); em, eb = ev(c4m, 0.0), ev(c4b, 0.0)
y = e0["works"][0]; nf = e0["works"][1]; cap = e0["works"][2]
r = dict(w=sum(y.values()), lines=[y["sheets and frames"] + y["release, suction, compressor"], y["labour, upkeep"], y["replacement resin"], y["power"], 0.0, y["water"], y["transport, storage"], y["monitoring, registry"]],
         mature=(1 - P_PRICE) * em["mature"] + P_PRICE * eb["mature"], p10="", p90="", K=cap, capnet=cap / (0.9 * nf))
y1 = ev(c41, 0.0)["works"][0]; r["w1"] = sum(y1.values()) + (OVER[1] - 1) * (y1["sheets and frames"] + y1["release, suction, compressor"])
r["first"] = {t: ev(c41, p)["expected"] for t, p in pds(el).items()}
r["prog"] = programme(el, r["mature"], lambda k: (HUBF["oman"] if "sheets" in k else r["mature"]) + (40 if "store" in k else 0))
r.update(floor=physics_floor(10, 12, 2.0), el=el, place="oman", name="C4 dry sheets, factory-made, at a 5 Mt hub", size=5)
OUT["C4 oman"] = r
D2W = sum(y1.values()); D2M = ev(c41, 0.65)["mature"]
CHECK.append(["desert_t3 D2 Oman, works / mature draws", sig(D2W) + " / " + sig(D2M), "337 / 535"])
pt4 = lambda fin: sig(sum(ev(fin, 0.0)["works"][0].values()))
STEPS += [["C4", "oman", "sheets of desert_t3", sig(D2W)], ["C4", "oman", "factory price on sheets, release plant and resin, shipped", pt4(sheets(SHIP[1], False, 0.7))], ["C4", "oman", "5 Mt site shares release plant and store", sig(r["w"])]]

# ------------------------------------------------ single-note comparators (mature works, mature expected, first works, first expected)
SINGLE = {"iceland": ("spec_t3 wet nets", 212, 351, 288, 729), "kenya": ("geo_basalt_t3 tower", 283, 401, 473, 1260), "ordos": ("china_t3 modules", 231, 287, 541, 1390),
          "permian": ("gulf_t3 hub", 199, 236, 507, 809), "oman": ("desert_t3 sheets", 337, 535, "", 1300)}
IS2 = ("geo_basalt_t3 tower", 236, 333, 420, 1160)

# installed plant a 3 % machine may cost, arithmetic of spec_t3 / limits_t3 (energy 473 kWh at $12.9, storage, staff)
other = spec["energy"] + spec["store"] + spec["fixed"]
allow = lambda c: max((0.03 * c * 0.967 - other) / 0.1055, 0)

RH = "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(",")
with open(os.path.join(ROUTES, "buydown_e20", "path.csv"), newline="") as f: PATH = [float(x["expected_cost"]) for x in csv.DictReader(f)]
def doublings(first, mature):
    t = PATH[0] * mature / first
    for i in range(14):
        if PATH[i] >= t >= PATH[i + 1]: return i + (PATH[i] - t) / (PATH[i] - PATH[i + 1])
    return None
for s_ in ("Iceland", "Kenya"):
    d_ = c1_design(s_, 1.0); OUT["C1 " + s_.lower()]["K1"] = 2.27 * (sum(d_[x][1] for x in ("Kc", "Kr", "Kh", "Kx")) + (geo["SITE"][s_]["kc"] - 1) * d_["Kc"][1])
OUT["C2 ordos"]["K1"] = china["FIRSTCAP"]["Kc"][1] * china["FIRSTCAP"]["loc"][1]
for k in ("C3 permian", "C3 oman"): OUT[k]["K1"] = gulf["FIRST"]["mc"][1] * (WK["Kc"][1] + PH["Kr"][1] + PH["Kx"][1])
OUT["C4 oman"]["K1"] = OVER[1] * ev(c41, 0.0)["works"][2]

# ------------------------------------------------ tests on the mature, if-it-works figure
SENS = []
def test(k, what, v): SENS.append([k, what, sig(v), sig(100 * v / PLACE[OUT[k]["place"]][1])])
STAFFN = {"C1 iceland": 20 / 0.84, "C1 kenya": 10 / 0.82}
for k, r in OUT.items():
    eq = r["lines"][0] + r["lines"][1] - STAFFN.get(k, 0) - (10 / 0.9 if k == "C4 oman" else 0)
    test(k, "as stated", r["w"])
    test(k, "equipment at twice the price", r["w"] + eq)
    test(k, "no learning: first-plant capital, all else mature", r["w"] + eq * (r["K1"] / r["K"] - 1))
    test(k, "equipment and its upkeep free", r["w"] - eq)
    test(k, "equipment free and every other line halved", (r["w"] - eq) / 2)
i_ = GROUP.index("heat or kiln gas"); r = OUT["C1 iceland"]
test("C1 iceland", "heat need 1.5 MWh as spec_t3, instead of 2.8", r["w"] - r["lines"][i_] * (1 - 1.5 / 2.8))
for place in ("permian", "oman"):
    a = hub(place, True, (SHIP_US if place == "permian" else SHIP)[1])
    test("C3 " + place, "output 0.78 of nameplate for calm hours (cold_wind_t3's figure for dry wind frames)", with_prices(place, lambda: gulf["point"](a, dict(gulf["fixed"](a, "central"), u=0.78)))[0])
    test("C3 " + place, "no 5 Mt discount on plant", with_prices(place, lambda: gulf["point"](a, dict(gulf["fixed"](a, "central"), sc=1.0)))[0])
test("C2 ordos", "heat free", china["point"](dict(china["fixed"](c2, "central"), fuel_p=0))[0])
test("C2 ordos", "heat at $9.2 per GJ, korea_t3's one documented steam price", china["point"](dict(china["fixed"](c2, "central"), fuel_p=9.2))[0])
with open(os.path.join(ROUTES, "baseline_t3", "trees.csv"), newline="") as f:
    BUILT = sum(float(x["usd_per_net_t"]) for x in csv.DictReader(f) if x["plant"].startswith("STRATOS") and (x["line"].startswith("capital") or x["line"].startswith("upkeep")))
cT = PLACE["permian"][1]; cT2 = cT - (1 - SHIP_US[1]) * BUILT
wp = lambda wind, f, u=None: with_prices("permian", lambda: gulf["point"](hub("permian", wind, f), dict(gulf["fixed"](hub("permian", wind, f), "central"), **({"u": u} if u else {})))[0])
TX = [["single hub of gulf_t3", wp(False, 1.0), cT], ["wind contactor, output as the fan plant", wp(True, 1.0), cT], ["wind contactor, output 0.78 for calm hours", wp(True, 1.0, 0.78), cT],
      ["factory plant only, with fans", wp(False, SHIP_US[1]), cT], ["both (the composite)", wp(True, SHIP_US[1]), cT], ["both, and today's plant buys at the same factory price", wp(True, SHIP_US[1]), cT2],
      ["factory plant only, and today's plant the same", wp(False, SHIP_US[1]), cT2]]
write("texas_gain.csv", ["case", "usd_per_net_t_works_mature", "current_cost_used", "pct"], [[a, sig(b), sig(c), sig(100 * b / c)] for a, b, c in TX])
write("sensitivity.csv", ["composite", "test", "usd_per_net_t", "pct_of_C0"], SENS)
FRONT = (0.10, 0.21)                                              # m2 of opening per yearly tonne, cold_wind_t3 wind_through [N]

ratios, res, lines, cap, comp, fail, mat, led = [], [], [], [], [], [], [], []
yes = lambda v, c: "yes" if v <= 0.03 * c else "no"
for k, r in OUT.items():
    pl, c, lo = PLACE[r["place"]]; e1 = r["first"]["tied 0.5"]; s = SINGLE[r["place"]]
    order = sorted(zip(r["lines"], GROUP), reverse=True); lim = "; ".join(n for _, n in order[:2])
    n = doublings(e1, r["mature"]); plants = (sig(2 ** n - 1) if r["size"] == 0.1 else sig(0.55 * (2 ** n - 1) / 0.5)) if n else ("over 16000" if r["size"] == 0.1 else "over 18000")
    for m, wv, ev_ in (("mature (n in maturity.csv), all elements work", r["w"], r["mature"]), ("mature, every element's chance counted", r["w"], r["prog"]), ("first plant", r["w1"], e1)):
        ratios.append([r["place"], pl, "A", sig(c), sig(lo), "common_c0.csv" if r["place"] != "ordos" else "china_t3 hydroxide copy; common_c0.csv has 788 (sorbent plant)", sig(0.03 * c), r["name"], m, sig(r["floor"]), sig(wv), sig(ev_),
                       sig(r["floor"] / c), sig(wv / c), sig(ev_ / c), yes(wv, c), yes(ev_, c), lim])
    res.append([k, pl, sig(c), sig(0.03 * c)] + [x for v in (r["floor"], r["w"], r["mature"], r["prog"], r["w1"], e1) for x in (sig(v), sig(100 * v / c))] + [sig(r["p10"]) if r["p10"] else "", sig(r["p90"]) if r["p90"] else ""])
    for g, v in zip(GROUP, r["lines"]): lines.append([k, g, sig(v), sig(100 * v / c, 2), "yes" if v > 0.03 * c else "no"])
    lines.append([k, "TOTAL", sig(r["w"]), sig(100 * r["w"] / c, 2), ""])
    cap.append([k, sig(r["K"]), sig(r["capnet"]), sig(allow(c)), sig(r["capnet"] / allow(c), 2)])
    ss = [("single", s)] + ([("second single", IS2)] if r["place"] == "iceland" else [])
    for lab, x in ss:
        comp.append([k, x[0], sig(x[1]), sig(r["w"]), sig(100 * x[1] / c), sig(100 * r["w"] / c), sig(x[2]), sig(r["mature"]), sig(100 * x[2] / c), sig(100 * r["mature"] / c), sig(r["prog"]), x[3], sig(r["w1"]), x[4], sig(e1)])
    pd = pds(r["el"])
    fail.append([k, "; ".join("%s %s" % (e, sig(CH[e], 2)) for e in r["el"])] + [sig(pd[t], 2) for t in ("fully tied", "tied 0.5", "independent")] + [sig(r["first"][t]) for t in ("fully tied", "tied 0.5", "independent")])
    kd = lambda lr: sig(math.log(r["K"] / r["K1"]) / math.log(1 - lr), 2)
    mat.append([k, sig(e1), sig(r["mature"]), sig(n) if n else "beyond 14", plants, r["size"] if r["size"] == 0.1 else 0.5, sig(r["K1"]), sig(r["K"]), kd(0.08), kd(0.15)])
    for var, v in (("floor (T3)", r["floor"]), ("if it works (T3), mature", r["w"]), ("if it works (T3), first plant", r["w1"]), ("expected (E20), mature, all elements work", r["mature"]), ("expected (E20), mature, every element's chance counted", r["prog"]), ("expected (E20), first plant", e1)):
        led.append(["composite air capture (T3), " + pl, var + ": " + r["name"], "AI calculation", 2025, "", "", sig(v), sig(r["floor"]), "A", r["size"], "capital at 7.5 %, upkeep, staff, sorbent, energy, water, compression, transport, storage, monitoring, net factor",
                    ("PAPER CASE: " if v <= 100 else "") + "paper design made from paper designs; no site, owner, permit, host or quotation; nothing measured", lim, "sources.csv;geo_basalt_t3;spec_t3;china_t3;gulf_t3;cold_wind_t3;desert_t3;korea_t3", "N,D,A"])
write("ratios.csv", RH, ratios)
write("results.csv", ["composite", "place", "C0", "target"] + [x for v in ("floor", "works_mature", "expected_mature_all_work", "expected_mature_chances_counted", "works_first", "expected_first") for x in (v, v + "_pct")] + ["mature_p10_price_ok", "mature_p90_price_fails"], res)
write("lines.csv", ["composite", "line", "usd_per_net_t_works_mature", "pct_of_C0", "alone_exceeds_3pct"], lines)
write("capital.csv", ["composite", "installed_usd_per_yearly_t_nameplate", "installed_usd_per_yearly_net_t", "allowed_at_3pct", "times_too_dear"], cap)
write("compare.csv", ["composite", "single_note_design", "single_works", "combo_works", "single_works_pct", "combo_works_pct", "single_expected_mature", "combo_expected_mature_all_work", "single_expected_mature_pct", "combo_expected_mature_pct", "combo_expected_mature_chances_counted", "single_first_works", "combo_first_works", "single_first_expected", "combo_first_expected"], comp)
write("failure.csv", ["composite", "elements_and_chances", "p_fail_fully_tied", "p_fail_tied_0.5", "p_fail_independent", "first_expected_fully_tied", "first_expected_tied_0.5", "first_expected_independent"], fail)
write("maturity.csv", ["composite", "first_expected", "mature_expected", "doublings_on_buydown_path", "plants_before_mature", "plant_size_mt", "first_plant_installed_usd_per_yearly_t", "mature_installed", "capital_doublings_at_8pct", "capital_doublings_at_15pct"], mat)
write("steps.csv", ["composite", "place", "step", "usd_per_net_t_works_mature"], STEPS)
write("import_check.csv", ["sibling figure", "recomputed_here", "in_the_note"], CHECK)
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
write("factors.csv", ["quantity", "value"], [["shipped factory goods, installed-cost factor best / central / worst / mean", " / ".join(sig(x) for x in SHIP)], ["same into the United States", " / ".join(sig(x) for x in SHIP_US)],
      ["net area in Kenya against Iceland", sig(AREA["Kenya"])], ["release heat of 3 M potassium sarcosinate before any water is boiled: 1.5 + 3.68 GJ/t, in MWh", sig(5.18 / 3.6)], ["chance a large undeveloped store fails, implied by china_t3", sig(CH["store"])],
      ["hydroxide hub with fans, factory plant, Oman, mature expected", sig(HUBF["oman"])], ["same, Permian", sig(HUBF["permian"])], ["wall of contactor 20 m high for 5 Mt a year, km, at 0.10 and 0.21 m2 per yearly t", " / ".join(sig(5e6 * x / 20 / 1000) for x in FRONT)],
      ["heat for 1 Mt a year of amine at 11.5 GJ/t, MW", sig(11.5e15 / 3.156e7 / 1e6)],
      ["lines other than plant in the 3 % budget, $ per t", sig(other)]])
if __name__ == "__main__":
    for f in ("import_check", "factors", "results", "steps", "lines", "capital", "compare", "failure", "maturity", "sensitivity"):
        print("==", f); print(open(os.path.join(HERE, f + ".csv")).read())
