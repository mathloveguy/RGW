#!/usr/bin/env python3
"""Olivine rock in the sea (T3, 3 % of current cost). Standard library only, no network, deterministic.
Writes the CSVs beside it. 2025 USD per net tonne of CO2 from air, class A (bicarbonate in the sea)."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
N = 200000
RHO = math.log(1.075)
NOWAIT = False        # set only for the test without the waiting charge
YR = 3.156e7
VM = 4.37e-5          # m3/mol olivine
ROUGH = 5.2           # BET over geometric area, review mean [S]
GROSS = 1.15          # t CO2 per t olivine at 4 mol per mol, Fo92 [S: 1.25 less about 8 %]
SEA = .84             # mol CO2 kept per mol alkalinity, world mean [S]

def out(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
def sf(x, n=3):
    if x is None or x == "": return ""
    if x == 0: return "0"
    if math.isinf(x): return "none"
    d = n - 1 - int(math.floor(math.log10(abs(x)))); r = round(x, d)
    return str(int(r)) if d <= 0 else ("%.*f" % (d, r)).rstrip("0").rstrip(".") if "." in "%.*f" % (d, r) else str(r)

# ---------- 1. kinetics ----------
def k_rate(Tc, pH=8.1):                       # Rimstidt 2012 as quoted in the review, pH > 5.6 [S], mol/m2/s on BET area
    return 10 ** (2.34 - .22 * pH - 3179 / (Tc + 273.15))
def shrink(Tc, phi=1.):                       # micrometres of radius a year
    return k_rate(Tc) * ROUGH * VM * YR * 1e6 * phi
def psd(d50, sg=2.7, n=9):                    # lognormal by mass, equal-mass classes
    from statistics import NormalDist
    nd = NormalDist()
    return [d50 * math.exp(nd.inv_cdf((i + .5) / n) * math.log(sg)) for i in range(n)]
def pv_life(L):                               # present value of the uptake of a grain with linear shrinkage and life L years
    if NOWAIT: return frac(L)
    a = RHO * L
    if a < 1e-3: return 1 - a / 4
    # integral of 3/L (1-t/L)^2 exp(-rho t) dt
    return 3 / a * (1 - 2 / a + 2 / a ** 2 - 2 * math.exp(-a) / a ** 2)
def frac(L, H=100.): return 1. if H >= L else 1 - (1 - H / L) ** 3
def grains(d50, v):                           # (share dissolved in 100 years, present value), sieved by class
    ls = [d / 2 / v for d in psd(d50)]
    return sum(frac(L) for L in ls) / len(ls), sum(pv_life(L) for L in ls) / len(ls)

# measured: tank experiment EGUsphere 2026-5968 [S]
LAYER = .15 * (1 - .41) * 2630                # kg of sediment per m2 in the mixed 15 cm
TANK = {"fine, 6 %": (.06, .69, 5.18 - 1.89, (3.28, 5.25), 36., 34.), "fine, 10 %": (.10, .69, 4.76 - 1.89, (4.31, 8.74), 36., 34.),
        "coarse, 10 %": (.10, .83, 3.96 - 1.89, (.40, .65), 38., 158.)}
ev = []
for k, (load, ol, dta, ni, nirock, d50) in TANK.items():
    kg = LAYER * load
    a = dta * 1e-3 / 4 * 145.1 * 365 / (kg * 1000 * ol) * 100
    b = [x / nirock * 365 / (kg * 1000) * 100 for x in ni]
    # predicted first-year loss at 11 C, factor 1
    ls = [d / 2 / shrink(11) for d in psd(d50)]; p = sum(frac(L, 1.) for L in ls) / len(ls) * 100
    up = dta * 1e-3 * SEA * 44 * 365 / 1000 / kg
    ev.append((k, sf(kg), sf(a), sf(b[0]), sf(b[1]), sf(p), sf(a / p), sf(up), sf(up * 25)))
out("tank_evidence.csv", ["treatment", "rock_kg_per_m2", "olivine_loss_pct_per_y_from_alkalinity", "rock_loss_pct_per_y_from_nickel_month6", "from_nickel_month9",
    "rate_law_first_year_pct", "field_factor_measured_over_law", "extra_CO2_t_per_t_rock_per_y", "same_over_25_y_if_constant"], ev)
S0 = 1.8e-3 / 4 * 365                         # surf simulation, olivine with sand, loss per year at the last steady rate [S]
S0b = 1.0e-3 / 4 * 365                        # olivine alone
surf_law = 3 * shrink(16.3) / 250             # rate law for the same 0.5 mm grain
def kT(T): return k_rate(T) / k_rate(16.3)    # check: the surf rate was measured at 16.3 C; move it to the place's sea temperature as the rate law does

# ---------- 2. places ----------
# name: source rock, T sea, olivine share (floor, works), power $/MWh (floor, works), grid t/MWh, haul and loading $/t (floor, works), C0, C0 low, basis
P = {
 "Norway": ("Aheim dunite to the Stad coast", 9., (.93, .85), (12, 40), .02, (.5, 1.), 799, 679, "cold_wind_t3 via baseline_t3: machine, first plant as designed, west coast of Norway"),
 "Oman": ("Hajar peridotite, Muscat to Fujairah coast", 28., (.65, .40), (20, 45), .45, (.5, 3.), 573, 304, "desert_t3 via baseline_t3: machine, first plant as designed"),
 "Greece": ("Yerakini dunite, Chalkidiki", 19., (.90, .75), (30, 90), .30, (.5, 2.), 659, 433, "no figure for the place; Niederaussem, Germany, in baseline_t3 used [A]"),
 "Turkey": ("dunite quarries near the south coast", 21., (.90, .80), (30, 80), .40, (1., 5.), 549, 291, "no figure for the place; Gulf coast in baseline_t3 used [A]"),
 "Philippines": ("Zambales or Palawan peridotite", 28.5, (.85, .65), (30, 100), .65, (.5, 3.), 608, 337, "no figure for the place; Johor, Malaysia, in humid_tropics_t3 used [A]"),
 "New Caledonia": ("nickel-mine peridotite", 25., (.85, .70), (30, 130), .55, (.5, 3.), 607, 329, "no figure for the place; inland Australia in baseline_t3 used [A]"),
}
MINE = (1.98, 4.); CRUSH = (.8, 1.5); PLACE = (1.5, 3.2); GA = (.05, .12); CC = (.095, .115)
CRUSHCAP = (5., 15.)                          # $ per yearly tonne
def energy(P80, floor):                       # kWh per t of rock: Bond at 11.3 (floor) or Strefler's two points (works), plus 3 for crushing
    e = 113 * (1 / math.sqrt(P80) - .01) if floor else 127.78 * (10 / P80) ** 1.17
    return max(e, 0) + 3
MILLCAP = .385                                # $ of mill per yearly kWh (25 per yearly t at 65 kWh, spec_t3) [N, A]
MEDIA = .015                                  # $ per kWh: media and labour
SCALE = {"S": {"mature": .25e6, "first": .1e6}, "M": {"mature": 1e6, "first": .2e6}}     # t rock a year
MRV = {"S": {"mature": 3e6, "first": 3e6}, "M": {"mature": 5e6, "first": 4e6}}           # $ a year
RET = {"floor": .95 * 1.0, "works": .8 * .9}  # alkalinity kept after secondary minerals and lost natural release x reaches the air

def rock_cost(pl, kind, d50, lv):             # $ per t rock, kWh, t CO2 emitted per t rock
    i = 0 if lv == "floor" else 1
    _, T, ol, pw, ef, haul, *_ = P[pl]
    e = 5. if kind == "S" else energy(2.3 * d50, lv == "floor")
    L = {"quarry": MINE[i], "crushing": CRUSH[i] + CRUSHCAP[i] * CC[i], "grinding power": e * pw[i] / 1000,
         "mill, media, labour": e * (MILLCAP * CC[i] + MEDIA * (0.5 if i == 0 else 1)), "haul and loading": haul[i], "placing at sea": PLACE[i]}
    ga = sum(L.values()) * GA[i]; L["overhead"] = ga
    return L, e, .006 + e * ef / 1000 * (0 if lv == "floor" else 1)

def design(pl, kind, d50, lv, mat="mature", wait=True, act=None):
    _, T, ol, *_ = P[pl]; i = 0 if lv == "floor" else 1
    if kind == "S":
        a = act if act is not None else (1. if lv == "floor" else .5)
        life = 3 / (S0 * kT(T) * a); x, pv = frac(life), pv_life(life)
    else:
        x, pv = grains(d50, shrink(T, act if act is not None else (1. if lv == "floor" else .4)))
    L, e, em = rock_cost(pl, kind, d50, lv)
    g = ol[i] * GROSS * SEA * RET["floor" if lv == "floor" else "works"]
    m = 1. if lv == "floor" else MRV[kind][mat] / SCALE[kind][mat]
    L = dict(L); L["measuring"] = m * (g * x if lv == "floor" else 1)
    f = 1 if mat == "mature" else 1.25         # first operation: small, 25 % dearer per tonne of rock [A]
    tot = sum(v * (f if k != "measuring" else 1) for k, v in L.items())
    net = g * (pv if wait else x) - em
    return dict(cost=tot / net if net > 0 else float("inf"), rock=tot, net=net, netx=g * x - em, x=x, pv=pv, e=e, lines={k: v * (f if k != "measuring" else 1) for k, v in L.items()}, em=em)

GRID = [3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 130, 160, 200, 250, 300, 400]
best = {}
opt = []
for pl in P:
    for lv, w in (("floor", False), ("works", True)):
        r = [(design(pl, "M", d, lv, wait=w)["cost"], d) for d in GRID]; c, d = min(r); best[pl, lv] = d
        for cc, dd in r:
            if lv == "works": D = design(pl, "M", dd, lv); opt.append((pl, dd, sf(D["e"]), sf(D["rock"]), sf(D["x"]), sf(D["pv"]), sf(D["net"]), sf(cc), "best" if dd == d else ""))
out("grain_size.csv", ["place", "d50_um", "kWh_per_t_rock", "usd_per_t_rock", "dissolved_in_100_y", "present_value_of_uptake", "net_t_per_t_rock_discounted", "usd_per_net_t", "chosen"], opt)

# ---------- 3. expected ----------
def tri(r, a, b, c): return r.triangular(a, c, b)
TAB = {}
def m_pv(pl, d50, v):                         # interpolated present value against log shrink rate
    key = (pl, d50)
    if key not in TAB: TAB[key] = [grains(d50, math.exp(-9 + .1 * i))[1] for i in range(141)]
    t = (math.log(v) + 9) / .1; i = min(max(int(t), 0), 139); u = min(max(t - i, 0), 1); T = TAB[key]
    return T[i] * (1 - u) + T[i + 1] * u

def expected(pl, kind, mat, cond=None, seed=20261231, refuse=None):
    r = random.Random(seed); _, T, ol, pw, ef, haul, *_ = P[pl]
    d = 500 if kind == "S" else best[pl, "works"]
    D = design(pl, kind, d, "works", mat); base = D["rock"] - D["lines"]["measuring"]; meas = D["lines"]["measuring"]
    yrs, Q = (10, SCALE[kind]["first"]) if mat == "first" else (25, SCALE[kind]["mature"])
    pr = refuse if refuse is not None else (.6 if mat == "first" else .2)
    permit, pilot = (2e6, 12e6) if mat == "first" else (1e6, 3e6)
    G = ol[1] * GROSS * SEA
    rows = []
    for _ in range(N):
        ref = r.random() < pr; u1, u2, u3 = r.random(), r.random(), r.random()
        o = tri(r, .8, 1., 1.1); hand = tri(r, .8, 1.05, 1.8); ms = tri(r, .6, 1, 2); ret = tri(r, .25, .72, .95); act = tri(r, .1, .5, 1); ph = math.exp(tri(r, math.log(.03), math.log(.2), 0)); phm = math.exp(tri(r, math.log(.2), math.log(.4), 0)); s0 = tri(r, .06, S0b * 1.4, S0 * 1.15); fl = tri(r, 1, 2, 5); err = math.exp(r.gauss(0, .35))
        lost = u1 < (.5 if mat == "first" else 0); dead = u2 < (.15 if mat == "first" else .03)
        if cond == "lasts": lost = False; dead = False; ph = max(ph, .2) if kind == "M" else ph
        if cond == "fails": lost = True; ph = min(ph, .1)
        if kind == "S":
            rate = act * s0 * kT(T) if not lost else 3 * shrink(T, fl) / 250
            pv = pv_life(3 / rate)
        else: pv = m_pv(pl, d, shrink(T, phm if mat == "mature" else ph))
        g = 0. if dead else G * o * ret * pv - D["em"]
        c = base * hand + meas * ms
        if ref: rows.append((permit, 0., 0., 0.)); continue
        rows.append((permit + pilot, c * Q * yrs, max(g, -.05) * Q * yrs, max(G * o * ret * pv * (0 if dead else 1) * err - D["em"], 1e-9) * Q * yrs))
    lam = 200.
    for _ in range(60):                        # build when cost over read tonnes is below the average reached (Dinkelbach)
        C = T_ = 0.; b = 0
        for s, c, g, go in rows:
            C += s
            if c and c < lam * go * 1.0: C += c; T_ += g; b += 1
        new = C / T_ if T_ > 0 else float("inf")
        if math.isinf(new): lam *= 2; continue
        if abs(new - lam) < 1e-4 * lam: break
        lam = new
    return new, b / N, T_ / N

res, ratios, tree, led = [], [], [], []
lab = {"S": "dunite sand in the breaking zone", "M": "fine rock spread thin on an open shelf"}
E = {}
for pl, v in P.items():
    for kind in "SM":
        df = 500 if kind == "S" else best[pl, "floor"]; dw = 500 if kind == "S" else best[pl, "works"]
        F = design(pl, kind, df, "floor", wait=False); F2 = design(pl, kind, df, "floor"); W = design(pl, kind, dw, "works"); W1 = design(pl, kind, dw, "works", "first"); W0 = design(pl, kind, dw, "works", wait=False)
        em, e1 = expected(pl, kind, "mature"), expected(pl, kind, "first"); E[pl, kind] = (F, W, W1, em, e1)
        C0, lo = v[6], v[7]
        res.append((pl, v[0], lab[kind], dw, sf(W["e"]), sf(F["cost"]), sf(F2["cost"]), sf(W["cost"]), sf(W0["cost"]), sf(W1["cost"]), sf(em[0]), sf(e1[0]), C0, sf(100 * F["cost"] / C0, 2), sf(100 * W["cost"] / C0, 2), sf(100 * W1["cost"] / C0, 2), sf(100 * em[0] / C0, 2), sf(100 * e1[0] / C0, 2), sf(100 * F["cost"] / lo, 2), sf(W["net"]), sf(W["netx"]), sf(SCALE[kind]["mature"] * W["netx"] / 1e6), sf(em[1]), sf(e1[1])))
        for mat, w, ex in (("mature", W, em), ("first operation", W1, e1)):
            ratios.append((pl, v[0], "A", C0, lo, v[8], sf(.03 * C0), lab[kind], mat, sf(F["cost"]), sf(w["cost"]), sf(ex[0]), sf(F["cost"] / C0), sf(w["cost"] / C0), sf(ex[0] / C0), "yes" if w["cost"] <= .03 * C0 else "no", "yes" if ex[0] <= .03 * C0 else "no", ("not allowable as designed: about 100 times the nickel guideline" if kind == "S" else "years of dissolution and alkalinity kept per tonne of rock")))
        for k in W["lines"]: tree.append((pl, lab[kind], k, sf(F["lines"][k]), sf(W["lines"][k]), sf(W1["lines"][k]), sf(F["lines"][k] / F["net"]), sf(W["lines"][k] / W["net"]), sf(W1["lines"][k] / W1["net"]), sf(100 * W["lines"][k] / W["net"] / C0, 2)))
out("results.csv", ["place", "rock", "design", "grain_um", "kWh_per_t_rock", "floor", "floor_with_waiting", "works_mature", "works_mature_no_waiting", "works_first", "expected_mature", "expected_first", "C0", "floor_pct", "works_mature_pct", "works_first_pct", "expected_mature_pct", "expected_first_pct", "floor_pct_of_low_C0", "net_t_per_t_rock_discounted", "net_t_per_t_rock_100y", "Mt_CO2_per_y_per_site", "share_built_mature", "share_built_first"], res)
out("ratios.csv", "situation place class current_cost_usd_per_net_t current_cost_low current_cost_basis target_usd_per_net_t design maturity floor if_it_works expected ratio_floor ratio_works ratio_expected meets_if_it_works meets_expected main_limit".split(), ratios)
out("cost_tree.csv", ["place", "design", "line", "floor_usd_per_t_rock", "works_mature_usd_per_t_rock", "works_first_usd_per_t_rock", "floor_usd_per_net_t", "works_mature_usd_per_net_t", "works_first_usd_per_net_t", "works_mature_pct_of_C0"], tree)

# ---------- 4. tests, decisive measurement, limits ----------
ck = [("surf simulation: olivine lost, % a year at the last steady rate, with sand", sf(100 * S0)), ("same, olivine alone", sf(100 * S0b)), ("rate law for the same 0.5 mm grain at 16.3 C, % a year", sf(100 * surf_law)), ("measured over rate law", sf(S0 / surf_law)),
      ("shrinkage at 28 C, factor 1, micrometres of radius a year", sf(shrink(28))), ("same at 9 C", sf(shrink(9))), ("years to dissolve a 10 micrometre grain at 28 C, factor 1", sf(5 / shrink(28))), ("same at the tank's mean factor of the fine rock", sf(5 / shrink(28, (float(ev[0][6]) + float(ev[1][6])) / 2))),
      ("mid-case: 11 to 28 C speeds the law by", sf(k_rate(28) / k_rate(11)))]
d = 10e-6; ws = (3270 - 1025) * 9.81 * d * d / (18 * 1.0e-3)
ck += [("sinking speed of a 10 micrometre grain, m a day", sf(ws * 86400)), ("drift while sinking 30 m in a 0.1 m/s current, km", sf(30 / ws * .1 / 1000))]
NI = 2.1                                        # kg Ni per t rock, 36 micromol/g [S]
for pl, kind in (("Norway", "S"), ("Norway", "M"), ("Oman", "M"), ("Philippines", "M")):
    W = E[pl, kind][1]; q = SCALE[kind]["mature"]
    ck.append(("nickel released, kg per net t CO2 (undiscounted), %s %s" % (pl, kind), sf(NI * W["x"] / W["netx"])))
    ck.append(("sea water needed to keep added nickel under 8.6 micrograms a litre, m3/s, %s %s" % (pl, kind), sf(q * NI * W["x"] / 8.6e-6 / YR)))
    stock = q * (3 / (S0 * kT(P[pl][1]) * .5) / 4 if kind == "S" else sum(min(x / 2 / shrink(P[pl][1], .4), 100) for x in psd(best[pl, "works"])) / 9 / 4)
    ck.append(("rock lying undissolved at steady state, Mt, %s %s" % (pl, kind), sf(stock / 1e6)))
    ck.append(("area for that rock at 1.4 kg/m2, km2, %s %s" % (pl, kind), sf(stock * 1000 / 1.4 / 1e6)))
ck.append(("area of 100 km of surf 200 m wide, km2", "20")); ck.append(("rock it holds at 150 kg/m2, Mt", sf(20e6 * 150 / 1e9)))
ck.append(("rock it holds at 1.4 kg/m2, Mt", sf(20e6 * 1.4 / 1e9)))
ck.append(("net CO2 a year from that, t (1.4 kg/m2, works rate, Norway)", sf(20e6 * 1.4 / 1000 * S0 * kT(9.) * .5 * .85 * GROSS * SEA * RET["works"])))
g14 = 20e6 * 1.4 / 1000 * S0 * kT(9.) * .5 * .85 * GROSS * SEA * RET["works"]
ck.append(("measuring alone at that loading, $3M a year, $ per t", sf(3e6 / g14)))
for i, n in ((0, "fine 6 %"), (1, "fine 10 %")): ck.append(("tank uptake scaled to 28 C by the rate law, t CO2 per t rock over 25 y, " + n, sf(float(ev[i][7]) * 25 * k_rate(28) / k_rate(11))))
ck.append(("Duck pilot: $ per net t as designed ($12M for a projected 5,000 t)", sf(12e6 / 5000))); ck.append(("same without monitoring ($5M)", sf(5e6 / 5000))); ck.append(("3 % of it", sf(.03 * 12e6 / 5000)))
ck.append(("Duck pilot: $ per t of rock placed without monitoring", sf(5e6 / 8300)))
for pl, kind in (("Norway", "S"), ("Oman", "M")):
    W = E[pl, kind][1]; t = .03 * P[pl][6]
    ck.append(("%s %s: net t per t rock (discounted) needed for 3 %% at works costs" % (pl, kind), sf(W["rock"] / t))); ck.append(("%s %s: used" % (pl, kind), sf(W["net"]))); ck.append(("%s %s: all-in $ per t rock allowed at 3 %%" % (pl, kind), sf(t * W["net"]))); ck.append(("%s %s: used, $ per t rock" % (pl, kind), sf(W["rock"])))
# check: the guideline (Flipkens 2021) is a total amount that may ever be supplied per m2, not a standing or yearly loading
for lim in (1.4, .059):
    t = 20e6 * lim / 1000
    ck.append(("guideline %s kg/m2: total rock ever allowed on 100 km of surf 200 m wide, t" % lim, sf(t)))
    ck.append(("guideline %s kg/m2: total net CO2 from that, once, t (Norway, undiscounted)" % lim, sf(t * E["Norway", "S"][1]["netx"])))
    ck.append(("guideline %s kg/m2: sea bed needed for 25 years of M at 1 Mt rock a year, km2" % lim, sf(25e6 * 1000 / lim / 1e6)))
ck.append(("surf design loading over the guideline, times, at 1.4 kg/m2", sf(150 / 1.4))); ck.append(("same at 0.059 kg/m2", sf(150 / .059)))
ck.append(("surf rate factor for sea temperature, Norway 9 C", sf(kT(9.)))); ck.append(("same, Oman 28 C", sf(kT(28.))))
out("checks.csv", ["quantity", "value"], ck)

dec = []
for pl, kind in (("Norway", "S"), ("Oman", "M")):
    for c in (None, "lasts", "fails"):
        for rf, nm in ((None, "chance of refusal 0.6"), (0., "allowed")):
            x = expected(pl, kind, "first", c, refuse=rf); dec.append((pl, lab[kind], {None: "before", "lasts": "rate and alkalinity hold", "fails": "rate falls to the published law or tank"}[c], nm, sf(x[0]), sf(100 * x[0] / P[pl][6], 2), sf(x[1])))
out("deciding.csv", ["place", "design", "after_the_measurement", "permission", "expected_first_operation", "pct_of_C0", "share_built"], dec)

sen = []
def s(pl, kind, name, **k): D = design(pl, kind, k.pop("d", 500 if kind == "S" else best[pl, "works"]), "works", **k); sen.append((pl, lab[kind], name, sf(D["cost"]), sf(100 * D["cost"] / P[pl][6], 2)))
for a in (1., .5, .25, .1, surf_law / S0): s("Norway", "S", "grain in moving sand %.2f of the time (or that share of the beach rate)" % a, act=a)
for a in (1., .4, .2, .1, .05): s("Oman", "M", "field factor %.2f, grain size kept" % a, act=a)
for a in (.2, .08): s("Norway", "M", "field factor %.2f, grain size kept" % a, act=a)
for a in (.2, .08): s("Philippines", "M", "field factor %.2f, grain size kept" % a, act=a)
s("Oman", "M", "10 micrometres", d=10); s("Oman", "M", "waiting not charged", wait=False); s("Norway", "S", "waiting not charged", wait=False)
M0 = dict(MRV["S"]); MRV["S"]["mature"] = .5e6; s("Norway", "S", "measuring $0.5M a year instead of $3M"); MRV["S"].update(M0)
out("sensitivity.csv", ["place", "design", "case", "usd_per_net_t", "pct_of_C0"], sen)

# a list of improvements, each kept (Norway, surf)
st = []; keep = (S0, dict(RET), MINE, CRUSH, PLACE, CC, dict(MRV["S"]))
def step(n, **k): D = design("Norway", "S", 500, "works", **k); st.append((n, sf(D["cost"]), sf(100 * D["cost"] / 799, 2), sf(D["rock"]), sf(D["net"])))
step("design if it works, mature"); MRV["S"]["mature"] = .5e6; step("+ measuring $0.5M a year for the site"); step("+ grains in moving sand all the time", act=1.)
RET["works"] = .95; step("+ 95 % of the alkalinity kept and reaching the air", act=1.); MINE, CRUSH, PLACE = (1.98, 1.98), (.8, .8), (1.5, 1.5); CRUSHCAP = (5., 5.)
step("+ quarry, crushing and placing at the floor prices", act=1.); step("+ waiting not charged", act=1., wait=False)
S0, _, MINE, CRUSH, PLACE, CC, m0 = keep; RET.update(keep[1]); MRV["S"].update(m0); CRUSHCAP = (5., 15.)
out("steps.csv", ["step", "usd_per_net_t", "pct_of_C0", "usd_per_t_rock", "net_t_per_t_rock"], st)

# without the waiting charge, and against the only documented operator cost (Duck, projected tonnes, no waiting charged there)
nw = []; NOWAIT = True; TAB.clear()
for pl, kind in (("Norway", "S"), ("Norway", "M"), ("Oman", "M"), ("Philippines", "M")):
    for mat in ("mature", "first"):
        w = design(pl, kind, 500 if kind == "S" else best[pl, "works"], "works", mat, wait=False)["cost"]; e = expected(pl, kind, mat)[0]
        nw.append((pl, lab[kind], mat, sf(w), sf(e), sf(100 * w / P[pl][6], 2), sf(100 * e / P[pl][6], 2), sf(w / 24, 2), sf(e / 24, 2)))
NOWAIT = False; TAB.clear()
out("no_waiting.csv", ["place", "design", "maturity", "works", "expected", "works_pct_of_machine", "expected_pct_of_machine", "works_pct_of_Duck_2400", "expected_pct_of_Duck_2400"], nw)

H = "route variant evidence_class basis_year gross_cost_usd_per_t net_factor net_cost_usd_per_net_t lowest_credible_usd_per_net_t durability_class scale_mt_per_yr_at_that_cost items_included items_missing binding_constraint source_keys tag".split()
inc = "quarry, crushing, grinding, haul, placing, mill and crusher capital 7.5 %, overhead, measuring, waiting (not in floor), emissions"
for pl, kind in E:
    F, W, W1, em, e1 = E[pl, kind]; rt = "rock_sea (T3), %s, %s" % (lab[kind], P[pl][0])
    led.append((rt, "current cost (T3)", "AI calculation", 2025, "", "", P[pl][6], P[pl][7], "A", "", P[pl][8], "", "", "sources.csv", "N,A"))
    q = SCALE[kind]["mature"]; q1 = SCALE[kind]["first"]
    for nm, x, sc in (("floor (T3)", F["cost"], q * F["netx"]), ("if it works (T3): mature", W["cost"], q * W["netx"]), ("if it works (T3): first operation", W1["cost"], q1 * W1["netx"]), ("expected (E20): mature", em[0], q * W["netx"]), ("expected (E20): first operation", e1[0], q1 * W1["netx"])):
        led.append((rt, nm, "AI calculation", 2025, "", "", sf(x), sf(F["cost"]), "A", sf(sc / 1e6), inc, ("PAPER CASE: " if x <= 100 else "") + "no permit, site or owner; lasting field rate unmeasured" + ("; about 100 times the nickel guideline" if kind == "S" else ""), "dissolution in the field and alkalinity kept", "sources.csv", "S,D,A,U,N"))
out("ledger.csv", H, led)
