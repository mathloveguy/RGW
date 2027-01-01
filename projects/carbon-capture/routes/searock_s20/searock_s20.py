#!/usr/bin/env python3
"""Fine dunite in the sea off Norway on the stable-state 20 % footing (S20). Standard library only, no network, deterministic.
Imports the sibling design rock_sea_t3 without changing it. 2025 USD per net tonne of CO2 from air, class A."""
import contextlib, csv, io, math, os, random, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); N = 200000; SEED = 20261231
def find():                                        # the routes folder: beside this one, or given as first argument while building
    for p in ([sys.argv[1]] if len(sys.argv) > 1 else []) + [os.path.join(HERE, "..")]:
        if os.path.exists(os.path.join(p, "rock_sea_t3", "rock_sea_t3.py")): return p
    raise SystemExit("rock_sea_t3 not found")
def load():
    tmp = tempfile.mkdtemp()
    with open(os.path.join(find(), "rock_sea_t3", "rock_sea_t3.py"), encoding="utf-8") as f: src = f.read()
    src = src[:src.index("\nres, ratios, tree, led")]; ns = {"__name__": "sibling", "__file__": os.path.join(tmp, "x.py")}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "rock_sea_t3", "exec"), ns)
    shutil.rmtree(tmp); return ns
R = load(); sf = R["sf"]; T = 9.; C0 = 799.; TGT = .2 * C0
def out(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
SEAUP = .72                                        # mol CO2 per mol alkalinity kept at this coast [S range, A point]
GROSS = R["GROSS"]; OL = .85; GRID = R["GRID"]

# ---------- 1. what has been measured ----------
def law(d_um, Tc, pH=8.1):                         # first-year loss by the rate law for one grain size
    v = R["k_rate"](Tc, pH) * R["ROUGH"] * R["VM"] * R["YR"] * 1e6; return R["frac"](d_um / 2 / v, 1.)
def law_psd(d50, Tc, phi=1.):
    return sum(R["frac"](d / 2 / (R["shrink"](Tc) * phi), 1.) for d in R["psd"](d50)) / 9
up = lambda loss: loss * GROSS * SEAUP * 1e6       # g CO2 per t olivine and year
ev = []
def evr(what, d, Tc, dur, load_, loss, ref, signal, note): ev.append((what, d, Tc, dur, load_, sf(100 * loss) if loss != "" else "", sf(100 * ref) if ref else "", sf(loss / ref) if ref and loss != "" else "", sf(up(loss)) if loss != "" else "", signal, note))
tank = {}
for name, d, ld in (("fine, 6 %", 34, 14), ("fine, 10 %", 34, 23), ("coarse, 10 %", 158, 23)):
    r = [x for x in R["ev"] if x[0] == name][0]; a, b6, b9, p = (float(r[i]) / 100 for i in (2, 3, 4, 5)); tank[name] = (a, b6, b9, p)
    evr("sea-bed tanks, Belgium, " + name + ", by alkalinity over control", d, 11, "22 months", ld, a, p, "yes", "mean of the whole run; most of the gain came in the first 6 months")
    evr("same, by nickel leaving, month 6", d, 11, "at month 6", ld, b6, p, "yes" if d < 100 else "no", "a lower limit: nickel can stay in the sediment")
    evr("same, by nickel leaving, month 9", d, 11, "at month 9", ld, b9, p, "yes" if d < 100 else "no", "as above")
m9 = {"fine, 6 %": 4.64 - 4.21, "fine, 10 %": 4.52 - 4.21, "coarse, 10 %": 4.28 - 4.21}   # mmol/m2/d over control, session 6 [S]
for k, d, ld in (("fine, 6 %", 34, 14), ("fine, 10 %", 34, 23), ("coarse, 10 %", 158, 23)):
    kg = R["LAYER"] * (.06 if "6 %" in k else .10); ol = .69 if "fine" in k else .83
    evr("same, alkalinity over control in month 9 alone, " + k, d, 11, "at month 9", ld, m9[k] * 1e-3 / 4 * 145.1 * 365 / (kg * 1000 * ol), tank[k][3], "no", "within the noise of the control")
g_core = 4.4781; molol = g_core * .888 / 145.1; si = (7.17e-11 + 1.48e-10) / 2
core_area = si * 86400 * 1e6 / ((1.12) / 7.52)     # cm2, inferred from the paper's ratio of alkalinity to silicon
load_core = g_core / core_area * 10                # kg/m2
evr("Baltic cores, CO2-rich water without oxygen (pH 7.44), by silicon", 25, 12.5, "25 days", sf(load_core), si * R["YR"] / molol, law(25, 12.5, 7.44), "yes", "fresh grains; load inferred; alkalinity gain 11 mmol/m2/d; the authors put their rate at about 1.6 times the rate law")
evr("Baltic cores, water with oxygen, by alkalinity over control", 25, 12.5, "about 70 days", sf(load_core), (.634 - .412) * 10 * 1e-3 / 4 * 145.1 * 365 / (load_core * 1000 * .888), law(25, 12.5), "no", "scatter 40 and 73 %: the authors could not evaluate olivine dissolution")
evr("beach reactors with sand, turbulent", 500, 16.3, "21 days", "", R["S0"], R["surf_law"], "yes", "scatter about half the value")
evr("beach reactors, olivine alone", 500, 16.3, "21 days", "", R["S0b"], R["surf_law"], "yes", "")
evr("FIELD: Southampton, New York, 650 t on a beach", 490, "", "12 months", "", "", None, "no", "no dissolution rate; water alkalinity never differed from controls; olivine in the sampled layer fell from 40.5 to 0 % by day 327, which the authors put down to waves and tide moving it")
evr("FIELD: Duck, North Carolina, 8,300 t at 7-8 m", "sand", "", "since 2024", "", "", None, "no", "no rate published in anything read")
for d in (5, 34): evr("ASSUMED by rock_sea_t3 (0.4 of the law), 9 C", d, 9, "for decades", "", law_psd(d, 9., .4), law_psd(d, 9.), "assumption", "")
out("rate_evidence.csv", "trial grain_um temp_C duration load_kg_per_m2 olivine_loss_pct_per_y rate_law_pct_per_y share_of_rate_law g_CO2_per_t_olivine_per_y signal_resolved note".split(), ev)
PHI_AT = (tank["fine, 6 %"][0] / tank["fine, 6 %"][3] + tank["fine, 10 %"][0] / tank["fine, 10 %"][3]) / 2
PHI_NI = sum(tank[k][i] / tank[k][3] for k in ("fine, 6 %", "fine, 10 %") for i in (1, 2)) / 4

# ---------- 2. nickel ----------
NI = 36 * 58.7; CR = 30 * 52.0                     # mg per kg of the fine rock [S]
BULK = (1 - .41) * 2630                            # dry kg per m3 of sand bed [S, tank]
def allow(limit, bg, h, metal): return max(limit - bg, 0) * BULK * h / metal
nk = []
for lab, lim, metal, bgs in (("nickel, Norway class II (no chronic effect)", 42, NI, (5, 15, 30)), ("nickel, Norway class III (short-term effect)", 271, NI, (15,)), ("chromium, Norway class II", 660, CR, (40,))):
    for bg in bgs:
        for h in (.05, .10):
            L = allow(lim, bg, h, metal); nk.append((lab, lim, bg, h * 100, sf(L), sf(2000e6 * L / 1e9), sf(2000e6 * L / 25 / 1e6), sf(25e9 / L / 1e6)))
for L in (.059, 1.4): nk.append(("nickel, published olivine guideline (Flipkens 2021)", "", "", "", L, sf(2000e6 * L / 1e9), sf(2000e6 * L / 25 / 1e6), sf(25e9 / L / 1e6)))
out("nickel.csv", "limit mg_per_kg background_mg_per_kg mixed_depth_cm rock_ever_kg_per_m2 rock_ever_on_2000_km2_Mt thousand_t_rock_per_y_on_2000_km2_over_25_y km2_needed_for_1_Mt_rock_per_y_over_25_y".split(), nk)
LN = allow(42, 15, .10, NI); QN = 2000e6 * LN / 25 / 1000.   # t rock a year on one coast
# ---------- 3. cost ----------
SC = {"N": (QN, 4e6, 1.25), "M": (1e6, 5e6, 1.)}   # t rock/y; monitoring $/y; dearer small works (sibling's 1.25) [N]
def parts(d, sc):
    L, e, em = R["rock_cost"]("Norway", "M", d, "works"); f = SC[sc][2]
    cap = (e * R["MILLCAP"] + R["CRUSHCAP"][1]) * R["CC"][1] * 1.12 * f
    return sum(L.values()) * f - cap, cap, SC[sc][1] / SC[sc][0], em, e, L
PV = {}
def pv(d, v):
    if d not in PV: PV[d] = [R["grains"](d, math.exp(-9 + .1 * i))[1] for i in range(141)]
    t = (math.log(v) + 9) / .1; i = min(max(int(t), 0), 139); u = min(max(t - i, 0), 1); return PV[d][i] * (1 - u) + PV[d][i + 1] * u
SH = R["shrink"](T)
def steady(d, phi, keep, sc, sea=SEAUP, wait=True):
    var, cap, m, em, e, L = parts(d, sc); x, p = R["grains"](d, SH * phi); g = OL * GROSS * keep * sea
    n = g * (p if wait else x) - em; c = var + cap + m
    return (c / n if n > 0 else float("inf")), c, n, g * x - em
def choose(phi, keep, sc): return min((steady(d, phi, keep, sc)[0], d) for d in GRID)[1]
rr = random.Random(SEED); tri = lambda a, b, c: rr.triangular(a, c, b); DR = []
for _ in range(N):
    DR.append((math.exp(rr.gauss(0, .4)), tri(.6, .9, 1.0), tri(0., .1, .4), tri(.9, 1., 1.05), tri(.5, 1., 1.25), tri(.60, .72, .80) / .72,
               math.exp(-tri(.25, .52, 1.04) * tri(.2, .35, .7)), tri(.75, .92, 1.), tri(.8, 1.05, 1.8), tri(.6, 1., 2.), rr.expovariate(.02), rr.random()))
ONE = (1.,) * 10 + (1e9, 1.)
NAMES = ["rate differs by site", "rate fades with time", "burial or drift out of reach", "rock grade", "alkalinity kept in the sediment", "uptake from air", "verifier's deduction", "weather days lost", "cost of rock work", "monitoring cost", "closure by order, 2 % a year", "3 % of sites give nothing"]
def expect(d, phi, keep, sc, on=None, n=N, pick=None, wait=True):
    var, cap, m, em, e, L = parts(d, sc); Q = SC[sc][0]; g0 = OL * GROSS * keep * SEAUP; C = W = PH = 0.; k = 0
    for dr in DR[:n]:
        s, fd, bu, o, kp, se, cr, w, hc, ms, Y, dead = dr if on is None else tuple(x if i in on else ONE[i] if i != 2 else 0. for i, x in enumerate(dr))
        if pick and s < pick: C += 4e6 / Q; continue
        k += 1; phys = g0 * o * min(kp * keep, 1.) / keep * (1 - bu) * se * (pv(d, SH * phi * s) if wait else 0) * fd
        yr = w * var * hc + cap * hc + m * ms; half = .5 * cap * hc
        if dead < .03: C += 3 * yr + 22 * half + 4e6 / Q; continue
        y = min(Y, 25.); C += y * yr + (25 - y) * half + 4e6 / Q; t = y
        if y < 25: C += 5 * m * ms; t = max(y - 3, 0.)        # five years of watching after an ordered closure; last three years' rock not credited
        W += t * w * (phys * cr - em); PH += t * w * (phys - em)
    return (C / W if W > 0 else float("inf")), W / n / 25 * Q, PH / n / 25 * Q
Q_NEVER = 1 - .35 * .35; ROAD = 55e6
def withroad(c, t): return c + ROAD / (1 - Q_NEVER) / (5 * 25 * t) if t > 0 else float("inf")
CASES = [("assumed rate, 0.4 of the law", .4, .8), ("long tank, by alkalinity", PHI_AT, 1.), ("long tank, by nickel", PHI_NI, .8)]
res, rat, led = [], [], []; HEAD = {}
for sc, lab in (("N", "fine rock, one coast inside the nickel limit"), ("M", "fine rock, 1 Mt a year moving over new sea bed")):
    for cn, phi, keep in CASES:
        for fixed in (None, 34):
            d = fixed or choose(phi, keep, sc); b, c_, n_, nx = steady(d, phi, keep, sc); ex, tc, tp = expect(d, phi, keep, sc); dd = withroad(ex, tc)
            bp = steady(d, phi, keep, sc, wait=False)[0]; HEAD[sc, cn, fixed] = (b, ex, dd, d, nx * SC[sc][0], tc)
            var, cap, m, em, e, L = parts(d, sc)
            res.append((lab, cn, sf(phi), "chosen" if not fixed else "tank-tested size", d, sf(e), sf(SC[sc][0]), sf(c_), sf(m), sf(n_), sf(b), sf(bp), sf(ex), sf(dd), sf(100 * b / C0), sf(100 * ex / C0), sf(100 * dd / C0), "yes" if ex <= TGT else "no", "yes" if dd <= TGT else "no", sf(nx * SC[sc][0]), sf(tc)))
out("results.csv", "design rate_case share_of_rate_law grain_rule grain_um kWh_per_t_rock t_rock_per_y usd_per_t_rock of_which_monitoring net_t_per_t_rock_discounted b_steady_if_works b_wait_not_charged c_steady_expected d_with_road b_pct c_pct d_pct passes_c passes_d net_t_per_y_if_works_undiscounted credited_t_per_y_expected_discounted".split(), res)

# the sibling's floor and the floor at this note's sea uptake
Fl = R["design"]("Norway", "M", R["best"]["Norway", "floor"], "floor", wait=False)["cost"]
# crossing: the share of the law at which (c) reaches 20 %
def cross(sc, keep, fixed=None, n=40000):
    f = lambda phi: expect(fixed or choose(phi, keep, sc), phi, keep, sc, n=n)[0]
    if f(20.) > TGT: return None
    lo, hi = .02, 20.
    for _ in range(22):
        mid = math.sqrt(lo * hi)
        if f(mid) > TGT: lo = mid
        else: hi = mid
    return hi
cr = []
def cross_b(sc, keep, fixed=None):
    f = lambda phi: steady(fixed or choose(phi, keep, sc), phi, keep, sc)[0]; lo, hi = .005, 20.
    if f(hi) > TGT: return None
    for _ in range(40):
        mid = math.sqrt(lo * hi); lo, hi = (mid, hi) if f(mid) > TGT else (lo, mid)
    return hi
for sc in "NM":
    for keep, kl in ((.8, "20 % of the alkalinity lost in the sediment"), (1., "rate already net of the sediment's loss")):
        for fixed in (None, 34):
            x = cross(sc, keep, fixed); d = (fixed or choose(x, keep, sc)) if x else fixed or ""
            cr.append((sc, kl, "chosen" if not fixed else "tank-tested size", d, sf(x) if x else "none up to 20 times the law", sf(x / PHI_AT) if x else "", sf(100 * law_psd(d, 9., x)) if x else "", sf(up(law_psd(d, 9., x)) * OL) if x else "", sf(100 * law_psd(34, 11., x)) if x else "", sf(cross_b(sc, keep, fixed) or 0)))
out("crossing.csv", "scale alkalinity grain_rule grain_um share_of_rate_law_where_c_is_20pct times_long_tank_rate olivine_loss_pct_in_first_year_9C g_CO2_per_t_rock_first_year same_share_as_pct_per_y_in_the_tank_34um_11C share_of_rate_law_where_b_is_20pct".split(), cr)

# gap from (b) to (c), one risk at a time added in order
gap = []
for sc in "NM":
    d = HEAD[sc, CASES[0][0], None][3]; prev = steady(d, .4, .8, sc)[0]; gap.append((sc, "if it works", sf(prev), "")); on = set()
    for i, nme in enumerate(NAMES):
        on.add(i); x = expect(d, .4, .8, sc, on=on, n=60000)[0]; gap.append((sc, "+ " + nme, sf(x), sf(x - prev, 2))); prev = x
out("gap.csv", ["scale", "risk_added_60000_draws", "usd_per_net_t", "added"], gap)

# sensitivity of (c)
sen = []
def add(name, sc, v): sen.append((sc, name, sf(v), sf(100 * v / C0), "yes" if v <= TGT else "no"))
for sc in "NM":
    d = HEAD[sc, CASES[0][0], None][3]; allr = set(range(12)); add("assumed rate, as ranked", sc, HEAD[sc, CASES[0][0], None][1])
    add("no fading of the rate (the author's change, reversed by the checker)", sc, expect(d, .4, .8, sc, on=allr - {1})[0])
    keepDR = DR[:]; DR[:] = [(1., .9, .1, 1., 1., 1., math.exp(-.52 * .35), .92, 1.05, 1., 1e9, 1.)]
    add("every input at its central value, no closures and no dead sites", sc, expect(d, .4, .8, sc, n=1)[0]); DR[:] = keepDR
    add("verifier credits everything removed", sc, expect(d, .4, .8, sc, on=allr - {6})[0]); add("only sites in the better half of rates are built, others stopped after a $4M pilot", sc, expect(d, .4, .8, sc, pick=1.)[0])
    add("no closure by order", sc, expect(d, .4, .8, sc, on=allr - {10})[0]); add("rate law in full", sc, expect(choose(1., .8, sc), 1., .8, sc)[0])
    add("full rate law, everything credited, no closure by order", sc, expect(choose(1., .8, sc), 1., .8, sc, on=allr - {6, 10})[0]); add("assumed rate, everything credited, no closure by order", sc, expect(d, .4, .8, sc, on=allr - {6, 10})[0])
    add("assumed rate, rock work costs as designed", sc, expect(d, .4, .8, sc, on=allr - {8})[0])
    s0 = SC[sc]; SC[sc] = (s0[0], s0[1] / 2, s0[2]); add("monitoring at half the price", sc, expect(d, .4, .8, sc)[0]); SC[sc] = s0
q0 = SC["N"]
for bg, h, nm in ((5, .10, "background nickel 5 mg/kg"), (30, .10, "background nickel 30 mg/kg"), (15, .05, "rock stays in the top 5 cm")):
    L = allow(42, bg, h, NI); SC["N"] = (2000e6 * L / 25 / 1000, q0[1], q0[2]); add(nm + " (%s thousand t of rock a year)" % sf(SC["N"][0] / 1000), "N", expect(choose(.4, .8, "N"), .4, .8, "N")[0])
for k in (5, 10): SC["N"] = (q0[0] * k, q0[1], 1.); add("%d times the area under one $4M programme (%s km2), works at full size" % (k, 2000 * k), "N", expect(choose(.4, .8, "N"), .4, .8, "N")[0])
SC["N"] = q0
out("sensitivity.csv", ["scale", "case", "c_usd_per_net_t", "pct_of_C0", "at_or_below_20pct"], sen)

# bridge from the sibling's own expected figure
def sib(all_sites, refuse):
    src = open(os.path.join(find(), "rock_sea_t3", "rock_sea_t3.py"), encoding="utf-8").read(); src = src[src.index("def expected("):src.index("\nres, ratios, tree, led")]
    if all_sites: assert src.count("if c and c < lam * go * 1.0") == 1; src = src.replace("if c and c < lam * go * 1.0", "if c")
    ns = dict(R); exec(src, ns); return ns["expected"]("Norway", "M", "mature", refuse=refuse)[0]
br = [("rock_sea_t3 as published: best quarter of sites built, 20 % refused", sf(sib(False, None))), ("no refusal (moved to (d))", sf(sib(False, 0.))), ("every site built, good or bad: an average site", sf(sib(True, 0.))), ("this note: its own risks, crediting, weather, burial, closure", sf(HEAD["M", CASES[0][0], None][1]))]
out("bridge.csv", ["step", "c_usd_per_net_t"], br)

inp = [("share of the rate law", "0.4; %s; %s" % (sf(PHI_AT), sf(PHI_NI)), "N; D on S; D on S", "carries the result; a thin-layer field trial settles it"), ("sea uptake, mol CO2 per mol alkalinity", "0.60-0.72-0.80", "S range, A point", "0.66 offshore and 0.79 on the coast (North Sea model), 0.65-0.75 Norwegian-Barents"),
 ("alkalinity kept in the sediment", "0.8 x (0.5-1.0-1.25), at most 1; 1 for the tank's net flux", "N, A", "tank: the gain over the control faded by month 9"), ("verifier's deduction", "exp(-z x error), z 0.25-0.52-1.04, error 0.2-0.35-0.7", "S for z 0.25 and 0.52 (rule for land weathering), A", "no registry rule covers rock on the sea bed"),
 ("rate by site, log sd", "0.4", "A", ""), ("rate fades with time", "0.6-0.9-1.0", "A", "restored by the checker; the tank gain declined after about month 9"), ("buried or drifted out of reach", "0-0.1-0.4", "A", "Southampton: olivine in the sampled layer 40.5 to 0 % within 11 months"), ("rock grade", "0.9-1.0-1.05", "A", ""), ("share of planned rock placed (weather)", "0.75-0.92-1.0", "A", ""),
 ("rock work cost", "0.8-1.05-1.8", "N, A", "the sibling's spread"), ("monitoring cost", "0.6-1.0-2.0 of $4M (one coast) or $5M (1 Mt)", "N, A", "Duck: about $7M for a three-year programme"), ("closure by order", "2 % a year; half the remaining capital lost, five years' watching, last three years' rock not credited", "A", ""), ("sites that give nothing", "3 %", "N, A", "the sibling's"),
 ("chance never stable", sf(Q_NEVER), "A", "0.35 rate x 0.35 permit route"), ("programme before the stable state", "$55M", "A", "one trial and pilots, spread over five sites"), ("working area on one coast", "2,000 km2", "A", ""), ("background nickel in the sand", "15 mg/kg (5-30)", "A", "national survey report not read: too large to open"), ("C0", "799 (low 679)", "N", "a later audit gives 816 with unsubsidised storage; 20 % would be 163")]
out("inputs.csv", ["input", "value_low_central_high", "tag", "note"], inp)

# surf sand on the same footing, for the record
def surf(rate):
    L, e, em = R["rock_cost"]("Norway", "S", 500, "works"); g = OL * GROSS * .8 * SEAUP; c = sum(L.values()) + 3e6 / .25e6
    n = g * R["pv_life"](3 / rate) - em; return c / n if n > 0 else float("inf")
kT = R["kT"](T); sb = []
for nm, r in (("21-day reactor rate moved to 9 C, moving half the time (sibling's assumption)", R["S0"] * kT * .5), ("rate law", 3 * SH / 250), ("long tank's share for coarse grains", 3 * SH / 250 * tank["coarse, 10 %"][0] / tank["coarse, 10 %"][3])):
    v = surf(r); sb.append((nm, sf(100 * r), sf(v), sf(100 * v / C0)))
out("surf.csv", ["rate", "loss_pct_per_y", "b_steady_if_works", "pct_of_C0"], sb)

# grinding and settling by grain
gr = []
for d in (3, 5, 10, 20, 34, 60, 158):
    e = R["energy"](2.3 * d, False); ws = (3270 - 1025) * 9.81 * (d * 1e-6) ** 2 / (18 * 1.5e-3) * 86400
    n = steady(d, .4, .8, "M")[3]
    gr.append((d, sf(e), sf(e * .02), sf(e * .45), sf(ws), sf(50 / ws), sf(50 / ws * 86400 * .1 / 1000), sf(e * .02 / n), sf(e * .45 / n), sf(100 * law_psd(d, 9., .4)), sf(up(law_psd(d, 9., .4)) * OL), sf(up(law_psd(d, 9., PHI_AT)) * OL)))
out("grain.csv", "grain_um kWh_per_t_rock kg_CO2_per_t_rock_Norwegian_power same_at_0.45_t_per_MWh sinking_m_per_day days_to_sink_50_m drift_km_at_0.1_m_per_s kg_CO2_per_net_t_Norwegian same_at_0.45 first_year_loss_pct_assumed g_CO2_per_t_rock_first_year_assumed g_CO2_per_t_rock_first_year_tank_rate".split(), gr)

# ---------- 4. the trial ----------
xN = cross("N", .8, 34) or 1.; xM = cross("M", .8, 34) or 1.
fl = lambda phi, L: law_psd(34, 9., phi) * L * 1000 * OL / 145.1 * 4 / 365 * 1000    # mmol alkalinity per m2 and day
tr = []; SD = 4.                                   # mmol/m2/d between plots on one day [A, from the tank's single-session interval, 0.09 to 8.60 about 4.3]
for nm, x in (("signal at the assumed rate, load %s kg/m2" % sf(LN), fl(.4, LN)), ("signal at the long tank's rate", fl(PHI_AT, LN)), ("signal at the rate where M crosses 20 % with this grain", fl(xM, LN)), ("signal at the assumed rate, load 5 kg/m2", fl(.4, 5.)), ("signal at the long tank's rate, 5 kg/m2", fl(PHI_AT, 5.))):
    tr.append((nm, sf(x), "mmol/m2/d")); tr.append(("  chamber readings in each of plot and control to see it (power 80 %)", str(math.ceil(2 * 7.85 * (SD / x) ** 2)), "readings"))
rock = 3 * 1e4 * LN / 1000 + 3 * 1e4 * 5 / 1000
tr += [("rock for three 1-ha plots at the limit and three at 5 kg/m2", sf(rock), "t"), ("CO2 it could take up in three years at the assumed rate", sf(rock * 3 * law_psd(34, 9., .4) * OL * GROSS * .8 * SEAUP), "t"),
       ("monitoring spent a year at Duck ($7M over three years)", sf(7 / 3.), "$M"), ("trial: one year's baseline and three years' following at that price", sf(4 * 7 / 3.), "$M"), ("placing, pens, permit work [A]", "2.5", "$M"), ("total [A]", sf(4 * 7 / 3. + 2.5), "$M")]
out("trial.csv", ["quantity", "value", "unit"], tr)

ck = [("long tank, share of the rate law, by alkalinity", sf(PHI_AT)), ("same, by nickel", sf(PHI_NI)), ("assumed over tank", sf(.4 / PHI_AT)), ("same, by nickel", sf(.4 / PHI_NI)), ("rock allowed for ever at Norway's class II, kg/m2", sf(LN)), ("t of rock a year on 2,000 km2 over 25 years", sf(QN)),
      ("thinnest core load, kg/m2 (inferred)", sf(load_core)), ("tank load over the allowed load, lowest and highest", sf(R["LAYER"] * .06 / LN) + " to " + sf(R["LAYER"] * .10 / LN)), ("alkalinity gain per area, tanks fine, mmol/m2/d", "3.29 and 2.87"), ("same, thin Baltic cores with oxygen (not resolved)", sf(2.22)),
      ("if the tanks' gain per area held on 2,000 km2: t CO2 a year", sf(3.08e-3 * 365 * SEAUP * 44e-6 * 2e9)), ("nickel in the rock, mg/kg", sf(NI)), ("chromium in the rock, mg/kg", sf(CR)),
      ("water over the tank beds: nickel, micrograms per litre, coarse and fine (limit 8.6)", sf(.25 * 58.7) + " and " + sf(.5 * 58.7)), ("mean verifier credit", sf(sum(x[6] for x in DR) / N)), ("10th and 90th percentile of it", sf(sorted(x[6] for x in DR)[N // 10]) + " to " + sf(sorted(x[6] for x in DR)[9 * N // 10])),
      ("chance the stable state is never reached [A]", sf(Q_NEVER)), ("20 % target", sf(TGT)), ("same against the low C0 of 679", sf(.2 * 679)), ("floor (sibling)", sf(Fl)), ("sibling if it works, for comparison", sf(R["design"]("Norway", "M", 5, "works")["cost"]))]
d = 5
ck.append(("if it works at 1 Mt and 5 micrometres with the sibling's sea uptake 0.84 x 0.9", sf(steady(5, .4, .8, "M", sea=.756)[0])))
out("checks.csv", ["quantity", "value"], ck)

H = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(",")
LH = "route variant evidence_class basis_year gross_cost_usd_per_t net_factor net_cost_usd_per_net_t lowest_credible_usd_per_net_t durability_class scale_mt_per_yr_at_that_cost items_included items_missing binding_constraint source_keys tag".split()
inc = "quarry, crushing, grinding, haul, placing, capital 7.5 %, overhead, measuring, waiting, emissions"; f3 = lambda x: "" if math.isinf(x) else "%.3f" % x
for (sc, cn, fixed), (b, c, dd, g, tpy, tc) in HEAD.items():
    nm = "fine rock %s um, %s; %s [research only]" % (g, "one coast inside the nickel limit" if sc == "N" else "1 Mt a year over new sea bed", cn)
    lim = "lasting rate at thin load unmeasured; no operating permit route" + ("" if sc == "M" else "; nickel limit sets the tonnes")
    rat.append(("norway", "Aheim dunite to the shelf off Stad", "A", 799, sf(TGT), nm, "5 sites with 10 years of record", sf(Fl), sf(b), sf(c), sf(dd), sf(Q_NEVER), "not estimated", f3(Fl / C0), f3(b / C0), f3(c / C0), f3(dd / C0), "yes" if c <= TGT else "no", "yes" if dd <= TGT else "no", sf(tpy), lim))
    rt = "searock (S20): " + nm
    led.append((rt, "current cost (T3)", "AI calculation", 2025, "", "", 799, 679, "A", "", "machine in the same place, as designed", "", "", "sources.csv", "N"))
    for v, x in (("floor (T3)", Fl), ("if it works (T3)", b), ("steady expected (S20)", c), ("expected (E20)", dd)):
        led.append((rt, v, "AI calculation", 2025, "", "", sf(x), sf(Fl), "A", sf(tpy / 1e6), inc + ("; crediting, weather, burial, closure" if "S20" in v or "E20" in v else ""), ("PAPER CASE: " if x <= 100 else "") + "no permit route, site or field rate", lim, "sources.csv", "S,D,A,N"))
out("ratios.csv", H, rat); out("ledger.csv", LH, led)
