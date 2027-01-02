#!/usr/bin/env python3
"""Fourth design for air capture beside geothermal stations on basalt: each step removes a part of the gap between "works" and "expected" by a
design choice that is paid for. AI desk model; nothing measured. Standard library, random.Random(20261231), 200,000 draws.
2025 USD per net tonne, class A, 7.5 %. Plant prices, risks and functions are imported from ../iceland3_s20 and ../iceland_s20.
Tags: M measured at a working plant, S page opened, U search summary, D derived, A assumed."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.path.abspath(os.environ.get("ROUTES", os.path.join(HERE, "..")))
os.environ["ROUTES"] = ROUTES
ns = {"__name__": "sibling", "__file__": os.path.join(ROUTES, "iceland3_s20", "iceland3_s20.py")}
exec(compile(open(ns["__file__"], encoding="utf-8").read(), "iceland3_s20", "exec"), ns)          # main() is not run; no file is written
B = ns["B"]; sig, ANN, Q, KEYS, C0, FALL, N, T = (B[k] for k in ("sig", "ANN", "Q", "KEYS", "C0", "FALL", "N", "tri_arr"))
SITES = ("Iceland", "Kenya"); IX = {k: i for i, k in enumerate(KEYS)}; STABLE = 30      # second red team: a count nearer to what geothermal stations could host (100 before)
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
# ------------------------------------------------ new inputs (low, mode, high)
NEW = dict(gly_kg=(1.5, 5., 25.), gly_usd=(1.6, 2.1, 3.2), host=(.87, .96, .98), rel_plain=(.72, .95, .98), rel_spared=(.82, .96, .98), uptake=(.70, 1., 1.05),
           ret=(.3, .65, .8), brine_usd=(1., 3., 10.), well_musd=(1.5, 2.5, 5.), well_kgs=(30., 46., 132.), field=(1., 3., 8.), credit=(0., .01, .05), retval=(.4, .7, 1.), ice=(0., .02, .08))
TAGS = dict(gly_kg="[A]; no loss per tonne found", gly_usd="[D] on [S] glycine 12,500-15,100 CNY/t and potash $935/t, plus 15 % freight [A]", host="[A]", rel_plain="[A], set so that the three reproduce iceland3_s20's mean output",
            rel_spared="[A]; a spared amine unit (Quest) reports about 98 % [U]", uptake="[A]", ret="[A]; share of the boiled-off steam the heating plant takes over the year", retval="[A]; worth of that heat against steam", ice="[A]; output of the outdoor half, Iceland only", brine_usd="[A]", well_musd="[A]", well_kgs="[S] Hellisheidi draft permit: 46 a well at one site, 132 at another; low end [A]", field="[A]", credit="[A]; Orca audit stored 241.47 of 241.64 t captured [S, sibling]")
SPARE, SPARED, AREA, RECL, EXCH, METER = .25, .15, .20, 8., 15., .5        # [A]
GLY_HEAT = tuple(x * 4. / 2.8 for x in (2., 2.8, 6.))         # after the source audit: glycinate release heat without catalyst, MWh/t, centred on 4.0 [A], one laboratory source
SOLID = 1.44 * 4. / 2.8      # scaled with the release heat, which was raised from 2.8 to 4.0 (1.44 before the second red team)
DH_SHARE = .5                # share of fields with a district-heating customer for the returned heat [A]
#                                                             # MWh/t: reaction 3.68 + solution 1.5 GJ, measured in a calorimeter for 3 M sarcosinate [U]; never returned
BAR, KG_GATE, Q_GATE, SITE_GATE, MISREAD, FIELD_TEST = 35., 10., 4.5, 1.2, .15, 3e6 / .70     # [A]
SIZE3 = ns["SIZE"]; SIZE4 = {"Iceland": .17, "Kenya": .16}; SIZES = {"Iceland": .34, "Kenya": .32}; COLD = {"Iceland": 2.07, "Kenya": 1.}; FAN = 135.; SPARE_MAX = .40; PILOT = 100e6
DEARER = 1 + .25 * math.log(BAR / 21) / math.log(110 / 21)                 # compressor price: 21 bar was 75 % of a 110 bar machine [D on A]
BRINE_MWH = 385 * 4.3 * 35 / 1000 * 8766                                  # Olkaria brine from 150 to 115 C, 1 kg/s per MWe: MWh a year [D on A, S]
WATER = {"Iceland": 61 * 21 / BAR, "Kenya": 1.5 * 61 * 21 / BAR}          # t water per t CO2; Kenya warmer water [D on S; A]
CPLUS = 8.314 * 300 * math.log(BAR / 21) / .044 / 3600 / .72              # extra compression, kWh/t
rng = random.Random(B["SEED"] + 4); Z = [tuple(rng.random() for _ in range(15)) for _ in range(N)]
inv = {k: T(v) for k, v in NEW.items()}; STEPS = "GOHWMPSE"; DESIGN = {"Iceland": "GOHWPS", "Kenya": "GOHWPS"}      # checker: meters (M) and station power (E) taken out; they are tests
AUTHOR = dict(steps=STEPS, spare=None, sg=1.2, gate=True, clogcut=True, depl=1.)          # the author's published design
BUS = {"Iceland": (22., 35., 58.), "Kenya": (60., 73., 100.)}; WIRE = 9.; TOWER = {"Iceland": .17 * 125 / 303, "Kenya": .22 / 3}   # tower air of an average station, not the largest: Iceland's six main ones average 125 MW; Olkaria has three

# the wet surface comes from an uptake per square metre at the CO2 content of the incoming air; on the way through the air is depleted, so the
# average driving force is lower by y/ln(1/(1-y)). Added by the checker: more surface, packing, solvent on it, depth, fan energy and fan capital.
DEPL = math.log(1 / (1 - B["TAKE"])) / B["TAKE"]
RHO = 1.18 * B["CO2_KG"]; FIXPA = 61 * 3.6e6 * .70 * .745 * RHO / 1000 - 7 * 9.7; FANCAP = .25     # Pa outside the packing [D on S, Keith 2018]; fans' share of shell price [A]
DP_OUT = B["pdrop"] * (1 + FAN / B["KWH"]["fans"])
def depletion(os_, cold, depl):
    """extra fan kWh per t and extra shell $ per t/y from packing that is deeper by the factor depl (same face area and speed)"""
    kwh = capital = 0.
    for w, dp0, c in ((1 - os_, B["pdrop"], 1.), (os_, DP_OUT, cold)):
        d0 = B["fill"] * (1 + AREA) * c * B["TAKE"] * 1.4 * RHO * B["YR"] * .9 / 1000 / 210     # depth, m: 210 m2/m3 [S], 1.4 m/s [A]
        extra = min(dp0 - FIXPA, 9.7 * d0) * (depl - 1)
        kwh += w * extra / (RHO * B["TAKE"]) * 1000 / .65 / 3.6e6; capital += w * 192 * .5 / B["TAKE"] * FANCAP * extra / dp0
    return kwh, capital
def sim(site, steps="", draws=N, first=False, works=False, ov=None, size=None, n=STABLE, gate=False, clogcut=False, depl=DEPL, spare=0., spared_on=True, rel=1., cold=None, close=None, sg=9., misread=MISREAD):
    # checker: no spare cells sized from a pilot, and no choosing of fields (figure (c) is for an average site); sg=1.2, spare=None restore them
    ov = dict(ov or {})
    if "G" in steps and "heat" not in ov: ov["heat"] = GLY_HEAT
    if "E" in steps and "pel" not in ov: ov["pel"] = BUS[site]
    f = {k: T(ov.get(k, v)) for k, v in B["spec"](site).items()}; g = {k: (T(ov[k]) if k in ov else inv[k]) for k in NEW}
    out = "S" in steps; size = size or (SIZES if out else SIZE4 if "H" in steps else SIZE3)[site]; TD = B["TODAY"]; x35, x70 = (size / .1) ** -.35, (size / .1) ** -.7
    overp = T((1., 1.4, 2.5)); loc = B["S"][site]["loc"]
    os_ = max(0., 1 - TOWER[site] / size)                  # share on outdoor air
    tot = [0.] * 8; nets = 0.; cs = []; passed = 0; seen = 0; us = 0.
    for q, z, x in zip(Q[:draws], Z, ns["X"]):
        mid = works
        P = lambda k: .5 if mid else q[IX[k]]
        d = {k: (B["spec"](site)[k][1] if mid else h(q[IX[k]])) for k, h in f.items()}
        if mid: d.update({k: ov[k][1] for k in f if k in ov})
        v = {k: (ov.get(k, NEW[k])[1] if mid else h(z[i])) for i, (k, h) in enumerate(g.items())}
        # --- solvent
        kg, usd, fillf, recl, sfill = d["kg"], d["usdkg"], 1., 0., 80.
        if "G" in steps:
            if not mid: kg = g["gly_kg"](q[IX["kg"]])
            else: kg = v["gly_kg"]
            usd, fillf, recl, sfill = v["gly_usd"], 1 + AREA, RECL, 42.
        heat, sitef = d["heat"], d["site"]
        # --- pilot gate: a test since the red team, not carried (the conventions average the spread; a failed technology is counted in (d))
        if "P" in steps and (gate or sg < 9) and not mid and not first:
            seen += 1; mis = z[14] < misread
            tech = kg <= ov.get("kg_gate", KG_GATE) and heat <= ov.get("q_gate", Q_GATE)
            if gate and not tech and not mis: continue
            passed += 1
            if sitef > sg and not mis: sitef = f["site"](q[IX["site"]] * cdf(B["spec"](site)["site"], sg))      # rejected field: another one that passes is taken
        # --- output
        cells, spared = 1., 1.
        if "O" in steps:
            up = NEW["uptake"][1] if mid else g["uptake"](q[IX["u"]])
            sp = min(SPARE_MAX, max(0., 1 / up - 1)) if "P" in steps and gate and not first and z[14] >= MISREAD else SPARE
            if spare is not None: sp = spare
            u = v["host"] * v["rel_spared" if spared_on else "rel_plain"] * min(1., up * (1 + sp)); cells, spared = 1 + sp, 1 + SPARED * spared_on
            if mid: u = .90
        else: u = .90 if mid else d["u"] - ns["inv"]["out"](x[2])
        if site == "Iceland" and not mid: u *= 1 - os_ * v["ice"]
        if first: u = T((.2, .5, .85))(q[IX["u"]])
        clog = not mid and q[-2] < B["P_CLOG"]; closed = not mid and q[-1] < (B["P_CLOSE"] if close is None else close)
        u *= (.95 if clog and (clogcut or "W" not in steps) else 1.); half = .5 if closed else 1.; us += u
        wet = 1 - os_ + os_ * (cold or COLD[site])
        # --- capital
        fac = ns["FAC"][1] if mid else (1. if x[0] < ns["P_NOFAC"] else ns["inv"]["fac"]((x[0] - ns["P_NOFAC"]) / (1 - ns["P_NOFAC"])))
        learn = overp(P("price")) if first else (1 - d["lr"]) ** math.log2(n) * (1. if mid else d["price"])
        dutyf = .5 + .5 * (heat / 2.8) ** .65 if steps else 1.
        cp = (cells * (TD["packed cells"] + depletion(os_, cold or COLD[site], depl)[1] + B["fill"] * (fillf * wet * depl - 1)) * (sitef) + (TD["release"] * rel * dutyf + TD["compressor"] * (DEARER if "W" in steps else 1.)) * spared * x35 + TD["heat link"] * x35 * sitef
              + (EXCH * DH_SHARE if "H" in steps and site == "Iceland" else 0.) + recl + (WIRE if "E" in steps else 0.)) * fac * learn
        K = (cp + sfill * (.5 + .5 * depl) + TD["air duct"] * (1 - os_) + (ns["PIPES"][1] if mid else ns["inv"]["pipes"](x[1])) + (FIELD_TEST / size / 1e6 if "P" in steps and sg < 9 else 0.)) * loc
        # --- heat
        cost_q = heat * d["pheat"]
        if "H" in steps:
            if site == "Iceland": cost_q = (heat - DH_SHARE * v["ret"] * v["retval"] * max(0., heat - SOLID)) * d["pheat"]
            else:
                share = min(1., BRINE_MWH / (u * size * 1e6 * heat)); cost_q = heat * (share * v["brine_usd"] + (1 - share) * d["pheat"])
        # --- storage
        if "W" in steps:
            wells = WATER[site] * 1e6 / B["YR"] / v["well_kgs"] * 1e3 * 1.5                                     # wells per Mt/y of CO2, half in reserve
            stoK = wells * v["well_musd"] * (1.3 if site == "Kenya" else 1.) * (ANN + .03) * sitef; sto_u = v["field"]
        else: stoK, sto_u = 0., d["sto"] * sitef
        el = d["el"] + (CPLUS if "W" in steps else 0.) + FAN * os_ + depletion(os_, cold or COLD[site], depl)[0] * d["el"] / B["el_mid"]; cred = 0. if mid else (v["credit"] if "M" in steps else d["credit"])
        L = [K * ANN + stoK * 0, d["om"] * K * half, d["staff"] * x70 * half, u * half * kg * usd + B["fill"] * fillf * wet * depl * cells / d["life"] * half, u * half * el / 1000 * d["pel"], u * half * cost_q,
             stoK + u * half * (sto_u + (d["clog"] if clog else 0.)), u * half * (d["mrv"] + d["hostfee"] + (METER if "M" in steps else 0.))]
        net = u * half * (1 - .05 - el / 1000 * d["carbon"] - heat * .005) * (1 - cred)
        if first and q[-3] < 1 - (1 - .40) * (1 - .15): L = [L[0]] + [0.] * 7; net = 0.
        for j in range(8): tot[j] += L[j]
        nets += net; cs.append(sum(L) / net if net > 0 else math.inf)
        if mid: break
    cs.sort(); m = len(cs)
    return dict(e=sum(tot) / nets, lines=[t / nets for t in tot], net=nets / m, u=us / m, p10=cs[m // 10], p50=cs[m // 2], p90=cs[9 * m // 10], share=sum(c <= .2 * C0[site] for c in cs) / m, ok=passed / seen if seen else 1.)
def cdf(v, x):
    lo, m, hi = v
    return 0. if x <= lo else 1. if x >= hi else (x - lo) ** 2 / ((hi - lo) * (m - lo)) if x < m else 1 - (hi - x) ** 2 / ((hi - lo) * (hi - m))

def main():
    kk = {.16: sim("Kenya", "GOHWP", 50_000)["e"], .32: sim("Kenya", DESIGN["Kenya"], 50_000, size=.32)["e"]}
    R = {}; PN = B["PN"]; names = dict(G="G glycinate", O="O spared machines (no spare cells)", H="H heat returned (Iceland) / brine first (Kenya)", W="W 35 bar, wells priced one by one", M="M duplicate meters", P="P technology pilot (no selection in (c) since the red team)", S="S 0.34 or 0.32 Mt, part on outdoor air", E="E power at the station's busbar")
    st = []
    for s in SITES:
        ALL = DESIGN[s]; prev = None
        for i in range(len(ALL) + 1):
            steps = ALL[:i]; r = sim(s, steps, 200_000 if i in (0, len(ALL)) else 50_000); w = sim(s, steps, works=True)
            st.append([s, "iceland3_s20 reproduced" if i == 0 else "+ " + names[ALL[i - 1]], sig(w["e"]), sig(r["e"]), sig(r["e"] / C0[s], 3), "" if prev is None else sig(r["e"] - prev) if r["e"] != prev else "0"]); prev = r["e"]
        gate_ok = cdf(NEW["gly_kg"], KG_GATE) * cdf(GLY_HEAT, Q_GATE); never = PN; never_g = 1 - (1 - PN) * (gate_ok + (1 - gate_ok) * MISREAD)
        gated = sim(s, ALL, gate=True); first = sim(s, ALL, 50_000, first=True)
        R[s] = dict(c=r, w=w, gated=gated, never=never, never_g=never_g, d=(1 - never) * (r["e"] + PILOT / (STABLE * SIZES[s] * 1e6 * r["net"]) * ANN) + never * FALL[s], first=first, floor=sum(B["geo"]["commodity_floor"](s)), t=int(float(sig(SIZES[s] * 1e6 * r["net"]))), gate=gate_ok)
    write("steps.csv", ["place", "step_cumulative", "steady_works", "steady_expected", "ratio", "change"], st)
    share = (.30, .10, .09, .14, .08, .12, .13, .04)
    rows = [[B["NL"][j]] + [x for s in SITES for x in (sig(share[j] * .2 * C0[s]), sig(R[s]["w"]["lines"][j]), sig(R[s]["c"]["lines"][j]), sig(R[s]["c"]["lines"][j] - share[j] * .2 * C0[s]))] for j in range(8)]
    rows.append(["TOTAL"] + [x for s in SITES for x in (sig(.2 * C0[s]), sig(R[s]["w"]["e"]), sig(R[s]["c"]["e"]), sig(R[s]["c"]["e"] - .2 * C0[s]))])
    write("budget.csv", ["line"] + [h + "_" + s for s in SITES for h in ("allowed", "works", "expected", "gap")], rows)
    M = 50_000; tests = [["Kenya", "0.16 Mt instead of 0.32 Mt", sig(kk[.16]), sig(kk[.16] / C0["Kenya"], 3)]]
    for s in SITES:
        ALL = DESIGN[s]
        def t(lab, r): tests.append([s, lab, sig(r["e"]), sig(r["e"] / C0[s], 3)])
        k = lambda **a: sim(s, a.pop("steps", ALL), M, **a)
        t("design (first 50,000 draws)", k()); t("with the pilot gate (carried before the red team)", k(gate=True, clogcut=True, depl=1.)); t("surface as if the air kept all its CO2 (as before the packing correction)", k(depl=1.)); t("with the pilot gate and no misread pilots", sim(s, ALL, M, gate=True, ov=dict(q_gate=Q_GATE), misread=0.)); t("clogging also cuts output 5 % (as before the red team)", k(clogcut=True))
        t("the author's published design", k(**AUTHOR))
        t("add back meters", k(steps=ALL + "M")); t("add back station power", k(steps=ALL + "E")); t("add back choosing fields (site factor 1.2, test cost paid)", k(sg=1.2))
        t("spare cells sized by the pilot and fields chosen", k(spare=None, sg=1.2, gate=True))
        t("best well takes 60 kg/s, not 132", k(ov=dict(well_kgs=(30., 46., 60.))))
        if s == "Iceland": t("one unit of 0.015 Mt, the permitted room not named for Climeworks", k(size=.015)); t("one unit of 0.059 Mt, if the Climeworks allocation could also be used", k(size=.059)); t("sarcosinate, no spared machines, no heat return (no untested element but the wells and pilot)", k(steps="WPS", spared_on=False))
        for c in ALL: t("design without step " + c, k(steps=ALL.replace(c, "")))
        t("solvent loss as iceland3_s20's range (1 / 4 / 20 kg)", k(ov=dict(gly_kg=(1., 4., 20.))))
        t("solvent loss three times the range", k(ov=dict(gly_kg=(4.5, 15., 75.), kg_gate=30.)))
        t("solvent loss 5 kg always", k(ov=dict(gly_kg=(5., 5.000001, 5.00001))))
        t("credit shortfall as before (0 / 3 / 15 %)", k(ov=dict(credit=(0., .03, .15))))
        t("release train no better for its spares", k(ov=dict(rel_spared=NEW["rel_plain"])))
        t("uptake range 50 / 90 / 105 %", k(ov=dict(uptake=(.50, .90, 1.05))))
        t("no heat returned" if s == "Iceland" else "brine costs as steam", k(ov=dict(ret=(0., .00001, .0001)) if s == "Iceland" else dict(brine_usd=(3., 8., 20.))))
        t("wells at twice the price", k(ov=dict(well_musd=(3., 5., 10.)))); t("46 kg/s is the best a well does", k(ov=dict(well_kgs=(20., 35., 46.))))
        t("capital falls 5 % a doubling", k(ov=dict(lr=(.02, .05, .08)))); t("no factory saving and 5 % a doubling after 30 plants", k(ov=dict(lr=(.02, .05, .08)), n=30))
        t("gate at 7 kg and 3.5 MWh", k(ov=dict(kg_gate=7., q_gate=3.5), gate=True))
        for n in (1, 10, 100, 300, 1000, 10000): t("after %d plants" % n, k(n=n))
        t("spare cells 25 % everywhere", k(spare=.25)); t("spare cells sized by the pilot, as published", k(spare=None, gate=True)); t("no spared machines", k(spared_on=False)); t("neither", k(spare=0., spared_on=False))
        for z in ((.17, .5, .8) if s == "Iceland" else (.16, .5)): t("unit of %.2f Mt" % z, k(size=z))
        fee = B["IN"]["hostfee"]; zero = (0., 1e-6, 2e-6); t("station owner builds and charges itself no fee", k(ov=dict(hostfee=zero)))
        t("no closures", k(close=0.)); t("solvent loss 1 kg", k(ov=dict(gly_kg=(1., 1.000001, 1.00001)))); t("heat 2 MWh", k(ov=dict(heat=(2., 2.000001, 2.00001))))
        if s == "Iceland":
            t("stack 1: 0.5 Mt and no fee", k(size=.5, ov=dict(hostfee=zero))); t("release plant at half price", k(rel=.5)); t("stack 2: that and half-price release plant", k(size=.5, rel=.5, ov=dict(hostfee=zero)))
            t("stack 3: solvent loss 1 kg and heat 2 MWh", k(ov=dict(gly_kg=(1., 1.000001, 1.00001), heat=(2., 2.000001, 2.00001))))
        def old(lab, **g):
            keep = {a: globals()[a] for a in g}; globals().update(g); t(lab, k(n=g.get("STABLE", STABLE))); globals().update(keep)
        before = dict(STABLE=100, SOLID=1.44, TOWER={"Iceland": .17, "Kenya": .22}, DH_SHARE=1.)
        old("as before the second red team", **before)
        for a, lab in (("STABLE", "100 plants"), ("SOLID", "heat that cannot be returned 1.44 MWh"), ("TOWER", "tower air of the largest station"), ("DH_SHARE", "a district-heating customer at every field")): old("only this put back: " + lab, **{a: before[a]})
        old("heat split as the thesis: 2.73 MWh cannot be returned", SOLID=2.73)
        scaled = lambda m: tuple(x * m / 2.8 for x in (2., 2.8, 6.))
        for m_ in (2.8, 3.1, 5.1): t("heat centred on %.1f MWh" % m_, k(ov=dict(heat=scaled(m_))))
        t("heat centred on 5.1 MWh, with the pilot gate", k(ov=dict(heat=scaled(5.1)), gate=True))
        t("ordinary drift eliminator, 0.02 % (about 70 kg more)", k(ov=dict(gly_kg=(71.5, 75., 95.), kg_gate=1e9)))
        t("release plant price +40 %", k(rel=1.4)); t("outdoor cells need 3 times the surface", k(cold=3.))
        t("returned heat worth as much as steam", k(ov=dict(retval=(.9999, 1., 1.0001))))
        # the floor of this family: every shortfall gone, central prices; then each engineering input at its best end
        best = {a: (b[0], b[0] + 1e-6, b[0] + 2e-6) for a, b in B["spec"](s).items() if a not in ("u", "lr", "price")}; best.update(price=(.75, .750001, .750002), heat=(GLY_HEAT[0], GLY_HEAT[0] + 1e-6, GLY_HEAT[0] + 2e-6))
        best.update({a: (b[0], b[0] + 1e-6, b[0] + 2e-6) for a, b in NEW.items() if a not in ("host", "rel_plain", "rel_spared", "uptake", "ret", "retval", "well_kgs")}); best.update({a: (NEW[a][2] - 2e-6, NEW[a][2] - 1e-6, NEW[a][2]) for a in ("ret", "retval", "well_kgs")})
        t("FLOOR of the family 1: everything works, central values", sim(s, ALL, 1, works=True)); t("FLOOR of the family 2: every input at its best end", sim(s, ALL, 1, works=True, ov=best))
        L = R[s]["c"]["lines"]; g_ = R[s]["gated"]; dg = (1 - R[s]["never_g"]) * (g_["e"] + PILOT / (STABLE * SIZES[s] * 1e6 * g_["net"]) * ANN) + R[s]["never_g"] * FALL[s]; tests.append([s, "(d) with the pilot gate's failures added to the 62 % (carried before the red team)", sig(dg), sig(dg / C0[s], 3)]); tests.append([s, "expected, if equipment and its upkeep were free", sig(sum(L[2:])), sig(sum(L[2:]) / C0[s], 3)])
    # fields that already inject: 40,000 t a year permitted to the second air-capture plant, little used
    a = sim("Iceland", DESIGN["Iceland"], M)["lines"][6]; gross = SIZES["Iceland"] * 1e6 * R["Iceland"]["c"]["u"]; sh = 38000 / gross
    tests.append(["Iceland", "Hellisheidi only: %.0f %% of the gas into the second plant's spare permitted wells, at field cost only" % (100 * sh), sig(R["Iceland"]["c"]["e"] - sh * (a - 7)), sig((R["Iceland"]["c"]["e"] - sh * (a - 7)) / C0["Iceland"], 3)])
    write("tests.csv", ["place", "case", "steady_expected", "ratio"], tests)
    hdr = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(",")
    lh = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    rat, led, spr = [], [], []; low = {r["situation"]: float(r["C0_low"]) for r in csv.DictReader(open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv"), newline=""))}
    for s in SITES:
        r = R[s]; c0 = C0[s]; yn = lambda v: "yes" if v <= .2 * c0 else "no"; c = r["c"]
        rat.append([s + ": geothermal heat beside basalt", B["PLACE"][s], "A", sig(c0), sig(.2 * c0), "glycinate unit of %.2f Mt/y per field, %s, 35 bar" % (SIZES[s], "about four fifths on outdoor air, heat returned where a network exists" if s == "Iceland" else "about three quarters on outdoor air, reinjected brine first"), STABLE, sig(r["floor"]), sig(r["w"]["e"]), sig(c["e"]), sig(r["d"]), sig(r["never"], 2), sig(r["first"]["e"]),
                    sig(r["floor"] / c0, 2), sig(r["w"]["e"] / c0, 3), sig(c["e"] / c0, 3), sig(r["d"] / c0, 3), yn(c["e"]), yn(r["d"]), r["t"], "equipment capital with upkeep; rests on assumed solvent loss, output and heat return"])
        for v, x, lo in (("current cost (T3)", c0, low[s.lower()]), ("floor (T3)", r["floor"], r["floor"]), ("if it works (T3): after %d plants" % STABLE, r["w"]["e"], r["floor"]), ("steady expected (S20)", c["e"], c["p10"]), ("steady expected (S20) with pilot gate", r["gated"]["e"], r["gated"]["p10"]), ("expected (E20)", r["d"], c["p10"]), ("expected (E20): first plant", r["first"]["e"], r["first"]["p10"])):
            led.append(["iceland4_s20 " + s, v, "sibling baseline (routes/baseline_t3)" if v[:3] == "cur" else "AI calculation", 2025, "", "", sig(x), sig(lo), "A", sig(r["t"] / 1e6, 2), "capital, upkeep, staff, solvent, packing, power, heat, storage, wells, monitoring, host fee, field tests, net factor", ("PAPER CASE: " if x <= 100 else "") + ("audited cost" if v[:3] == "cur" else "no such plant; permits, land, grid link"), "equipment capital", "iceland3_s20;iceland_s20;permit;glycine;ochedi2024", "D"])
        spr.append([s, sig(c["e"]), sig(c["p10"]), sig(c["p50"]), sig(c["p90"]), sig(c["share"], 2), sig(c["u"], 3), sig(r["gated"]["e"]), sig(r["gate"], 2), sig(r["never"], 2)])
    write("ratios.csv", hdr, rat); write("ledger.csv", lh, led)
    write("spread.csv", ["place", "steady_expected", "p10", "median", "p90", "share_of_draws_at_or_below_20pct", "mean_output", "with_pilot_gate", "technology_pilot_passes", "never_stable"], spr)
    buf = .5 * 24 / 8766 * 76; inp = [[k, *[sig(x) for x in v], TAGS[k]] for k, v in NEW.items()]
    inp += [["gly_heat", *[sig(x) for x in GLY_HEAT], "[A]; one thesis, laboratory membrane rig, 3 M, no catalyst: 7.8 GJ sensible + 2.0 reaction + 1.9 vapour = 3.25 MWh with 90 % vapour-heat recovery, which the design does not buy"]]
    inp += [[a, "", b, "", c] for a, b, c in (("spare packed cells (a test)", SPARE, "[A]"), ("added for spared machines, share of release and compressor", SPARED, "[A]"), ("extra surface for glycinate", AREA, "[A]"), ("reclaimer, $ per t/y", RECL, "[A]"), ("heat-return exchangers, $ per t/y", EXCH, "[A]"), ("meters, $/t", METER, "[A]"),
             ("heat that cannot be returned, MWh/t", SOLID, "[U] calorimetry on sarcosinate, 1.44, scaled with the release heat"), ("dissolving pressure, bar", BAR, "[A]; permit maximum read 21-22"), ("gate: solvent loss, kg (gated test only)", KG_GATE, "[A]"), ("gate: heat, MWh (gated test only)", Q_GATE, "[A]"), ("gate: site factor (author's; not used, a test)", SITE_GATE, "[A]"), ("pilot misreads (gated test only)", MISREAD, "[A]"), ("field test, $ per plant built (author's; not used)", sig(FIELD_TEST), "[A]"),
             ("unit Iceland, Mt/y", SIZES["Iceland"], "[A]; about four fifths on outdoor air"), ("unit Kenya, Mt/y", SIZES["Kenya"], "[A]; about three quarters on outdoor air"), ("station power Iceland, low $/MWh", 22, "[D] on [U]: inherited less about $5 transmission; mode 35, high 58"), ("station power Kenya, low $/MWh", 60, "[A] around 73 [U] and a $70 ceiling [S]; mode 73, high 100"), ("power connection, $ per t/y", WIRE, "[A]"), ("wet surface in Icelandic air against 25-30 C", 2.07, "[D] on [S] flux 1.3e-5 to 8e-5 from -5 to 45 C"), ("extra fan power outdoors, kWh/t", FAN, "[N] iceland2_s20"), ("technology pilot, $, in (d)", sig(PILOT), "[A]"), ("most spare cells after the pilot (author's; not used)", SPARE_MAX, "[A]"), ("water per t CO2, Iceland", sig(WATER["Iceland"]), "[D] on [S]"), ("rejected: two half trains against one, cost ratio", sig(2 * .5 ** .65), "[D] on [S] exponent"), ("rejected: 12 h solvent buffer, $ per t/y", sig(buf * 150 + buf * 113 * 2.1), "[D] on [A] $150/m3"))]
    write("inputs.csv", ["input", "low", "mode", "high", "tag"], inp + [["inherited: " + a[0], *a[1:]] for a in list(csv.reader(open(os.path.join(ROUTES, "iceland3_s20", "inputs.csv"), newline="")))[1:]])
    for f in ("steps.csv", "budget.csv", "spread.csv", "tests.csv", "ratios.csv"): print("==", f); print(open(os.path.join(HERE, f)).read())
if __name__ == "__main__": main()
