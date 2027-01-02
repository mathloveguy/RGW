#!/usr/bin/env python3
"""Stable-state expected cost of air capture by exposing alkaline rock or mine waste, against 20 % of a machine's cost.
Standard library, deterministic. Imports sibling notes by relative path; writes only beside itself.
Second session (2 January 2027): Dangjin slag "if it works" from the same model as its expected cost (257, was 168 for idle slag outside
Korea), half dose with its own crusting chance (8 %), consent odds as in pruned_e20; heap (d) now carries the steady risks of its (c);
bounds with gains and passes known, the road split and break-even tests added.
Revision after the source audit (2 January 2027): reacted shares 0.40 / 0.50 / 0.55 (stated by sources) and 0.25 (derived pessimistic case)
for the unbuilt mines; turning gains 21 / 15 / 3.7 t per hectare in readings.csv; variant V1 at USD 15-60 a pass; churned cells at 21 t, not 24.
Check of the revision (2 January 2027): the low turning gain is 3.2 t, not 3.7 (both readings of the cells follow the same 21 t rate); the 0.40 share
is used with its own source's grade and uptake (2.5 %, 66,000 t); Dumont and Crawford ranges also run over the cold factor, 0.60 and 0.50.
Second source audit (2 January 2027): carried turning gains are the two readings of the cells at 20 turns, 7.9 t (weekly phase) and 3.2 t (whole test);
15 t is on no page and is kept in rows of its own as an assumption; the 0.50 and 0.55 shares keep the 2.5 % grade their sources state.
After the red team (2 January 2027): the thin-lift gain of 18,100 t is the source's gain for halving the yearly rise, which at the same tonnage
needs about twice the area; on the planned area the gain is the deposition note's 11,000 t. Winter shares 0.59 / 0.50; passes follow the season.
Third source audit (2 January 2027): CO2 supply to the surface limits uptake (Mount Keith; Dumont cells), so the thin-lift gain is carried per
hectare, as untouched uptake is; it no longer grows with tonnes laid or with brucite above Mount Keith's grade.
Second red team (2 January 2027): weekly churning draws 8 / 21 / 28 t of extra CO2 a hectare a year, not 8 / 21 / 40 (the churned cells took up
37 t in all, untouched uptake included), and Dumont's churning runs over the same two winters as its other rows."""
import csv, math, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("..", "../../../../projects/carbon-capture/routes"):
    R = os.path.join(HERE, p)
    if os.path.isdir(os.path.join(R, "mineral_t3")):
        break
for n in ("mineral_t3", "tailings_world_t3", "aerate_t3", "pruned_e20"):
    sys.path.insert(0, os.path.join(R, n))
import mineral_t3 as m
import tailings_world_t3 as tw
import aerate_t3 as ae
import pruned_e20 as pr

SEED, N = 20261231, 200000
g = lambda x, n=0: "none" if x == float("inf") else f"{x:.{n}f}"
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ------------------------------------------------ risks that remain once established (all [A] unless said)
STEADY = dict(under=0.15,            # share of sites or years-blocks whose measured gain is half
              hazard=0.05,           # yearly chance the mine closes, suspends or changes owner and the work stops
              rule=0.25,             # chance a dust or metals rule adds a yearly cost
              weather=1, tonnage=1, hold=0)
def weather(r, cold):
    return r.triangular(0.7, 1.3, 1.0) if cold else r.triangular(0.8, 1.2, 1.0)
def years(r, h, cap=15):
    n = 1
    while n < cap and r.random() >= h: n += 1
    return n

# ------------------------------------------------ turned tailings (tailings_world_t3 / mineral_t3)
# reacted share -> Mount Keith reference grade that the model scales from (share = 39,800 t / capacity at that grade)
SOURCED = ((1.5, "40 % reacts anyway (modelled, 2023)"), (1.2, "half reacts anyway"), (1.09, "55 % reacts anyway (second-hand)"))
DERIVED = (2.5, "a quarter reacts anyway (derived pessimistic case)")
PAIRED = ((2.5, "a quarter reacts anyway (derived pessimistic case)"), (1.2, "half reacts anyway"))   # Mount Keith: the reading lowers its grade
# the sources state each share beside 2.5 % brucite (Paulo 2023: 40 % is 66,000 t, 55 % credited to Wilson 2014; Zeyen 2022: half), so the keys
# 1.5, 1.2 and 1.09 keep that grade and raise the untouched uptake (share x 166,000 t). Mount Keith's own low-grade reading is left as it is.
CARRIED, ASSUMED = (7.9, 3.2), (15.0,)            # t CO2 per hectare a year at 20 passes: [D] from the cells; [A]
UPTAKE = {1.5: (.40, 66000.0), 1.2: (.50, 83000.0), 1.09: (.55, 91000.0)}
LIFT_SAME = 11000.0 / 18100.0                     # same area / halved yearly rise (about twice the area): ../minerals/deposition, scheme A, model [D]
LIFT = (0.0, 18100.0 * LIFT_SAME, 33000.0 * LIFT_SAME)            # t CO2 a year at Mount Keith: 0 / 11,000 / 20,055
m.T_WORKS = dict(m.T_WORKS, gain_lift=LIFT[1])    # the floor keeps 18,100: inside the deposition note's best case for the same area (55,000)
_base = tw.setup
def by_tonnes(s):
    """Withdrawn scaling (by tonnes and brucite) over the carried one (per hectare), at the 2.5 % reference grade."""
    b = s[5] * s[10]
    return (s[3] / 11.0) / (s[4] / 1660.0) * max(1.0, b / 2.5)
def _setup(s):
    fg, fl, fp, pf = _base(s)
    fl = s[4] / 1660.0 * s[6] * min(1.0, s[5] * s[10] / tw.REF)        # per hectare; upstream: tonnes / 11 x brucite / REF x winter
    return fg, fl, max(s[6], 0.5), pf             # passes follow the working season (upstream paid for at least 0.60 of them)
def setup_pair(s):
    key_ = tw.REF
    if key_ not in UPTAKE or s[5] == key_ and s[0].startswith("Mount"): return _setup(s)
    share, up = UPTAKE[key_]
    tw.REF = 2.5; out = _setup(s); tw.REF = key_
    m.PASSIVE = min(share * m.FULL, up / 1660.0 * m.HA * s[6] * min(1.0, s[5] * s[10] / 2.5))
    return out
tw.setup = setup_pair
# share of the year in which cold tailings react: 0.59 = April to October, 214 days; 0.50 = May to October, 184 days (Amos monthly means) [D]
WINTER = {3: (.59, .50), 2: (.59, .50)}
def set_cold(i, c):
    row = list(tw.W[i]); row[6] = c; tw.W[i] = tuple(row)
for _i, _w in WINTER.items(): set_cold(_i, _w[0])
WB = dict(ae.B_WORKS, gain=21.0)                                  # the outdoor cells gave 21 t per hectare, not 24
P_BUILT = {"Mount": .50, "Dumont": .40, "Baptiste": .35, "Crawford": .35, "Turnagain": .35, "Kostanay": .80}   # mine laying tailings when wanted [A]; .50/.40/.35 as the notes
COLD = {"Dumont", "Baptiste", "Crawford", "Turnagain", "Kostanay"}
key = lambda s: s[0].split()[0].strip(",")

def site(i, ref):
    s = tw.W[i]
    return tuple(ref if (i == 0 and j == 5) else v for j, v in enumerate(s))

def steady_tail(i, ref, gain, kind="lifts", steady=STEADY, gscale=1.0, n=N, known=()):
    """kind: lifts (turn and thinner lifts), marginal (mine's own machines, district-shared measuring), nopass (thinner lifts only)."""
    tw.REF = ref; s = site(i, ref)
    fg, fl, fp, pf = tw.setup(s); ha, mt, full, passive = m.HA, m.MT, m.FULL, m.PASSIVE
    r = random.Random(SEED + 11); t = lambda a, b, c: r.triangular(a, c, b)
    C = X = 0.0; lines_sum = {}
    cold = key(s) in COLD
    for _ in range(n):
        gt, gl, pa, pu, dt = t(0, 15, 30), t(*LIFT), t(10, 20, 50), t(10, 25, 80), t(.0245, .04, .09)
        mrv, ovh, cr = t(.3e6, .5e6, .9e6), t(.1, .15, .3), t(.7, .85, .9)
        if "gains" in known: gt, gl = 15.0, LIFT[1]      # second session: what a whole-facility measurement would settle
        if "passes" in known: pa = 20.0
        if kind == "marginal": pu, mrv = t(15, 30, 60), 0.6 * mrv
        wf = weather(r, cold); w = (wf if steady["weather"] else 1.0) * gscale * (0.5 if r.random() < steady["under"] else 1.0)
        tf = t(0.7, 1.0, 1.1); ton = tf if steady["tonnage"] else 1.0   # tailings laid against today's plan
        if steady["hold"]: pa, pu = 20.0, 25.0
        dust = t(5e4, 1.5e5, 5e5) if r.random() < steady["rule"] else 0.0
        m.MT = mt * ton
        gl_s = min(gl * fl, passive) * w * ton
        if kind == "nopass":
            lines, net, _ = m.tail(0.0, gl_s, 0.0, 0.0, dt, 0.2e6, 0.0, mrv, ovh, 4.0, cr, 2e6)
        else:
            lines, net, _ = m.tail(gt * fg * gain / 15.0 * w, gl_s, pa * fp, pu * pf, dt, 0.2e6, 0.5, mrv, ovh, 4.0, cr, 2e6)
        oneoff = lines.pop("permits, one-off")
        lines["dust and metals rules"] = dust
        L = years(r, steady["hazard"])
        for k, v in lines.items(): lines_sum[k] = lines_sum.get(k, 0.0) + v * L
        lines_sum["permits, one-off"] = lines_sum.get("permits, one-off", 0.0) + oneoff * 15
        C += L * sum(lines.values()) + oneoff * 15; X += L * net
    m.MT = mt; tw.REF = 2.5
    # mean cost and tonnes per operating year (tonnes averaged over the 15-year horizon)
    return C / X, X / n / 15.0, {k: v / X for k, v in lines_sum.items()}, C / n, X / n

def works_tail(i, ref, gain, kind="lifts"):
    tw.REF = ref; s = site(i, ref)
    d = dict(m.T_WORKS, gain_till=gain)
    if kind == "lifts":
        (v, net), _ = tw.best(s, d)
    elif kind == "marginal":
        v, net = tw.scaled(s, dict(d, pass_usd=30.0, mrv=0.3e6), True)
    else:
        v, net = tw.scaled(s, dict(d, gain_till=0.0, passes=0.0), True)
    tw.REF = 2.5
    return v, net

def road(i, Ct, Xt, annual_fail, test=3e6):
    """(c) plus the chance the stable state is never reached: a USD 3M field test, refusal, no measured gain, no mine."""
    s = tw.W[i]; built = P_BUILT[key(s)]; go = built * (1 - s[8])
    C = test + built * s[8] * 0.5e6 + go * (s[9] * 2 * annual_fail + (1 - s[9]) * Ct)
    X = go * (1 - s[9]) * Xt
    return C / X, 1 - go * (1 - s[9]), X / 15.0

# ------------------------------------------------ churned flows (aerate_t3 design B)
CHURN = (8, 21, 28)                               # low [A]; the cells' yearly rate of extra uptake [D]; best estimate of it, ../replication/tailings [D]
def churn_steady(s, n=N, gscale=1.0, draw=CHURN):
    i = s["w"]; tw.setup(tw.W[i]); ha, mt, full, passive = m.HA, m.MT, m.FULL, m.PASSIVE
    r = random.Random(SEED + 12); t = lambda a, b, c: r.triangular(a, c, b)
    C = X = 0.0; cold = s["sea"] < 1
    for _ in range(n):
        gain, pa, usd = t(*draw), 52.0, t(10, 25, 80)
        mrv, ovh, cr = t(.3e6, .5e6, .9e6), t(.1, .15, .3), t(.7, .85, .9)
        w = weather(r, cold) * gscale * (0.5 if r.random() < STEADY["under"] else 1.0)
        dust = t(5e4, 1.5e5, 5e5) if r.random() < STEADY["rule"] else 0.0
        area = t(0.7, 1.0, 1.1)
        lines, net, _ = m.tail(gain * s["sea"] * w, 0.0, pa * s["sea"], usd, 0.0, 0.0, 0.5 * area, mrv, ovh, 4.0, cr, 2e6)
        oneoff = lines.pop("permits, one-off"); L = years(r, STEADY["hazard"])
        C += L * (sum(lines.values()) + dust) + oneoff * 15; X += L * net
    return C / X, X / n / 15.0, C / n, X / n

# ------------------------------------------------ Quebec heap (spec_t3 design A, functions read without running its writes)
def heap_ns():
    src = open(os.path.join(R, "spec_t3", "spec_t3.py")).read()
    cut = lambda a, b: src[src.index(a):src.index(b)]
    ns = {"math": math, "random": random}
    exec(cut("YR = 3.156e7", "# ---------- current cost"), ns)
    exec(cut("# ---------- design A: breathing heap", "# ---------- design B"), ns)
    exec(cut("def drawA", "def drawB"), ns)
    ns["rng"] = random.Random(SEED + 13)
    ns["tri"] = lambda a, b, c: ns["rng"].triangular(a, c, b)
    ns["ln"] = lambda med, r90: med * math.exp(ns["rng"].gauss(0, math.log(r90) / 1.645))
    ns["QC"] = 326 + 156 + 7.5 * 5.5 + 10 + 5 + 60 + 3.5
    return ns

def heap_case(mode, n=N):
    ns = heap_ns(); r = random.Random(SEED + 14); C = X = 0.0; never = 0
    for _ in range(n):
        if mode == "road":                      # permit and owner, permeability, coating, as spec_t3, plus a USD 2M pilot
            c, x, built = ns["drawA"](ns["QC"], True, False); never += (x == 0)
            if x > 0:                           # second session: the steady risks hold here too
                if r.random() < 0.25: x *= 0.5
                if r.random() < STEADY["rule"]: c += 10.0 * 20000
                x *= r.triangular(.85, 1.0, .95)
            C += c + 2e6 * .115; X += x
        else:
            c, x, built = ns["drawA"](ns["QC"], False, False)
            if not built: C += c; continue
            if r.random() < 0.25: x *= 0.5      # coating or short-circuits after years [A]
            if r.random() < STEADY["rule"]: c += 10.0 * 20000   # asbestos dust rule, USD 10 a tonne [A]
            down = r.triangular(.85, 1.0, .95)  # outages [A]
            C += c; X += x * down
    return C / X, X / n, never / n

# ------------------------------------------------ Oman peridotite fines (mineral_t3 design P)
def oman(mode, y_scale=1.0, n=N):
    r = random.Random(SEED + 15); t = lambda a, b, c: r.triangular(a, c, b)
    C = X = 0.0; q = 500000.0
    for _ in range(n):
        if mode == "road":
            c, x = m.p_draw(r); C += c; X += x; continue
        y = t(.01, .04, .19) * y_scale * (0.5 if r.random() < STEADY["under"] else 1.0) * t(.8, .95, 1.0)
        usd = t(4, 7, 14) * (1 + t(.1, .15, .3)) * t(*m.W) * t(.9, 1.0, 1.3)
        C += q * usd + q * y * t(5, 8, 20); X += q * y
    return C / X, X / n

# ------------------------------------------------ Korea: ground slag in the Dangjin outfall (pruned_e20.slag, established: never zero)
def oman_road(c, x):
    """refusal 30 % (studies spent), no measured uptake 40 % (a tenth placed), else the steady programme, as mineral_t3 p_draw."""
    q = 500000.0; usd = (4 + 7 + 14) / 3 * 1.183 * sum(m.W) / 3
    C = .3 * .3e6 + .7 * .4 * (.1 * q * usd + .5e6) + .42 * c * x; X = .42 * x
    return C / X, X

class Mode:                                     # every draw at its most likely value, no crusting, no closure
    def triangular(self, lo, hi, mode): return mode
    def random(self): return 1.0
def dangjin_works():
    c, x, _b = pr.slag(182e3, 0.0, 0.0)(Mode()); return c / x

def dangjin(n=N, a=182e3, crust=.15):           # seed as korea_s20, so that both notes give the same figure
    f = pr.slag(a, crust, 0.0); r = random.Random(SEED); C = X = 0.0
    for _ in range(n):
        c, x, _b = f(r); C += c; X += x
    return C / X, X / n

# ------------------------------------------------ assemble
def main():
    rows, lines_out, combos, ratios, ledger = [], [], [], [], []
    tails = {}
    for i in range(6):                      # Venetia (kimberlite, 200 % of a machine if it works) left out
        s = tw.W[i]; k = key(s); c0, c0lo = tw.C0[s[2]][0], tw.C0[s[2]][1]
        got = []
        readings = PAIRED if k == "Mount" else (DERIVED,) + SOURCED
        stated = [a for a, _ in PAIRED] if k == "Mount" else [a for a, _ in SOURCED]
        cold0 = s[6]
        for w in WINTER.get(i, (cold0,)):
            set_cold(i, w)
            for ref, rl in readings:
                for gain in (21.0, 15.0, 7.9, 3.2):
                    b, bn = works_tail(i, ref, gain)
                    c, cn, ln, Ct, Xt = steady_tail(i, ref, gain)
                    fail = m.tail(**m.T_WORKS) if False else None
                    tw.REF = ref; tw.setup(site(i, ref)); ann = sum(m.tail(**dict(m.T_WORKS, gain_till=0.0))[0].values()); tw.REF = 2.5
                    d, never, dn = road(i, Ct, Xt, ann)
                    combos.append([s[0], rl, gain, g(b), g(c), g(d), g(100 * b / c0, 1), g(100 * c / c0, 1), g(100 * d / c0, 1), g(bn), g(cn), g(c / c0 * 100 * c0 / c0lo, 1), w])
                    got.append((b, c, d, bn, cn, never, ln, ref, gain, w))
        set_cold(i, cold0)
        tw.REF = 2.5
        (f, _), _l = tw.best(s, m.T_FLOOR)
        firsts = []
        orig = m.tail; lift_ = tw.lift; tw.lift = lambda x: lift_(x * LIFT_SAME)
        for ref in stated:
            for gain in CARRIED:
                tw.REF = ref; m.tail = lambda gt, *a, **k: orig(gt * gain / 15.0, *a, **k)
                firsts.append(tw.draw_w(site(i, ref), True)[0]); m.tail = orig
        tw.lift = lift_; tw.REF = 2.5; e1 = (min(firsts), max(firsts))
        lo = [x for x in got if x[7] == 2.5 and x[8] == 15.0][0]
        tails[k] = (s, c0, c0lo, f, got, lo, e1, stated)
    one = lambda got, ref, gain: [x for x in got if x[7] == ref and x[8] == gain][0]
    for k, (s, c0, c0lo, f, got, lo, e1, stated) in tails.items():
        def add(label, refs, first, gains=CARRIED):
            v = [x for x in got if x[7] in refs and x[8] in gains]
            rng = lambda j: (min(x[j] for x in v), max(x[j] for x in v))
            rows.append((f"{label}: {s[0]}", c0, c0lo, f, rng(0), rng(1), rng(2), first, rng(4), "1 field test, then 1 operation for 3+ years", lo[5],
                         "gain per turn and from thinner lifts unmeasured; " + ("mine idle" if k == "Mount" else "mine not built" if k != "Kostanay" else "last known operating 2018")
                         + ("; rests on an assumed 2 % brucite" if k == "Dumont" else "")))
        add("tilled tailings, thinner lifts", stated, e1)
        add("tilled tailings, thinner lifts, assumed turning gain 15 t", stated, (float("nan"),) * 2, ASSUMED)
        if k != "Mount":
            add("tilled tailings, thinner lifts, derived pessimistic share 0.25", [2.5], (float("nan"),) * 2)
        picks = ((2.5, 7.9, "quarter reacts, 7.9 t/ha"), (1.2, 3.2, "half reacts, 3.2 t/ha")) if k == "Mount" else (
            (2.5, 7.9, "quarter (derived) reacts, 7.9 t/ha"), (1.2, 7.9, "half reacts, 7.9 t/ha"), (1.5, 3.2, "40 % reacts, 3.2 t/ha"))
        for a, b, lab in picks:
            for ln_k, v in one(got, a, b)[6].items():
                lines_out.append([s[0], lab, ln_k, g(v, 1), g(.2 * c0)])
    # variants at Mount Keith
    var = []
    for kind, label in (("marginal", "V1 mine's own machines at marginal cost, measuring shared"), ("nopass", "V2 thinner lifts only, no turning")):
        got = []
        for ref in (2.5, 1.2):
            for gain in CARRIED:
                b, bn = works_tail(0, ref, gain, kind)
                c, cn, ln, Ct, Xt = steady_tail(0, ref, gain, kind)
                d, never, dn = road(0, Ct, Xt, 1.3e6)
                got.append((b, c, d, bn, cn, never))
        rng = lambda j: (min(x[j] for x in got), max(x[j] for x in got))
        rows.append((f"{label}: Mount Keith", 607, 329, float("nan"), rng(0), rng(1), rng(2), (float("nan"),) * 2, rng(4), "as above", got[0][5],
                     "pass price $15-60 and a sharing partner unmeasured" if kind == "marginal" else "all tonnes rest on the unmeasured thinner-lift gain"))
    # churned flows
    for s0 in ae.SITES:
        c0, lo = s0["c0"], s0["lo"]; k = s0["n"].split()[0].strip(","); got = []
        for sea in WINTER.get(s0["w"], (s0["sea"],)):
            s = dict(s0, sea=sea)
            fl, nb = ae.churn(s, **ae.B_FLOOR); wl, nw = ae.churn(s, **WB)
            f, b = sum(fl.values()) / nb, sum(wl.values()) / nw
            c, cn, Ct, Xt = churn_steady(s)
            built = P_BUILT[k]; go = built * .7; ann = sum(wl.values())
            d = (3e6 + built * .3 * .5e6 + go * (.35 * 2 * ann + .65 * Ct)) / (go * .65 * Xt)
            eB = (go * (.65 * s["yrs"] * ann + .35 * 2 * ann) + (1 - s["built"]) * .5e6 + s["built"] * .3 * 1e6) / (go * .65 * s["yrs"] * nw)
            got.append((f, b, c, d, eB, cn))
        rng = lambda j: (min(x[j] for x in got), max(x[j] for x in got))
        rows.append((f"weekly churning: {s0['n']}", c0, lo, got[0][0], rng(1), rng(2), rng(3), rng(4), rng(5), "cells, 1 field test, 1 operation", 1 - go * .65,
                     "extra uptake measured only in one company's 12 cm cells; " + ("mine idle" if k == "Mount" else "mine not built")))
    # heap
    c, cn, _ = heap_case("steady"); d, dn, never = heap_case("road")
    ns = heap_ns(); fa, wa = ns["A_F"][0] / .99, ns["A_C"][0] / .97
    first = ns["A_1"][0] / .97
    rows.append(("air blown through asbestos-residue heap: Thetford Mines, Quebec", 1010, 616, fa, (wa, wa), (c, c), (d, d), (531.0,) * 2, (cn, cn), "2-hole air test, pilot, 1 heap", never, "air permeability never measured"))
    # Oman
    c, cn = oman("steady"); d, dn = oman_road(c, cn)
    wv = sum(m.rock(*m.P_WORKS).values()); fv = sum(m.rock(*m.P_FLOOR).values())
    rows.append(("crushed peridotite spread on land: Hajar, Oman", 573, 304, fv, (wv, wv), (c, c), (d, d), (m.expected(m.p_draw, 2),) * 2, (cn, cn), "plots for 2-3 years, then 1 programme", .58, "share of rock that reacts; no stock of fines found"))
    # Korea
    c, cn = dangjin(a=182e3); ch, chn = dangjin(a=91e3, crust=.08); sw = dangjin_works()
    rows.append(("ground steel slag in cooling water: Dangjin, Korea (goes to sea)", 969, 859, 39.0, (sw, sw), (min(c, ch), max(c, ch)), (604, 604), (604.0,) * 2, (min(cn, chn), max(cn, chn)), "outfall test, then 1 outfall", .96, "dissolution in an outfall never measured; idle slag not shown"))
    rows.append(("turned boiler ash: Samcheok, Korea (carried, not recomputed)", 969, 859, 17.0, (886, 886), (float("nan"), float("nan")), (703, 703), (703.0,) * 2, (float("nan"), float("nan")), "fails on (b)", .85, "15 kg extra uptake per tonne, unmeasured"))

    def pct(v, c0): return "none" if v != v else g(100 * v / c0)
    def frac(a, b, c0):
        if a != a: return "none"
        x, y = f"{a / c0:.3f}", f"{b / c0:.3f}"
        return x if x == y else f"{x}-{y}"
    def rs(a, n=0): return "not computed" if a[0] != a[0] else (g(a[0], n) if g(a[0], n) == g(a[1], n) else f"{g(a[0], n)}-{g(a[1], n)}")
    table = []
    for name, c0, lo, f, b, c, d, e1, tons, plants, never, limit in rows:
        t = .2 * c0
        v = lambda a: "not computed" if a[0] != a[0] else "yes" if a[1] <= t else "in part" if a[0] <= t else "no"
        pr_ = lambda a: "not computed" if a[0] != a[0] else rs((100 * a[0] / c0, 100 * a[1] / c0))
        table.append([name, c0, g(t), rs(b), pr_(b), rs(c), pr_(c), rs(d), pr_(d), rs(tons), v(b), v(c), v(d), plants, g(never, 2), limit])
        ratios.append([name, name.split(": ")[-1], "A", c0, g(t), name.split(": ")[0], "1 (" + plants + ")", "none" if f != f else g(f), rs(b), rs(c), rs(d), g(never, 2), "none" if e1[0] != e1[0] else rs(e1),
                       frac(f, f, c0), frac(*b, c0), frac(*c, c0), frac(*d, c0), v(c), v(d), rs(tons), limit])
        for variant, val, tn in (("current cost (T3)", (c0, c0), None), ("floor (T3)", (f, f), None), ("if it works (T3)", b, tons), ("steady expected (S20)", c, tons), ("expected (E20)", d, tons)):
            if val[0] != val[0]: continue
            ledger.append([name.split(": ")[0], f"{variant}: {name.split(': ')[-1]}", "AI model " + ("floor" if variant[0] == "f" else "design"), 2025, "", "", g(val[0]), g(f) if f == f else "", "A",
                           "" if tn is None or tn[0] != tn[0] else g(tn[0] / 1e6, 4), "design lines of the source notes; monitoring; overhead; steady risks",
                           ("PAPER CASE: " if val[0] <= 100 else "") + "never run as an operation with measured extra uptake; no survey or quotation", limit, "sources.csv", "D on A, N"])
    # supply passing 20 %, mines only, turned-tailings design; and churning
    sup = []
    for case, j, nj in (("(b) if it works", 0, 3), ("(c) steady expected", 1, 4), ("(d) counting the road", 2, 4)):
        for lab, ref, gain in (("quarter reacts (derived), 7.9 t/ha", 2.5, 7.9), ("half reacts, 7.9 t/ha", 1.2, 7.9), ("40 % reacts, 7.9 t/ha (Mount Keith not read)", 1.5, 7.9), ("quarter reacts (derived), assumed 15 t/ha", 2.5, 15.0), ("40 % reacts, 3.2 t/ha (Mount Keith not read)", 1.5, 3.2), ("half reacts, 3.2 t/ha", 1.2, 3.2), ("half reacts, assumed 15 t/ha", 1.2, 15.0)):
            hit = []
            for k, (s, c0, lo, f, got, _l, e1, _st) in tails.items():
                for x in [x for x in got if x[7] == ref and x[8] == gain][:1]:
                  if x[j] <= .2 * c0:
                    hit.append((k, x[nj] * (1 if j < 2 else 1)))
            sup.append([case, lab, g(sum(h[1] for h in hit)), "; ".join(h[0] for h in hit) or "none"])
    # the number that would close the gap: factor on measured extra uptake at which (c) = 20 %
    gap = []
    for i in (0, 3, 2):
        s = tw.W[i]; c0 = tw.C0[s[2]][0]
        share = {2.5: "quarter (derived)", 1.5: "40 %", 1.2: "half", 1.09: "55 %"}
        cand = [(steady_tail(i, a, b_, n=40000)[0], a, b_) for a in ((2.5, 1.2) if i == 0 else (2.5, 1.5, 1.2, 1.09)) for b_ in CARRIED]
        for ref, gain, lab in ((*min(cand)[1:], "cheapest reading"), (*max(cand)[1:], "dearest reading")):
            lo_, hi_ = 0.2, 8.0
            for _ in range(22):
                mid = math.sqrt(lo_ * hi_)
                if steady_tail(i, ref, gain, gscale=mid, n=40000)[0] > .2 * c0: lo_ = mid
                else: hi_ = mid
            c, cn, ln, Ct, Xt = steady_tail(i, ref, gain, gscale=hi_, n=40000)
            base = steady_tail(i, ref, gain, n=40000)
            gap.append([s[0], f"{lab}: {share[ref]} reacts, {gain} t/ha", g(base[0]), g(.2 * c0), g(hi_, 2), g(base[1]), g(cn), "extra CO2 credited, t a year, mean over sites"])
    for s in (ae.SITES[2], dict(ae.SITES[0], sea=WINTER[3][0]), ae.SITES[1]):
        lo_, hi_ = 0.2, 8.0
        for _ in range(22):
            mid = math.sqrt(lo_ * hi_)
            if churn_steady(s, 40000, mid)[0] > .2 * s["c0"]: lo_ = mid
            else: hi_ = mid
        gap.append([s["n"], "weekly churning", g(churn_steady(s, 40000)[0]), g(.2 * s["c0"]), g(hi_, 2), g(churn_steady(s, 40000)[1]), g(churn_steady(s, 40000, hi_)[1]), "factor on 21 t/ha a year of extra uptake"])
    # which steady risk costs how much, Mount Keith low and high end
    sens, bridge = [], []
    for ref, gain, lab in ((2.5, 15.0, "low end"), (1.2, 3.2, "high end")):
        for nm, st in (("all steady risks", STEADY), ("no underperforming share", dict(STEADY, under=0)), ("no closure", dict(STEADY, hazard=0)), ("no new rule", dict(STEADY, rule=0)),
                       ("underperform 30 %", dict(STEADY, under=.30)), ("closure 10 % a year", dict(STEADY, hazard=.10))):
            sens.append(["Mount Keith", lab, nm, g(steady_tail(0, ref, gain, steady=st)[0])])
        for nm, gs in (("measured gains half the draw", .5), ("measured gains 1.5 times", 1.5)):
            sens.append(["Mount Keith", lab, nm, g(steady_tail(0, ref, gain, gscale=gs)[0])])
    for i in (0, 3):
        for ref, gain, lab in ((2.5, 15.0, "quarter reacts, 15 t/ha"), (1.2, 3.2, "half reacts, 3.2 t/ha"), (1.2, 15.0, "half reacts, 15 t/ha")):
            off = dict(STEADY, under=0, hazard=0, rule=0, weather=0, tonnage=0)
            steps = [("if it works (b)", None), ("spreads of the source note only", off), ("+ weather, mean one", dict(off, weather=1)),
                     ("+ tailings below plan", dict(off, weather=1, tonnage=1)), ("+ underperforming share", dict(off, weather=1, tonnage=1, under=.15)),
                     ("+ new dust or metals rule", dict(off, weather=1, tonnage=1, under=.15, rule=.25)), ("+ closure: figure (c)", STEADY),
                     ("not adopted: passes held at 20 and $25", dict(STEADY, hold=1))]
            for nm, kn in (("bound: (c) with the gains measured at their central values", ("gains",)), ("bound: gains and number of passes both known", ("gains", "passes"))):
                bridge.append([tw.W[i][0], lab, nm, g(steady_tail(i, ref, gain, known=kn)[0])])
            for nm, st in steps:
                v = works_tail(i, ref, gain)[0] if st is None else steady_tail(i, ref, gain, steady=st)[0]
                bridge.append([tw.W[i][0], lab, nm, g(v)])
    for i in (0, 3):
        for nm, kn in (("figure (c)", ()), ("bound: (c) with the gains measured at their central values", ("gains",)), ("bound: gains and number of passes both known", ("gains", "passes"))):
            bridge.append([tw.W[i][0], "quarter reacts, 3.2 t/ha", nm, g(steady_tail(i, 2.5, 3.2, known=kn)[0])])
    for lab, idx, val in (("brucite 1.0 % instead of 2.0 %", 5, 1.0), ("cold factor 0.45 instead of 0.59", 6, .45)):
        keep = tw.W[3]; t_ = list(keep); t_[idx] = val; tw.W[3] = tuple(t_)
        for ref, gain, rl in ((2.5, 15.0, "quarter reacts, 15 t/ha"), (1.2, 15.0, "half reacts, 15 t/ha")):
            sens.append(["Dumont", rl, lab, g(steady_tail(3, ref, gain)[0])])
        tw.W[3] = keep
    for gain in (4.5, 5.0, 5.5, 6.0):
        sens.append(["Dumont", "half reacts", f"turning gain {gain} t/ha", g(steady_tail(3, 1.2, gain)[0])])
    for ref, gain, rl in ((2.5, 15.0, "quarter reacts, 15 t/ha"), (1.2, 15.0, "half reacts, 15 t/ha"), (1.2, 3.2, "half reacts, 3.2 t/ha")):
        sens.append(["Dumont", rl, "machine cost above which (c) is at or below 20 %", g(5 * steady_tail(3, ref, gain)[0])])
    _c, _x, _l, Ct, Xt = steady_tail(0, 2.5, 15.0)
    for lab, test in (("(d) as used, one site pays a $3M field test", 3e6), ("(d) without the field test", 0.0)):
        tw.REF = 2.5; tw.setup(site(0, 2.5)); ann = sum(m.tail(**dict(m.T_WORKS, gain_till=0.0))[0].values())
        sens.append(["Mount Keith", "low end", lab, g(road(0, Ct, Xt, ann, test)[0])])
    for s in (dict(ae.SITES[0], sea=.59), dict(ae.SITES[0], sea=.50), ae.SITES[2]):
        for lab, dr in (("8 / 21 / 28 t (used)", CHURN), ("21 t in every draw, the cells' yearly rate", (20.999, 21, 21.001)), ("14 / 21 / 28 t", (14, 21, 28)), ("8 / 21 / 40 t (withdrawn)", (8, 21, 40))):
            sens.append([s["n"].split(",")[0], f"weekly churning, cold factor {s['sea']:.2f}", lab, g(churn_steady(s, draw=dr)[0])])
    for ys in (.5, 1.5, 2.0):
        sens.append(["Oman", "uptake per tonne of rock", f"x {ys}", g(oman("steady", ys)[0])])
    write("results.csv", "design,machine_c0,target20,if_works,if_works_pct,steady_expected,steady_pct,with_road,road_pct,net_t_per_yr_average,pass_if_works,pass_steady,pass_road,before_stable,chance_never_stable,main_limit".split(","), table)
    write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","), ratios)
    write("readings.csv", "site,reacted_share_reading,gain_t_per_ha,if_works,steady_expected,with_road,if_works_pct,steady_pct,road_pct,net_t_works,net_t_steady,steady_pct_of_low_c0,cold_factor".split(","), combos)
    write("cost_lines.csv", "site,reading,line,steady_usd_per_net_t,target20".split(","), lines_out)
    write("supply.csv", "case,reading,net_t_per_yr_at_or_below_20pct,sites".split(","), sup)
    write("gap.csv", "site,reading,steady_expected,target20,factor_on_extra_uptake_needed,net_t_now,net_t_needed,what".split(","), gap)
    write("bridge.csv", "site,reading,step,usd_per_net_t".split(","), bridge)
    write("sensitivity.csv", "site,reading,change,steady_expected".split(","), sens)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), ledger)
    for x in table: print(x[:13], x[14])
    print()
    for x in combos: print(x)
    for x in sup + gap + sens + bridge: print(x)

if __name__ == "__main__":
    main()
