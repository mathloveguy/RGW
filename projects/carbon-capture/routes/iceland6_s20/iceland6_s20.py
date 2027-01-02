#!/usr/bin/env python3
"""iceland4_s20 with its design variables chosen to minimise the steady-state expected cost (c). No input distribution is changed.
AI desk model; nothing measured. Standard library, random.Random(20261231) draws of the sibling notes, 200,000 draws, the same for every design.
Inputs, prices and risks are imported from ../iceland4_s20. Tags: S page opened, U search summary, N sibling note, D derived, A assumed."""
import csv, math, multiprocessing, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.path.abspath(os.environ.get("ROUTES", os.path.join(HERE, "..")))
os.environ["ROUTES"] = ROUTES
I4 = {"__name__": "sibling", "__file__": os.path.join(ROUTES, "iceland4_s20", "iceland4_s20.py")}
exec(compile(open(I4["__file__"], encoding="utf-8").read(), "iceland4_s20", "exec"), I4)          # main() is not run; no file is written
B, NEW, n3 = I4["B"], I4["NEW"], I4["ns"]
sig, ANN, Q, C0, FALL, N, T, IX, Z = (I4[k] for k in ("sig", "ANN", "Q", "C0", "FALL", "N", "T", "IX", "Z"))
TD, FILL, SITES = B["TODAY"], B["fill"], I4["SITES"]; STEPS = "GOHWPS"
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
# ------------------------------------------------ the relations
Y0, V0, EXPO = B["TAKE"], 1.4, 2.05            # 45 % taken [N]; 1.4 m/s and 9.7 Pa/m [S, Keith 2018 table 1]; exponent read by eye from its figure 3A [D on S]
RHO = 1.18 * B["CO2_KG"]                        # kg CO2 per m3 air
DP_KEITH = 61 * 3.6e6 * .70 * .745 * RHO / 1000 # Pa: 61 kWh/t, fan 70 %, 74.5 % taken [S] -> whole pressure drop [D]
FIX = DP_KEITH - 7 * 9.7                        # Pa not in the packing (inlet, drift eliminator) [D on S]
PKWH = lambda pa, y: pa / (RHO * y) * 1000 / .65 / 3.6e6                                          # kWh a tonne, fan 65 % [N]
DP_T = B["pdrop"]; DP_O = DP_T * (1 + I4["FAN"] / B["KWH"]["fans"])                              # 100 Pa tower, 207 Pa outdoor, as carried [N]
SHELL = 192 * .5 / Y0; FANCAP = .25             # $ per t/y; share of it that is fans and motors [A]; the rest goes with inlet area, whatever the depth [S, Holmes and Keith text]
YMAX, DMAX = .47, 15.                          # checker: middle of the 44-50 % measured for fresh 1 M sarcosinate (ORNL) [S]; 74.5 % was a hydroxide design's; shell cost independent of depth only from 3 to 15 m [S]
surf = lambda y: (math.log(1 / (1 - y)) / y) / (math.log(1 / (1 - Y0)) / Y0)                      # wet surface per tonne: first-order uptake, flux = K x CO2 density [S; D]
RT = 8.314 * 288; B2, VB = -135e-6, 34e-6       # CO2 second virial coefficient and volume in water near 15 C, m3/mol [A, textbook values]
fug = lambda P: math.exp((B2 - VB) * P * 1e5 / RT); PMAX = 35.                                    # CO2 liquefies near 45 bar at 10 C [A]
SENS = 1.5 / 3.6; REACT = I4["SOLID"] - SENS             # MWh/t, parts of iceland4's 1.44 that is never returned [U]; 1.5 GJ taken to be at a 10 K approach [A]
EXSH = (1.5e6 / 10 * 75 / (B["YR"] * .9) / 1.5 / 10) * (.05 * 147.5e6 / 10421) * 1.35 / (TD["release"] * .34 ** -.35 * .1 ** .35)   # exchanger's share of release plant: duty, 1.5 kW/m2K, 5 % of EUR 147.5 million for 10,421 m2 [D on S], 1.35 $ 2025 per EUR of the source [A]
DH = 60e3 - 41e3                                # J/mol: CO2 leaves with 60 [U: 59.5-72.5 for sodium glycinate], water with 41 [A]
HOT = 1000 / 44 / .2 * 113 * (.03 / 2.5) * (15 / 1440)   # kg/t lost to heat at 120 C: 3 % in 2.5 days [U], 0.2 mol per mol and 15 min hot per pass [A]
EA = 29 * 4184.                                 # J/mol, MEA [S, Rochelle group 2008]
arr = lambda t, e: math.exp(-e / 8.314 * (1 / (t + 273.15) - 1 / 383.15))
steam_p = lambda t: (1 - 313 / (t + 10 + 273.15)) / (1 - 313 / 393.15)                           # steam worth the power it would make, 40 C condenser [D]
VRR = 2.6; VRKWH = 2.0 * 373 * (VRR ** .25 - 1) / .75 / 3.6 * 1.1                                 # kWh per t steam lifted from 1 to 2.6 bar, 75 %, a tenth more for the CO2 in it [D]; maker says 30-50 at small lifts [S]
BASE = {s: dict(yt=Y0, yo=Y0, vt=V0, vo=V0, size=I4["SIZES"][s], bar=35., dt=10., ts=110., vr=0., sp=0., spared=1) for s in SITES}
NAMES = dict(yt="share of CO2 taken, cells on tower air", yo="share of CO2 taken, outdoor cells", vt="air speed, tower cells, m/s", vo="air speed, outdoor cells, m/s", size="unit size, Mt/y", bar="dissolving pressure, bar", dt="rich-lean exchanger approach, K",
             ts="stripper temperature, C", vr="share of stripper steam recompressed on power", sp="spare packed cells", spared="spared pumps, exchangers, compressor (1 yes)")
GRID = dict(yt=[.35, .4, .45, YMAX], yo=[.35, .4, .45, YMAX], vt=[.6, .7, .8, .9, 1., 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.], vo=[.6, .7, .8, .9, 1., 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.],
            size=[.1, .15, .2, .25, .28, .3, .32, .34, .4, .45, .5, .6, .7, .8, 1.], bar=[21., 25., 30., PMAX], dt=[5., 6., 7., 8., 10., 12., 15., 20.], ts=[100., 105., 110., 115., 120., 125.], vr=[0., .25, .5, 1.], sp=[-.1, -.05, 0., .05, .1, .15, .2, .3], spared=[0, 1])

def sample(site, mode="c", ov=None, steps=STEPS, draws=N):
    """The draws of iceland4_s20, in its order and with its transforms. mode: c, works, first."""
    ov = dict(ov or {})
    if "G" in steps and "heat" not in ov: ov["heat"] = I4["GLY_HEAT"]
    sp = B["spec"](site); f = {k: T(ov.get(k, v)) for k, v in sp.items()}; g = {k: T(ov.get(k, v)) for k, v in NEW.items()}; gi = {k: i for i, k in enumerate(NEW)}
    f3, of, uf = n3["inv"], T((1., 1.4, 2.5)), T((.2, .5, .85)); out = []
    if mode == "works":
        d = {k: ov.get(k, v)[1] for k, v in sp.items()}; v = {k: ov.get(k, x)[1] for k, x in NEW.items()}
        if "G" not in steps: v["gly_kg"], v["gly_usd"] = d["kg"], d["usdkg"]
        return [(d, v, n3["FAC"][1], n3["PIPES"][1], 1 - d["lr"], 1., NEW["uptake"][1], False, 1., False, None)]
    for q, z, x in zip(Q[:draws], Z, n3["X"]):
        d = {k: h(q[IX[k]]) for k, h in f.items()}; v = {k: h(z[gi[k]]) for k, h in g.items()}
        if "G" in steps: v["gly_kg"] = g["gly_kg"](q[IX["kg"]])
        else: v["gly_kg"], v["gly_usd"] = d["kg"], d["usdkg"]
        fac = 1. if x[0] < n3["P_NOFAC"] else f3["fac"]((x[0] - n3["P_NOFAC"]) / (1 - n3["P_NOFAC"]))
        first = mode == "first"
        out.append((d, v, fac, f3["pipes"](x[1]), 1. if first else 1 - d["lr"], of(q[IX["price"]]) if first else d["price"], g["uptake"](q[IX["u"]]), q[-2] < B["P_CLOG"], .5 if q[-1] < B["P_CLOSE"] else 1.,
                    first and q[-3] < 1 - (1 - .40) * (1 - .15), uf(q[IX["u"]]) if first else None))
    return out

def cells(site, a, absolute=True, air="duct", v0=V0, fancap=FANCAP):
    """Air side: cells, duct, fans. Returns per yearly tonne: shell cost, wet-surface factor, duct factor, kWh above iceland4's tower fans, depths."""
    # checker: a smaller unit gets no more of a field's tower air per tonne
    os_ = max(0., 1 - I4["TOWER"][site] * a["yt"] / Y0 / max(a["size"], I4["SIZES"][site])); shell = wet = kwh = 0.; dep = []
    for w, y, v, dp0, c in ((1 - os_, a["yt"], a["vt"], DP_T, 1.), (os_, a["yo"], a["vo"], DP_O, I4["COLD"][site])):
        s = surf(y) * (math.log(1 / (1 - Y0)) / Y0 if absolute else 1.)
        deep = s * y / Y0 * v / v0                                                            # packing depth against iceland4's
        d0 = FILL * (1 + I4["AREA"]) * c * Y0 * v0 * RHO * B["YR"] * .9 / 1000 / 210
        pack = dp0 - FIX if air == "packing" else min(dp0 - FIX, 9.7 * d0 * (v0 / V0) ** EXPO)   # the rest is duct: it does not fall with the speed in the cells
        pa = FIX * (v / v0) ** 2 + pack * deep * (v / v0) ** EXPO + (dp0 - FIX - pack)
        e = PKWH(pa, y); e0 = PKWH(dp0, Y0); kwh += w * (e - PKWH(DP_T, Y0))
        shell += w * SHELL * ((1 - fancap) * Y0 * v0 / (y * v) + fancap * e / e0); wet += w * c * s
        dep.append(FILL * (1 + I4["AREA"]) * c * s * y * v * RHO * B["YR"] * .9 / 1000 / 210)     # m, 210 m2/m3 [S]
    return os_, shell, wet, (1 - os_) * Y0 / a["yt"], kwh, dep

def cost(site, a, S, steps=STEPS, airk=None, hold=True, sink=True, clogcut=0., reserve=1.5, batches=False, scale=1.):
    s0 = I4["SIZES"][site]; size = a["size"]; os_, shell, wet, duct, kwh, _ = cells(site, a, **(airk or {}))
    wet0 = cells(site, BASE[site], absolute=False)[2]; G = "G" in steps; fillf = 1 + I4["AREA"] if G else 1.
    n = scale * I4["STABLE"] * (s0 / size if hold else 1.); lg = math.log2(max(1., n)); x35, x70 = (size / .1) ** -.35, (size / .1) ** -.7; loc = B["S"][site]["loc"]
    P = a["bar"]; water = I4["WATER"][site] * 35 / P * fug(35) / fug(P); dearer = 1 + .25 * math.log(P / 21) / math.log(110 / 21)
    cplus = 8.314 * 300 * math.log(P / 21) / .044 / 3600 / .72 + B["KWH"]["injection_water"] * (fug(35) / fug(P) - 1)
    exch = 1 - EXSH + EXSH * 10 / a["dt"]; ax = arr(a["ts"], DH) if a["ts"] != 110 else 1.; stm = 1 / ax if a["ts"] != 110 else 1.
    sp_, hot = steam_p(a["ts"]), HOT * (arr(a["ts"], EA) - 1) / arr(120, EA); vr = a["vr"]; cap = min(1., s0 / size) if sink else 1.
    cells_, spared = 1 + a["sp"], 1 + I4["SPARED"] * a["spared"]; rk = "rel_spared" if a["spared"] else "rel_plain"; fan_o = I4["FAN"] * os_; pipe = (size / s0) ** .1; YR = B["YR"]
    recl, sf = (I4["RECL"], 42.) if G else (0., 80.); sf *= .5 + .5 * wet * cells_ / wet0                    # half the solvent sits on the packing [A]
    exk = (I4["EXCH"] * I4["DH_SHARE"] * cap * (1 - vr) if site == "Iceland" else 0.); k13 = 1.3 if site == "Kenya" else 1.; compk = B["KWH"]["compression"]
    tot = [0.] * 8; nets = 0.; cs = []; us = 0.; bs = []; bt = bn = 0.; works = len(S) == 1
    for i, (d, v, fac, pipes, ll, price, up, clog, half, dead, uf) in enumerate(S):
        kg = v["gly_kg"] + hot; st0 = max(0., d["heat"] - REACT - SENS); st = st0 * stm
        bought = d["heat"] + (SENS * (a["dt"] / 10 - 1) + st * (1 - vr) - st0); full = bought + st * vr; sitef = d["site"]
        if works: u = .90
        elif uf is not None: u = uf
        else:
            u = v["host"] * v[rk] * min(1., up * cells_)
            if site == "Iceland": u *= 1 - os_ * v["ice"]
        if clog: u *= 1 - clogcut
        us += u * half; learn = ll ** lg * price; vk = st * vr * 3.6 / 2.23 * VRKWH
        comp = TD["compressor"] * (dearer + (max(0., vk - .25 * compk) / compk) ** .65 * (vr > 0))
        cp = (cells_ * (shell + FILL * fillf * wet) * sitef + (TD["release"] * exch * (.5 + .5 * (full / 2.8) ** .65) + comp) * spared * x35 + TD["heat link"] * x35 * sitef + exk + recl) * fac * learn
        K = (cp + sf + TD["air duct"] * duct + pipes * pipe) * loc; hp = d["pheat"] * sp_
        if site == "Iceland": cq = (bought - I4["DH_SHARE"] * v["ret"] * cap * v["retval"] * st * (1 - vr)) * hp
        else: share = min(1., I4["BRINE_MWH"] * max(0., (145 - a["ts"]) / 35) / (u * (max(size, s0) if sink else size) * 1e6 * bought)); cq = bought * (share * v["brine_usd"] + (1 - share) * d["pheat"]) * sp_
        stoK = water * 1e6 / YR / v["well_kgs"] * 1e3 * reserve * v["well_musd"] * k13 * (ANN + .03) * sitef
        el = d["el"] + cplus + fan_o + (kwh - fan_o) * d["el"] / B["el_mid"] + (vk - .25 * compk * vr if vr else 0.); uh = u * half
        L = [K * ANN, d["om"] * K * half, d["staff"] * x70 * half, uh * kg * v["gly_usd"] + FILL * fillf * wet * cells_ / d["life"] * half, uh * el / 1000 * d["pel"], uh * cq, stoK + uh * (v["field"] + (d["clog"] if clog else 0.)), uh * (d["mrv"] + d["hostfee"])]
        net = uh * (1 - .05 - el / 1000 * d["carbon"] - bought * .005) * (1 - (0. if works else d["credit"]))
        if dead: L = [L[0]] + [0.] * 7; net = 0.
        sl = sum(L); nets += net; bt += sl; bn += net; cs.append(sl / net if net > 0 else math.inf)
        for j in range(8): tot[j] += L[j]
        if batches and i % 5000 == 4999: bs.append((bt, bn)); bt = bn = 0.
    cs.sort(); m = len(cs)
    return dict(e=sum(tot) / nets, lines=[t / nets for t in tot], net=nets / m, u=us / m, p10=cs[m // 10], p50=cs[m // 2], p90=cs[9 * m // 10], share=sum(c <= .2 * C0[site] for c in cs) / m, bs=bs)
def se(a, b=None):
    """Monte Carlo standard error of (c), or of the difference between two designs on the same draws (batches of 5,000)."""
    def r(x): X, Y = sum(p[0] for p in x), sum(p[1] for p in x); return [(p[0] - X / Y * p[1]) / (Y / len(x)) for p in x]
    v = r(a["bs"]); v = v if b is None else [p - q for p, q in zip(v, r(b["bs"]))]; m = len(v)
    return math.sqrt(sum(p * p for p in v) / (m - 1) / m)

def optimise(site, S, grid=GRID, start=None, pairs=True, **kw):
    """Coordinate descent on the grid, every variable in turn until nothing moves; then pairs of neighbours."""
    a = dict(start or BASE[site]); best = cost(site, a, S, **kw)["e"]; log = []
    while True:
        moved = False
        for k in grid:
            for g in grid[k]:
                if g == a[k] or (k == "size" and g > I4["SIZES"][site]): continue      # checker: nothing shows that an average field can heat a larger unit
                t = dict(a, **{k: g}); d = cells(site, t)[5]
                if max(d) > DMAX: continue
                e = cost(site, t, S, **kw)["e"]
                if e < best - .005: log.append((k, a[k], g, best - e)); a, best, moved = t, e, True
        if moved: continue
        if not pairs: return a, best, log
        ks = list(grid)
        for i, k in enumerate(ks):                                            # two variables at once, one grid step each
            for k2 in ks[i + 1:]:
                for p in (-1, 1):
                    for q in (-1, 1):
                        i1, i2 = grid[k].index(a[k]) + p, grid[k2].index(a[k2]) + q
                        if not (0 <= i1 < len(grid[k]) and 0 <= i2 < len(grid[k2])): continue
                        t = dict(a, **{k: grid[k][i1], k2: grid[k2][i2]})
                        if t["size"] > I4["SIZES"][site] or max(cells(site, t)[5]) > DMAX: continue
                        e = cost(site, t, S, **kw)["e"]
                        if e < best - .005: a, best, moved = t, e, True
        if not moved: return a, best, log

REL = dict(yt=("surface per tonne -ln(1-y)/y; shell, fans and duct per tonne 1/y; pressure drop with packing depth; tower air carries y/0.45 times the CO2", "[D] on [S] first-order uptake, Keith 2018 pressure drop"),
           yo=("as above, 2.07 times the surface in Iceland's cold air", "[D] on [S]"), vt=("shell 1/v; packing depth v; packing pressure drop depth x v^2.05; duct resistance constant", "[D] on [S]; iceland4's own speed is not stated, 1.4 m/s assumed [A]"), vo=("as above", "[D] on [S], [A]"),
           size=("release plant size^-0.35, staff size^-0.7 (carried); against: same total capacity built, so fewer plants before; heat returned stays at the old unit's amount; pipes size^0.1", "[N]; the three penalties [A]"),
           bar=("water per tonne falls as 1/(P x fugacity), wells with it; against compressor price and work; not above 35 bar, the fourth design's value; no page shows more than about 22", "[D] on [A] textbook constants"), dt=("exchanger area 1/approach at 9.6 % of the release plant; lost solution heat in proportion", "[D] on [S] exchanger study; 1.5 GJ at 10 K [A]"),
           ts=("steam per CO2 falls with (60 - 41) kJ/mol; against dearer steam, breakdown at 29 kcal/mol, less brine heat", "[D] on [U], [S], [A]"), vr=("82 kWh per tonne of steam lifted from 1 to 2.6 bar, compressor at the carried price, against steam bought less heat returned", "[D]"),
           sp=("output min(1, uptake x (1 + spare)) as carried; cells and packing life dearer", "[N]"), spared=("carried pair: 15 % dearer release plant and compressor, output 82/96/98 % for 72/95/98 %", "[N] [A]"))
ORDER = ("yt", "vt", "yo", "vo", "size", "sp", "bar", "dt", "ts", "vr", "spared"); SEARCH, JUDGE, KEEP = 10_000, 50_000, .50

def settle(site, a, S, **kw):
    """Put back every variable whose return to iceland4's value costs less than KEEP dollars, the least useful first."""
    a = dict(a)
    while True:
        e = cost(site, a, S, **kw)["e"]; c = [(cost(site, dict(a, **{k: BASE[site][k]}), S, **kw)["e"] - e, k) for k in ORDER if a[k] != BASE[site][k] and max(cells(site, dict(a, **{k: BASE[site][k]}))[5]) <= DMAX]
        c = [x for x in c if x[0] < KEEP]
        if not c: return a
        k = min(c)[1]; a[k] = BASE[site][k]

def study(s):
    R, opt, tests, sweep, bud, air = {}, [], [], [], [], []; PN, PILOT = B["PN"], I4["PILOT"]; share = (.30, .10, .09, .14, .08, .12, .13, .04)
    if True:
        full = sample(s); S1, S5 = full[:SEARCH], full[:JUDGE]; c0 = C0[s]; b0 = BASE[s]
        base = cost(s, b0, full, batches=True); ref = I4["sim"](s, STEPS)["e"]; assert abs(base["e"] - ref) < 1e-6, (base["e"], ref)
        raw, _, _ = optimise(s, S1); a = settle(s, raw, S5); r = cost(s, a, full, batches=True); w = cost(s, a, sample(s, "works")); first = cost(s, a, sample(s, "first", draws=JUDGE))
        n = I4["STABLE"] * I4["SIZES"][s] / a["size"]; tail = cost(s, a, full[SEARCH:])["e"] - cost(s, b0, full[SEARCH:])["e"]
        R[s] = dict(a=a, r=r, w=w, first=first, base=base, n=int(round(n)), d=(1 - PN) * (r["e"] + PILOT / (n * a["size"] * 1e6 * r["net"]) * ANN) + PN * FALL[s], floor=sum(B["geo"]["commodity_floor"](s)), t=int(float(sig(a["size"] * 1e6 * r["net"]))))
        # one variable at a time: in turn, alone, and put back
        cur, prev = dict(b0), base
        for k in ORDER:
            alone = cost(s, dict(b0, **{k: a[k]}), full, batches=True); back = cost(s, dict(a, **{k: b0[k]}), full, batches=True); cur[k] = a[k]; now = cost(s, cur, full, batches=True)
            f = lambda x, y: [sig(x["e"] - y["e"]) if x["e"] != y["e"] else 0, sig(se(x, y), 2) if x["e"] != y["e"] else 0]
            opt.append([s, NAMES[k], sig(b0[k]), sig(a[k]), sig(raw[k])] + f(prev, now) + f(base, alone) + f(back, r) + list(REL[k])); prev = now
        opt.append([s, "TOTAL, steady expected (c): before, after", sig(base["e"], 4), sig(r["e"], 4), sig(cost(s, raw, full)["e"], 4), sig(base["e"] - r["e"]), sig(se(base, r), 2), "", "", "", "", "error of (c) itself %s; gain on the %d draws not used in the search %s" % (sig(se(r), 2), N - SEARCH, sig(-tail)), "[D]"])
        for k in ORDER:
            for g in GRID[k]: sweep.append([s, NAMES[k], g, sig(cost(s, dict(a, **{k: g}), S5)["e"], 4)])
        for lab, d in (("iceland4_s20", b0), ("optimum", a)):
            o, sh, wt, du, kw, dep = cells(s, d)
            air.append([s, lab, sig(o), sig(sh), sig(FILL * 1.2 * wt), sig(B["KWH"]["fans"] + kw), sig(dep[0]), sig(dep[1]) if o else "none", sig((1 - o) / (RHO * d["yt"]) * 1000 / 1e6 + o / (RHO * d["yo"]) * 1000 / 1e6), sig(d["size"] * 1e6 * (1 - o) / (RHO * d["yt"]) * 1000 / (B["YR"] * .9) / d["vt"])])
        for j in range(8): bud.append([s, B["NL"][j]] + [sig(x) for x in (share[j] * .2 * c0, base["lines"][j], w["lines"][j], r["lines"][j], r["lines"][j] - share[j] * .2 * c0)])
        bud.append([s, "TOTAL"] + [sig(x) for x in (.2 * c0, base["e"], w["e"], r["e"], r["e"] - .2 * c0)])
        # labelled cases
        def t(lab, x, y=None): tests.append([s, lab, sig(y) if y else "", sig(x), sig(x / c0, 3)])
        c = lambda d, S=S5, **kw: cost(s, d, S, **kw)["e"]
        t("design (first 50,000 draws)", c(a), c(b0))
        one, two = dict(gly_kg=(1., 1.000001, 1.00001)), dict(heat=(2., 2.000001, 2.00001))
        for lab, ov in (("CASE, not expected: bench test shows solvent loss 1 kg", one), ("CASE, not expected: bench test shows release heat 2 MWh", two), ("CASE, not expected: both", dict(one, **two))):
            X = sample(s, ov=ov, draws=JUDGE); t(lab, c(a, X), c(b0, X)); q = optimise(s, X[:3000], start=a, pairs=False)[0]; t(lab + "; design chosen again", c(q, X))
        X = sample(s, steps="OHWPS", draws=JUDGE); t("sarcosinate at its carried inputs (its heat was never audited; not claimed)", c(a, X, steps="OHWPS"), c(b0, X, steps="OHWPS"))
        for lab, kw in (("surface as if the air kept all its CO2 (as before the check)", dict(airk=dict(absolute=False))), ("all pressure drop but 18 Pa is in the packing", dict(airk=dict(air="packing"))), ("iceland4_s20's cells taken to run at 1.0 m/s, not 1.4", dict(airk=dict(v0=1.))), ("no part of the shell price is fans", dict(airk=dict(fancap=0.))), ("half of the shell price is fans", dict(airk=dict(fancap=.5))),
                        ("the same number of plants whatever the size", dict(hold=False)), ("a smaller unit gets more of the field's heat sink or brine per tonne", dict(sink=False)), ("no reserve wells, clogging cuts output 5 % (carried pair; not claimed)", dict(clogcut=.05, reserve=1.))):
            b1 = dict(b0); v = kw.get("airk", {}).get("v0")
            if v: b1.update(vt=v, vo=v)
            t(lab, c(a, **kw), c(b1, **kw)); q = optimise(s, S1[:3000], start=a, pairs=False, **kw)[0]; t(lab + "; design chosen again", c(q, **kw))
        for top in (.60, .745):
            ys = [.4, .45, .47, .55, top]; G_ = dict(GRID, yt=ys, yo=ys); q = optimise(s, S1[:3000], grid=G_, start=a, pairs=False)[0]; t("CASE, no page at this loading: share up to %s allowed; design chosen again" % top, c(q))
        t("CASE, above any page: 40 bar", c(dict(a, bar=40.))); t("dissolving pressure at the permit's 21 bar", c(dict(a, bar=21.)), c(dict(b0, bar=21.)))
        for m in (10, 100, 1000, 10000): t("after %d units of the old size built" % m, cost(s, a, [x for x in S5], scale=m / I4["STABLE"])["e"], cost(s, b0, S5, scale=m / I4["STABLE"])["e"])
    return R, opt, tests, sweep, bud, air

def main():
    PN = B["PN"]
    with multiprocessing.get_context("fork").Pool(2) as pool: both = pool.map(study, SITES)      # the two places side by side; same draws, same result
    R = {**both[0][0], **both[1][0]}; opt, tests, sweep, bud, air = (both[0][k] + both[1][k] for k in range(1, 6))
    write("optimum.csv", ["place", "variable", "iceland4_s20", "optimum", "raw_search_result", "gain_in_turn_usd", "error", "gain_alone_usd", "error", "loss_if_put_back_usd", "error", "relation", "tag"], opt)
    write("sweep.csv", ["place", "variable", "value", "steady_expected_with_the_rest_at_optimum"], sweep)
    write("air.csv", ["place", "design", "share_on_outdoor_air", "shell_usd_per_t_y_today", "wet_surface_m2_per_t_y", "fan_kwh_per_t", "packing_depth_tower_m", "packing_depth_outdoor_m", "million_m3_air_per_t", "tower_cells_inlet_area_m2"], air)
    write("budget.csv", ["place", "line", "allowed_at_20pct", "iceland4_s20_expected", "works", "expected", "gap"], bud); write("tests.csv", ["place", "case", "iceland4_s20_design", "optimum", "ratio"], tests)
    hdr = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(",")
    lh = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    rat, led, spr = [], [], []; low = {r["situation"]: float(r["C0_low"]) for r in csv.DictReader(open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv"), newline=""))}
    for s in SITES:
        x = R[s]; c0 = C0[s]; yn = lambda v: "yes" if v <= .2 * c0 else "no"; r, w, a = x["r"], x["w"], x["a"]
        rat.append([s + ": geothermal heat beside basalt", B["PLACE"][s], "A", sig(c0), sig(.2 * c0), "iceland4_s20 unit re-designed for least (c): %.2f Mt/y, %.0f %% of the CO2 taken at %.1f m/s, %.0f bar" % (a["size"], 100 * a["yt"], a["vt"], a["bar"]), x["n"], sig(x["floor"]), sig(w["e"]), sig(r["e"]), sig(x["d"]), sig(PN, 2), sig(x["first"]["e"]),
                    sig(x["floor"] / c0, 2), sig(w["e"] / c0, 3), sig(r["e"] / c0, 3), sig(x["d"] / c0, 3), yn(r["e"]), yn(x["d"]), x["t"], "equipment capital with upkeep; rests on assumed solvent loss and release heat"])
        for v, y, lo in (("current cost (T3)", c0, low[s.lower()]), ("floor (T3)", x["floor"], x["floor"]), ("if it works (T3): after %d plants" % x["n"], w["e"], x["floor"]), ("steady expected (S20)", r["e"], r["p10"]), ("expected (E20)", x["d"], r["p10"]), ("expected (E20): first plant", x["first"]["e"], x["first"]["p10"])):
            led.append(["iceland6_s20 " + s, v, "sibling baseline (routes/baseline_t3)" if v[:3] == "cur" else "AI calculation", 2025, "", "", sig(y), sig(lo), "A", sig(x["t"] / 1e6, 2), "capital, upkeep, staff, solvent, packing, power, heat, storage, wells, monitoring, host fee, net factor", ("PAPER CASE: " if y <= 100 else "") + ("audited cost" if v[:3] == "cur" else "no such plant; permits, land, grid link"), "equipment capital", "iceland4_s20;keith2018;holmes_text;exchanger;davis2008", "D"])
        spr.append([s, sig(r["e"]), sig(se(r), 2), sig(r["p10"]), sig(r["p50"]), sig(r["p90"]), sig(r["share"], 2), sig(r["u"], 3)])
    write("ratios.csv", hdr, rat); write("ledger.csv", lh, led); write("spread.csv", ["place", "steady_expected", "monte_carlo_error", "p10", "median", "p90", "share_of_draws_at_or_below_20pct", "mean_output"], spr)
    write("relations.csv", ["constant", "value", "tag"], [["pressure drop outside the packing at 1.4 m/s, Pa", sig(FIX), "[D] on [S] Keith 2018: 61 kWh/t, 74.5 %, 7 m, 9.7 Pa/m"], ["whole pressure drop in Keith 2018, Pa", sig(DP_KEITH), "[D] on [S]"], ["tower cells, Pa, carried", sig(DP_T), "[N] [A]"], ["outdoor cells, Pa, carried", sig(DP_O), "[D] on [N]"], ["speed exponent", EXPO, "read by eye from Keith 2018 figure 3A"], ["shell with fans, $ per t/y at 45 % taken", sig(SHELL), "[N]"], ["fans and motors, share of that", FANCAP, "[A]"], ["highest share taken", YMAX, "[S] middle of 44-50 % measured, fresh 1 M potassium sarcosinate, lab contactor; nothing at the design loading"],
        ["CO2 second virial coefficient near 15 C, cm3/mol", sig(B2 * 1e6), "[A] textbook"], ["highest dissolving pressure, bar", PMAX, "[A] the fourth design's value; the draft permit shows about 22"], ["rich-lean exchanger, share of release plant", sig(EXSH), "[D] on [S]"], ["solution heat at 10 K, MWh/t", sig(SENS), "[U] [A]"], ["heat to free CO2 less heat to boil water, kJ/mol", sig(DH / 1000), "[U] [A]"], ["solvent lost to heat at 120 C, kg/t", sig(HOT), "[D] on [U] 3 % in 2.5 days; 15 min hot, 0.2 mol/mol [A]"], ["same at 110 C, already inside the carried loss", sig(HOT / arr(120, EA)), "[D]"], ["breakdown activation energy, kJ/mol", sig(EA / 1000), "[S] for MEA"], ["steam recompression, kWh per t steam", sig(VRKWH), "[D]; maker's 30-50 at small lifts [S]"]])
    for f in ("optimum.csv", "budget.csv", "spread.csv", "air.csv", "tests.csv", "ratios.csv", "relations.csv"): print("==", f); print(open(os.path.join(HERE, f)).read())
if __name__ == "__main__": main()
