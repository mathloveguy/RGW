#!/usr/bin/env python3
"""Fifth design for air capture beside geothermal stations on basalt: enzyme-promoted potassium carbonate instead of an amino acid, stripped under vacuum.
AI desk model; nothing measured here. Standard library, random.Random(20261231), 200,000 draws. 2025 USD per net tonne, class A, 7.5 %.
Host, output, storage, prices and risks are imported from ../iceland4_s20 (and through it ../iceland3_s20, ../iceland_s20).
Tags: M measured at a working plant, S page opened, D derived, A assumed, N sibling note."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.path.abspath(os.environ.get("ROUTES", os.path.join(HERE, "..")))
os.environ["ROUTES"] = ROUTES
ns = {"__name__": "sibling", "__file__": os.path.join(ROUTES, "iceland4_s20", "iceland4_s20.py")}
exec(compile(open(ns["__file__"], encoding="utf-8").read(), "iceland4_s20", "exec"), ns)      # main() is not run; no file is written
B, N3 = ns["B"], ns["ns"]; sig, ANN, Q, KEYS, C0, FALL, N, T, IX, NEW = (ns[k] for k in ("sig", "ANN", "Q", "KEYS", "C0", "FALL", "N", "T", "IX", "NEW"))
SITES = ("Iceland", "Kenya"); STABLE = 30; YR = B["YR"]; TD = B["TODAY"]
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
# ---------------------------------------------------------------- physics
R_ = 8.314; PSIA = 6894.8; AIR = 420e-6
P_REF, X_REF, T_REF = .023 * PSIA, .10, 323.15             # 20 % K2CO3, 50 C, 10 % converted [S, read off figure 2-4]
C_K = 1.68                                                # mol K2CO3 per litre: 20 % at 1.16 kg/L [D on S]
def pw(t): return 610.94 * math.exp(17.625 * t / (t + 243.04))      # Magnus, pure water, Pa
WET = 11031 / pw(50)                                      # 1.6 psia measured over the solution at 50 C [S]
def pstar(x, t, dh): return P_REF * (x * x / (1 - x)) / (X_REF ** 2 / (1 - X_REF)) * math.exp(-dh / R_ * (1 / (t + 273.15) - 1 / T_REF))
def xeq(p, t, dh):
    a = p / pstar(X_REF, t, dh) * X_REF ** 2 / (1 - X_REF); return (-a + math.sqrt(a * a + 4 * a)) / 2
ATM = {"Iceland": 1.0, "Kenya": .80}; TAIR = {"C": {"Iceland": 25, "Kenya": 30}, "D": {"Iceland": 5, "Kenya": 18}}; TCOLD = {"Iceland": 15, "Kenya": 24}
TAKE = B["TAKE"]; LV = 43.3e3; WETTED = .7 * .9
def phys(site, des, ts, f, k, ineff, dh):
    """per tonne captured: steam ratio, heat MWh, solution m3, wet surface per t/y, vapour m3, vacuum and pumping kWh"""
    ta = TAIR[des][site]; pa = AIR * 101325 * ATM[site]; xe = xeq(pa, ta, dh); xr = f * xe; xl = xr / 2
    ratio = WET * pw(ts) / pstar(xr, ts, dh) * ineff
    sol = 1e6 / 44.01 / (C_K * 1000 * (xr - xl)); ps = pstar(xr, ta, dh) / pa; pl = pstar(xl, ta, dh) / pa
    d1, d2 = 1 - ps, 1 - TAKE - pl
    if d1 <= .01 or d2 <= .01: return None
    lm = (d1 - d2) / math.log(d1 / d2) if abs(d1 - d2) > 1e-9 else d1
    surf = 1000 / (k / 1000 * pa / R_ / (ta + 273.15) * lm * .04401 * YR * WETTED)
    sens = sol * 1190 * 3.6 * 5                                                           # kJ per t, 5 K approach in the lean-rich exchanger
    heat = (ratio * LV / .04401 * 1000 + dh / .04401 * 1000 + sens * 1000) / 3.6e9
    vap = ratio * 1e6 / 44.01 * R_ * (ts + 273.15) / (WET * pw(ts))
    p = .9 * WET * pw(ts); wet = p / (p - pw(TCOLD[site]))
    if wet <= 0 or p < 1.3 * pw(TCOLD[site]): return None
    vac = R_ * 300 / .6 * math.log(101325 / p) * wet * 1e6 / 44.01 / 3.6e6 * 1.1            # 10 % for air leaking in [A]
    duty = max(0., ts - ta - 5) * sol * 1190 * 3.6 / 1000                                   # MJ per t through the lean-rich exchanger
    return dict(ratio=ratio, heat=heat, sol=sol, surf=surf, vap=vap, vac=vac, pump=sol * 250 / .7 / 3600, duty=duty, xe=xe, xr=xr, suct=1e6 / 44.01 * wet * R_ * 290 / p)
# ---------------------------------------------------------------- new inputs (low, mode, high)
IN5 = dict(k=(.32, 1.15, 1.51), appr=(.85, 1., 1.05), ineff=(1.1, 1.3, 1.8), dh=(23e3, 27e3, 28e3), load=(.05, .3, 1.), elife=(.5, 1.5, 3.), eusd=(120., 350., 960.), loss=(2., 6., 25.), salt=(.7, .87, 1.2),
           cond=(20., 29., 45.), col=(4e3, 1e4, 2.4e4), rise=(5., 10., 15.))
TAG5 = dict(k="[S] patent, mm/s: 1.15 at pH 11 with 1 g/L enzyme, 1.51 with 2 g/L, 0.32 the lowest in its pH series; that fixed enzyme equals dissolved enzyme, and cold does not slow it, [A]",
            appr="[A] approach to equilibrium reached, against plan", ineff="[A] steam used over the least possible", dh="[S] 27 kJ/mol; low end is the slope of figure 2-4 [D]",
            load="[A] g of enzyme per m2 of packing", elife="[A] on [S]: free enzyme lost 15 % in six months at 40 C, fixed enzyme up to three times more stable", eusd="[A] in [S] range 120-1,920 $/kg, base 480",
            loss="[A] kg of potassium carbonate per t", salt="[D] on [S] KOH $935/t, plus 15 % freight [A]; $/kg", cond="[D] on [S]: NETL condenser $13.3 M for 656 MWth in 2011; 1.44 to 2025 [A]; $/kWth, bought twice (boiling side, condensing side)",
            col="[A] $/m3 of vacuum column; DOE report's stripper is $17,300/m3 [D on S]", rise="[A] K by which the turbine's condensing temperature rises at 30 C boiling")
TOWER = 101.; COLH = 8.; FFAC = 2.; HX = 250.; UHX = 3.; VACP = 8.; PUMPS = 15.; OUTFAN = ns["FAN"]; HEATLINK = 50.     # $/kWth [D on S]; m [A]; Pa^0.5 [A]; $/m2 [A]; kW/m2K [A]; $ per t/y each [A]
SUCT0 = 1e6 / 44.01 * R_ * 313 / (3 * PSIA) * 1 / (1 - pw(40) / (3 * PSIA))        # m3 per t at the DOE report's 3 psia, gas cooled to 40 C [D on S; A]
HOSTMW = {s: B["host"][s] * B["per_mwe"] for s in SITES}; SHARE = .5                                                     # MWth in the station's condensers [D on S]; most used [A]
# after the second red team, as iceland4_s20: the station is an average one, not the largest (Iceland 125 of 303 MWe; one of three at Olkaria), for tower air and condenser heat
STATION = {"Iceland": 125 / 303, "Kenya": 1 / 3}; HOSTALL = dict(HOSTMW); HOSTMW = {s: HOSTALL[s] * STATION[s] for s in HOSTALL}
SIZEMAX = {"C": dict(ns["TOWER"]), "D": ns["SIZES"]}; TOWER_LARGEST = {"Iceland": .17, "Kenya": .22}
rng = random.Random(B["SEED"] + 5); Z5 = [tuple(rng.random() for _ in range(13)) for _ in range(N)]; inv5 = {k: T(v) for k, v in IN5.items()}
BASEFAN = B["KWH"]["fans"]; REFSURF = B["A_ice"] * 1.2                          # iceland4_s20's wet surface [N]
def equip(p, des, cond, col, site):
    kw = p["heat"] * 1000 / 8766                                                                  # kWth per t/y
    rho = WET * pw(p["ts"]) * .018 / R_ / (p["ts"] + 273.15); area = p["vap"] / YR * math.sqrt(rho) / FFAC
    return dict(condensers=2 * cond * kw, **{"cooling tower": TOWER * kw if des == "C" else 0., "vacuum column": area * COLH * col, "lean-rich exchanger": p["duty"] * 1e6 / YR / 1000 / (UHX * 5) * HX,
                "vacuum pumps": VACP * p["suct"] / SUCT0, "solution pumps": PUMPS * p["sol"] / 300})
def run(site, des, ts, f, draws=N, works=False, first=False, gate=False, ov=None, n=STABLE, freeheat=False, close=None, size=None, free=(), fanscale=True, clogcut=False):
    ov = ov or {}; sp = B["spec"](site); fs = {k: T(ov.get(k, v)) for k, v in sp.items()}; g = {k: T(ov[k]) if k in ov else inv5[k] for k in IN5}
    h4 = {k: T(ov[k]) if k in ov else ns["inv"][k] for k in NEW}; names4 = list(NEW); loc = B["S"][site]["loc"]; names5 = list(IN5)
    mid = {k: ov.get(k, IN5[k])[1] for k in IN5}; p0 = phys(site, des, ts, f, mid["k"], mid["ineff"], mid["dh"])
    if p0 is None: return None
    cap = HOSTMW[site] * SHARE * 8766 / p0["heat"] / 1e6
    size = size or (min(SIZEMAX[des][site], cap) if des == "D" else SIZEMAX[des][site]); x35, x70 = (size / .1) ** -.35, (size / .1) ** -.7
    overp = T((1., 1.4, 2.5)); tot = [0.] * 8; nets = 0.; cs = []; seen = ok = 0; eq = {}
    for q, z, x, z5 in zip(Q[:draws], ns["Z"], N3["X"], Z5):
        d = {k: (ov.get(k, sp[k])[1] if works else h(q[IX[k]])) for k, h in fs.items()}
        v = {k: (ov.get(k, NEW[k])[1] if works else h4[k](z[i])) for i, k in enumerate(names4)}
        w = mid if works else {k: g[k](z5[i]) for i, k in enumerate(names5)}
        p = p0 if works else phys(site, des, ts, min(.92, f * w["appr"]), w["k"], w["ineff"], w["dh"]); seen += 1
        if p is None: p = phys(site, des, ts, f, w["k"], w["ineff"], w["dh"])
        p["ts"] = ts
        if gate and not works and not first:
            if (p["heat"] > 1.3 * p0["heat"] or p["surf"] > 1.6 * p0["surf"]) and z[14] >= ns["MISREAD"]: continue
        ok += 1
        up = 1. if works else h4["uptake"](q[IX["u"]]); u = .90 if works else v["host"] * v["rel_spared"] * min(1., up)
        if des == "D" and site == "Iceland" and not works: u *= 1 - v["ice"]
        if first: u = T((.2, .5, .85))(q[IX["u"]])
        clog = not works and q[-2] < B["P_CLOG"]; closed = not works and q[-1] < (B["P_CLOSE"] if close is None else close); u *= .95 if clog and clogcut else 1.; half = .5 if closed else 1.
        fac = N3["FAC"][1] if works else (1. if x[0] < N3["P_NOFAC"] else N3["inv"]["fac"]((x[0] - N3["P_NOFAC"]) / (1 - N3["P_NOFAC"])))
        learn = overp(q[IX["price"]]) if first else (1 - d["lr"]) ** math.log2(n) * (1. if works else d["price"])
        E = equip(p, des, w["cond"], w["col"], site)
        for a in free: E[a] = 0.
        E["packed cells"] = (TD["packed cells"] - B["fill"] + p["surf"]) * d["site"]; E["compressor"] = TD["compressor"] * ns["DEARER"] * (1 + ns["SPARED"]) * x35; E["heat link"] = HEATLINK * x35 * d["site"]
        cp = sum(E.values()) * fac * learn; fillup = p["sol"] / 8000 * 1.5 * 232 * w["salt"]                                 # 1.5 h of solution in the plant [A]
        K = (cp + fillup + (TD["air duct"] if des == "C" else 0.) + (N3["PIPES"][1] if works else N3["inv"]["pipes"](x[1]))) * loc
        pq = 0. if freeheat else d["pheat"] if des == "C" else max(0., w["rise"] + ts - 30) / 313 * .75 * d["pel"]             # D: power lost by the turbine [D on A]
        fans = BASEFAN * (p["surf"] / REFSURF if fanscale else 1.) + (OUTFAN if des == "D" else 0.)
        el = (d["el"] / B["IN"]["el"][1]) * (B["IN"]["el"][1] - BASEFAN - 31 + fans + ns["CPLUS"] + p["vac"] + p["pump"])
        wells = ns["WATER"][site] * 1e6 / YR / v["well_kgs"] * 1e3 * 1.5; stoK = wells * v["well_musd"] * (1.3 if site == "Kenya" else 1.) * (ANN + .03) * d["site"]
        enz = p["surf"] * w["load"] / 1000 * w["eusd"] / w["elife"]
        L = [K * ANN, d["om"] * K * half, d["staff"] * x70 * half, u * half * w["loss"] * w["salt"] + (enz + p["surf"] / d["life"]) * half, u * half * el / 1000 * d["pel"], u * half * p["heat"] * pq,
             stoK + u * half * (v["field"] + (d["clog"] if clog else 0.)), u * half * (d["mrv"] + d["hostfee"])]
        net = u * half * max(.05, 1 - .05 - el / 1000 * d["carbon"] - (p["heat"] * .005 if des == "C" else p["heat"] * max(0., w["rise"] + ts - 30) / 313 * .75 * d["carbon"])) * (1 - (0. if works else d["credit"]))
        if first and q[-3] < 1 - (1 - .40) * (1 - .15): L = [L[0]] + [0.] * 7; net = 0.
        for j in range(8): tot[j] += L[j]
        nets += net; cs.append(sum(L) / net if net > 0 else math.inf)
        if works: eq = {a: b * fac * learn * loc for a, b in E.items()}; break
    cs.sort(); m = len(cs)
    return dict(e=sum(tot) / nets, lines=[t / nets for t in tot], net=nets / m, p10=cs[m // 10], p50=cs[m // 2], p90=cs[9 * m // 10], share=sum(c <= .2 * C0[site] for c in cs) / m, ok=ok / seen, size=size, p=p0, eq=eq, el=el)
def best(site, des):
    tr = range(50, 78, 3) if des == "C" else range(25, 46, 1); b = None
    for ts in tr:
        for i in range(8, 19):
            r = run(site, des, ts, i * .05, 1, works=True)
            if r and (b is None or r["e"] < b[0]): b = (r["e"], ts, i * .05)
    return b[1], b[2]

def main():
    global HOSTMW, REFSURF, phys, VACP, C_K, P_REF
    DES = {(s, d): best(s, d) for s in SITES for d in "CD"}; R = {}; PN = B["PN"]
    for (s, d), (ts, f) in DES.items():
        w = run(s, d, ts, f, 1, works=True); c = run(s, d, ts, f); un = run(s, d, ts, f, gate=True, clogcut=True); fi = run(s, d, ts, f, 50_000, first=True)
        never = PN; t = c["size"] * 1e6 * c["net"]
        R[s, d] = dict(w=w, c=c, un=un, fi=fi, never=never, floor=sum(B["geo"]["commodity_floor"](s)), t=t, d=(1 - never) * (c["e"] + ns["PILOT"] / (STABLE * t) * ANN) + never * FALL[s])
    # ---- physics tables
    rate = [["plain 0.5 M potassium carbonate, pH 11", .06, "S"], ["same with 1 g/L carbonic anhydrase", 1.15, "S"], ["same with 2 g/L carbonic anhydrase", 1.51, "S"], ["lowest in the patent's pH series with 1 g/L enzyme", .32, "S"],
            ["0.5 M glycine, pH 11.5, no enzyme", 1.63, "S"], ["1 M hydroxide, air-capture pilot and laboratory, 20 C", 1.3, "S"], ["1.5 M potassium hydroxide behind a membrane, field pilot, 1.5 g/m2/h", sig(1.5 / 3600 / 44.01 / (AIR * 101325 / R_ / 281) * 1000), "D on M"],
            ["enzyme gain at 1 g/L, times", sig(1.15 / .06), "D"], ["glycine over carbonate with 1 g/L enzyme, times", sig(1.63 / 1.15), "D"], ["glycine over plain carbonate, times", sig(1.63 / .06), "D"],
            ["1 M potassium sarcosinate at 25 C, from flux 3.9e-5 mol/m2/s", sig(B["flux"](25) / (AIR * 101325 / R_ / 298.15) * 1000), "D on N"]]
    write("rate.csv", ["solution", "CO2_transfer_mm_per_s", "tag"], rate)
    rows = []
    for ta, at in ((25, 1.), (5, 1.), (18, .8), (30, .8)):
        pa = AIR * 101325 * at; xe = xeq(pa, ta, 27e3)
        for ts in (30, 50, 70, 100):
            r = WET * pw(ts) / pstar(xe, ts, 27e3); am = pw(ts) / (pa * math.exp(66e3 / R_ * (1 / (ta + 273.15) - 1 / (ts + 273.15))))
            rows.append([ta, at, sig(100 * xe), ts, sig(pstar(xe, ts, 27e3)), sig(WET * pw(ts)), sig(r), sig((r * LV + 27e3) / .04401 / 3.6e6), sig(am, 2)])
    write("steam_limit.csv", ["loaded_at_C", "pressure_atm", "carbonate_converted_at_equilibrium_with_air_pct", "boiled_at_C", "CO2_pressure_Pa", "water_pressure_Pa", "least_steam_mol_per_mol", "least_heat_MWh_per_t", "same_ratio_if_heat_of_absorption_were_66_kJ_per_mol"], rows)
    sz = []
    for k_, r in R.items():
        p = r["w"]["p"]; s, d = k_; ts, f = DES[k_]
        for a, b in (("air temperature, C", TAIR[d][s]), ("boiling temperature, C", ts), ("approach to equilibrium", f), ("carbonate converted, rich, %", 100 * p["xr"]), ("CO2 carried, kg per m3", 1000 / p["sol"]), ("solution, m3 per t", p["sol"]), ("steam, mol per mol", p["ratio"]),
                     ("heat, MWh per t", p["heat"]), ("steam volume, million m3 per t", p["vap"] / 1e6), ("vacuum pumps, kWh per t", p["vac"]), ("solution pumps, kWh per t", p["pump"]), ("all power, kWh per t", r["w"]["el"]), ("wet surface, m2 per t/y", p["surf"]), ("iceland4_s20 wet surface in warm air, m2 per t/y", REFSURF * ns["DEPL"]),
                     ("unit size, Mt/y", r["c"]["size"]), ("heat use, MW", p["heat"] * r["c"]["size"] * 1e6 / 8766), ("station condenser heat, MW", HOSTMW[s]), ("most the station's whole condenser heat could drive, Mt/y", HOSTMW[s] * 8766 / p["heat"] / 1e6),
                     ("steam recompression instead (8 K lift, 70 %), kWh per t", p["ratio"] * LV * 8 / (ts + 273.15) / .7 / .04401 / 3.6e3)) + tuple(("equipment at maturity, $ per t/y: " + a, b) for a, b in r["w"]["eq"].items()):
            sz.append([s, d, a, sig(b)])
    write("sizing.csv", ["place", "design", "quantity", "value"], sz)
    # ---- budget against iceland4_s20
    old = {r["line"]: r for r in csv.DictReader(open(os.path.join(ROUTES, "iceland4_s20", "budget.csv"), newline=""))}; share = (.30, .10, .09, .14, .08, .12, .13, .04); bu = []
    for j in range(9):
        nm = (B["NL"] + ("TOTAL",))[j]; row = ["sorbent, enzyme and packing" if j == 3 else nm]; ol = list(old.values())[j]
        for s in SITES:
            al = .2 * C0[s] * (share[j] if j < 8 else 1); g = lambda r: r["lines"][j] if j < 8 else r["e"]
            row += [sig(al), ol["expected_" + s], sig(g(R[s, "D"]["w"])), sig(g(R[s, "D"]["c"])), sig(g(R[s, "D"]["c"]) - float(ol["expected_" + s])), sig(g(R[s, "C"]["c"]))]
        bu.append(row)
    write("budget.csv", ["line"] + [a + "_" + s for s in SITES for a in ("allowed", "iceland4_expected", "D_works", "D_expected", "D_minus_iceland4", "C_expected")], bu)
    # ---- tests
    M = 50_000; te = []
    for s in SITES:
        for d in "DC":
            ts, f = DES[s, d]
            def t(lab, **a):
                r = run(s, d, a.pop("ts", ts), a.pop("f", f), M, **a); te.append([s, d, lab, sig(r["e"]) if r else "not possible", sig(r["e"] / C0[s], 3) if r else ""])
            one = lambda x: (x, x * 1.000001, x * 1.000002)
            t("design (first 50,000 draws)"); t("with the pilot gate (carried before the red team)", gate=True, clogcut=True); t("clogging also cuts output 5 % (as before the red team)", clogcut=True)
            t("no enzyme: 0.06 mm/s", ov=dict(k=one(.06))); t("as fast as glycine: 1.63 mm/s", ov=dict(k=one(1.63))); t("ten times faster than glycine", ov=dict(k=one(16.3)))
            t("enzyme free and everlasting", ov=dict(load=one(1e-6))); t("enzyme life a third", ov=dict(elife=(.17, .5, 1.))); t("steam at the least possible", ov=dict(ineff=one(1.))); t("heat free of charge", freeheat=True)
            t("condensers at half price", ov=dict(cond=(10., 14.5, 22.5))); t("condensers at twice the price", ov=dict(cond=(40., 58., 90.))); t("vacuum column at the DOE report's price", ov=dict(col=(1.5e4, 2.4e4, 3e4))); t("vacuum column free", free=("vacuum column",))
            t("condensers, column and vacuum pumps all free", free=("condensers", "vacuum column", "vacuum pumps", "cooling tower")); t("the same, heat free, enzyme free", free=("condensers", "vacuum column", "vacuum pumps", "cooling tower"), freeheat=True, ov=dict(load=one(1e-6)))
            t("no closures", close=0.); t("after 1,000 plants", n=1000)
            if d == "D": t("no extra turbine back pressure", ov=dict(rise=(0., 1e-6, 2e-6)))
            t("absorption rate certain at 1.15 mm/s", ov=dict(k=one(1.15))); t("every new input at its central value", ov={a: one(v[1]) for a, v in IN5.items()}); t("fan power does not grow with the surface", fanscale=False)
            keep = P_REF
            for m_ in (.8, 1.25): P_REF = keep * m_; t("CO2 pressure over the solution times %.2f" % m_)
            P_REF = keep
            b = {a: one(v[0]) for a, v in IN5.items() if a not in ("k", "elife", "appr", "dh")}; b.update(k=one(1.51), elife=one(3.), dh=one(28e3))
            r = run(s, d, ts, f, 1, works=True, ov=b); te.append([s, d, "if it works, every new input at its best end", sig(r["e"]), sig(r["e"] / C0[s], 3)])
        for d in "D":
            ts, f = DES[s, d]
            for a in (-5, 5):
                r = run(s, d, ts + a, f, M)
                te.append([s, d, "boiled at %d C" % (ts + a), sig(r["e"]) if r else "not possible", sig(r["e"] / C0[s], 3) if r else ""])
    # one earlier value put back at a time (after the second red team)
    now = (HOSTMW, dict(SIZEMAX["C"]), REFSURF)
    for s in SITES:
        for d in "DC":
            ts, f = DES[s, d]
            def back(lab, plants=STABLE, largest=False, refs=now[2]):
                global HOSTMW, REFSURF
                if largest: HOSTMW = HOSTALL; SIZEMAX["C"] = TOWER_LARGEST
                REFSURF = refs
                r = run(s, d, ts, f, M, n=plants); te.append([s, d, lab, sig(r["e"]), sig(r["e"] / C0[s], 3)])
                HOSTMW, REFSURF = now[0], now[2]; SIZEMAX["C"] = dict(now[1])
            back("only 100 plants put back", plants=100); back("only the largest station put back", largest=True); back("both put back (as before the second red team)", plants=100, largest=True)
            back("fan energy referred to the corrected surface of iceland4_s20", refs=now[2] * ns["DEPL"])
    # the checker's labelled cases for design D
    phys0, vacp0, ck0, pref0 = phys, VACP, C_K, P_REF
    def nopumppower(*x):
        p = phys0(*x)
        return dict(p, vac=0.) if p else p
    STEAM = ("condensers", "vacuum column", "vacuum pumps", "cooling tower")
    for s in SITES:
        ts, f = DES[s, "D"]
        def lab(name, **a):
            r = run(s, "D", ts, f, M, **a); te.append([s, "D", name, sig(r["e"]), sig(r["e"] / C0[s], 3)])
        phys = nopumppower
        lab("no steam cost at all (condensers, column, vacuum pumps and their power, heat)", free=STEAM, freeheat=True)
        lab("no steam cost and ten times faster", free=STEAM, freeheat=True, ov=dict(k=(16.3, 16.3 * 1.000001, 16.3 * 1.000002)))
        phys = phys0
        VACP = .18; lab("vacuum pumps almost free (the first run's scaling error)"); VACP = vacp0
        for c in (1.0, 3.0):
            C_K, P_REF = c, pref0 * c / ck0; lab("carbonate %.1f mol per litre, water activity unchanged" % c); C_K, P_REF = ck0, pref0
    write("tests.csv", ["place", "design", "case", "steady_expected", "ratio"], te)
    hdr = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(",")
    lh = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    low = {r["situation"]: float(r["C0_low"]) for r in csv.DictReader(open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv"), newline=""))}; rat, led, spr = [], [], []
    NM = dict(C="C: enzyme-promoted potassium carbonate in tower air, vacuum stripping on brine or turbine steam", D="D: enzyme-promoted potassium carbonate in cold outdoor air, boiled under vacuum with the station's condenser heat")
    for s in SITES:
        for d in "DC":
            r = R[s, d]; c0 = C0[s]; c = r["c"]; yn = lambda v: "yes" if v <= .2 * c0 else "no"; tt = r["t"] if d == "D" else 0
            rat.append([s + ": geothermal heat beside basalt", B["PLACE"][s], "A", sig(c0), sig(.2 * c0), NM[d], STABLE, sig(r["floor"]), sig(r["w"]["e"]), sig(c["e"]), sig(r["d"]), sig(r["never"], 2), sig(r["fi"]["e"]), sig(r["floor"] / c0, 2), sig(r["w"]["e"] / c0, 3), sig(c["e"] / c0, 3), sig(r["d"] / c0, 3),
                        yn(c["e"]), yn(r["d"]), int(float(sig(tt))), ("steam-handling plant and extra wet surface" if d == "D" else "steam boiled off with the CO2") + ": carbonate loaded from air holds too little CO2 pressure" + ("" if d == "D" else "; the heat need exceeds what the field can give, so no tonnes")])
            for v, x, lo in (("current cost (T3)", c0, low[s.lower()]), ("floor (T3)", r["floor"], r["floor"]), ("if it works (T3): after %d plants" % STABLE, r["w"]["e"], r["floor"]), ("steady expected (S20)", c["e"], c["p10"]), ("steady expected (S20) with pilot gate", r["un"]["e"], r["un"]["p10"]), ("expected (E20)", r["d"], c["p10"]), ("expected (E20): first plant", r["fi"]["e"], r["fi"]["p10"])):
                led.append(["iceland5_s20 %s %s" % (d, s), v, "sibling baseline (routes/baseline_t3)" if v[:3] == "cur" else "AI calculation", 2025, "", "", sig(x), sig(lo), "A", sig(tt / 1e6, 2), "capital, upkeep, staff, carbonate, enzyme, packing, power, heat, storage, wells, monitoring, host fee, net factor",
                            ("PAPER CASE: " if x <= 100 else "") + ("audited cost" if v[:3] == "cur" else "no such plant; permits, land, grid link"), "steam per tonne", "ivcap;novozymes;patent_ca;netl_pc;iceland4_s20", "D"])
            spr.append([s, d, sig(c["e"]), sig(c["p10"]), sig(c["p50"]), sig(c["p90"]), sig(c["share"], 2), sig(c["net"], 3), sig(r["un"]["e"]), sig(r["un"]["ok"], 2), sig(r["never"], 2)])
    write("ratios.csv", hdr, rat); write("ledger.csv", lh, led)
    write("spread.csv", ["place", "design", "steady_expected", "p10", "median", "p90", "share_of_draws_at_or_below_20pct", "net_share_of_nameplate", "with_pilot_gate", "technology_pilot_passes", "never_stable"], spr)
    inp = [[k, *[sig(x) for x in v], TAG5[k]] for k, v in IN5.items()] + [[a, "", b, "", c] for a, b, c in (("CO2 pressure over 20 % carbonate, 50 C, 10 % converted, psia", .023, "[S] read off figure 2-4, perhaps 20 % either way [A]"), ("water pressure over it at 50 C, psia", 1.6, "[S] figure 2-5"),
        ("carbonate, mol per litre", C_K, "[D] on [S]"), ("CO2 in air, ppm", 420, "[N]"), ("share of CO2 taken from the air", TAKE, "[A, N]"), ("packing wetted and in use", WETTED, "[A, N]"), ("lean over rich conversion", .5, "[D] least steam"), ("lean-rich approach, K", 5, "[A]"), ("vacuum pump efficiency", .6, "[A]"),
        ("outdoor air Iceland / Kenya, C", "5 / 18", "[A]"), ("cooled steam Iceland / Kenya, C", "15 / 24", "[A]"), ("cooling tower for design C, $/kWth", TOWER, "[D] on [S]: NETL cooling-water system $46.1 M for 656 MWth, 2011"), ("vacuum column packing height, m", COLH, "[A]; DOE report 16-19 m for a wider swing [S]"), ("vapour load factor, Pa^0.5", FFAC, "[A]"),
        ("lean-rich exchanger, $/m2", HX, "[A]"), ("vacuum pumps at 4,400 m3 of gas per t, $ per t/y", VACP, "[D] on [S]: DOE report $20 M at 3 psia, 1.4 to 2025 and about 3.5 Mt/y [A]; scaled with gas volume"), ("solution pumps, $ per t/y at 300 m3/t", PUMPS, "[A]"), ("share of the station's condenser heat used at most", SHARE, "[A]"), ("station condenser heat Iceland, MW", sig(HOSTMW["Iceland"]), "[D] on [S], N; an average station"), ("station condenser heat Kenya, MW", sig(HOSTMW["Kenya"]), "[D] on [S], N; one of three plants"), ("plants before the stable state", STABLE, "[A] as iceland4_s20"),
        ("tower-air unit of design C, Iceland, Mt/y", sig(SIZEMAX["C"]["Iceland"]), "[D] on [A] as iceland4_s20"), ("tower-air unit of design C, Kenya, Mt/y", sig(SIZEMAX["C"]["Kenya"]), "[D] on [A] as iceland4_s20"),
        ("gate: heat at most, times plan (gated reading only)", 1.3, "[A]"), ("gate: surface at most, times plan (gated reading only)", 1.6, "[A]"))]
    write("inputs.csv", ["input", "low", "mode", "high", "tag"], inp + [[("" if a[0][:9] == "inherited" else "iceland4_s20: ") + a[0], *a[1:]] for a in list(csv.reader(open(os.path.join(ROUTES, "iceland4_s20", "inputs.csv"), newline="")))[1:]])
    for f in ("rate.csv", "steam_limit.csv", "sizing.csv", "budget.csv", "spread.csv", "tests.csv", "ratios.csv"): print("==", f); print(open(os.path.join(HERE, f)).read())
if __name__ == "__main__": main()
