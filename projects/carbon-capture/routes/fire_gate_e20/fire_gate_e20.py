#!/usr/bin/env python3
"""fire_gate_e20: early savanna burning on unenrolled land, northern Australia, bought with gates (class C).
AI desk model. Standard library only, deterministic. Writes inputs.csv, search.csv, results.csv,
tests.csv and ledger.csv beside itself.

DESIGN, stated before the first run
 0 Desk screen of the 15.7 Mha: tenure, eligibility, registers, existing fire money, 20-year fire history.
 1 Wait W years without announcing a programme. Land that joins the government scheme drops out by itself.
   Count how many of n watched holders joined. Gate 1: go on only if the forecast cost is at most X1.
 2 Consent work, then bids. Gate 1 is asked again with the running cost seen in the bids.
 3 Draw lots among willing holders: burn on the winners, pay the others a small fee as controls.
   Burn a share a of 1 Mha first (the pilot) or all of it at once.
 4 Year 5 of burning, gate 2: compare late-season burnt area (winners less controls) and count the
   controls that joined the scheme meanwhile. Stop if the forward forecast is above X2.
 5 Pay 70% for the burning and 30% on the measured change relative to controls.
 6 30 years of burning per tranche; carbon counted as in ../fire_e20.
Operator's choices, optimized on separate draws: W, a, X1, X2, and whether to use 2-5 at all.
Need is a SHARE of land here (fire_evidence_e20: one yes/no per project); its mean stays 0.43."""
import csv, itertools, math, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for base in (os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "..", "..", "projects", "carbon-capture", "routes")):
    p = os.path.join(base, "fire_evidence_e20")
    if os.path.exists(os.path.join(p, "fire_evidence_e20.py")):
        sys.path.insert(0, p); break
import fire_evidence_e20 as E   # noqa: E402
F = E.F; f = F.f; HA = F.HA; ANN = F.ANN; INF = math.inf
N, SEED, NS = F.N, F.SEED, 20_000
def D(t): return (1 + F.R) ** -t
ANN5 = sum(D(y) for y in range(1, 6))

T = lambda lo, m, hi, why: (lo, m, hi, why)
INP = dict(
 screen=T(150e3, 300e3, 600e3, "A: USD once, desk screen; E's need test was 0.3 million"),
 watch=T(40e3, 100e3, 250e3, "A: USD/y while waiting: register, fire maps, holder interviews, about half to two staff"),
 phi4=T(.25, .5, .75, "D on S, range A: share of the holders who would join anyway that join within 4 years. 41 projects begun by 2015, within about 3 years of the first method (2012), cover 17.0 of the 31.5 Mha now enrolled = 54%"),
 fee=T(.02, .1, .3, "A: USD/ha/y to control holders"),
 prem=T(0, .1, .3, "A on S: 30% of pay at risk; German farmers asked about double when payout had a threshold (search summary), 30% of that is the high end"),
 staff=T(75e3, 150e3, 300e3, "A: USD/y, gate staff during burning to the year-5 review"),
 sd=T(.3, .55, .8, "D on S: spread between blocks of the log change in late burning; late fire fell on 41 of 41 projects around a mean of ln 0.285, which needs a spread of about 0.55 or less; range A"),
 cons=T(.7, .85, 1, "A: consent chance (0.8) is multiplied by this after waiting: land still out is harder to sign"),
)
P_SHIFT = .95       # A on S: late fire falls on managed land (41 of 41 projects); part of E.REAL
DRAWN, NOT = (0, .15, .30), (.6, .75, .9)     # A: need share if the 2026 method draws the land, or not (means from E)
N_WATCH, N_BLOCK = 12, 8    # A: holders who decide independently; blocks burned and control blocks
CEIL = (22, 25, 28, 30, 35, 40, 50, None)   # gate 1 ceilings tried, USD per t
NV = 40_000                 # draws per variant
CTRL_HA = 200_000           # control land, ha
EFFECT = -math.log(.37)     # S: late burning relative to other land

def q_for(need): return (.75 - need) / .6
def tri(r, t): return r.triangular(t[0], t[2], t[1])

def need_draw(r, need, shape):
    if shape == "two": return tri(r, DRAWN if r.random() < q_for(need) else NOT)
    if shape == "hump": return r.betavariate(need * 4, (1 - need) * 4)
    return need                                   # "same": nothing to learn about the group

def phi_w(p4, w): return 1 - (1 - p4) ** (w / 4)
def ncdf(z): return .5 * (1 + math.erf(z / math.sqrt(2)))
def binom(n, k, p): return math.comb(n, k) * p ** k * (1 - p) ** (n - k)

def make(n, seed, reg, need=E.ADD, shape="two", odds=1.0, phimult=1.0, live0=False, nw=N_WATCH, nb=N_BLOCK):
    """Draws that do not depend on the operator's choices. u: fixed uniforms, so choices are compared on the same luck."""
    keep = F.N, F.SEED; F.N, F.SEED = n, seed
    r = random.Random(seed + 1)
    try:
        for x, u in F.draws(reg):
            g = {k: tri(r, v) for k, v in INP.items()}
            s = need_draw(r, need, shape); s = s * odds / (s * odds + 1 - s)
            g["phi4"] *= phimult
            full = HA * F.hectare(x)[0]
            yield x, u, g, s, full, [r.random() for _ in range(nw)], [r.random() for _ in range(nb)], r.random(), r.gauss(0, 1)
    finally: F.N, F.SEED = keep

class Belief:
    """What the operator may infer from the counts, from the same prior (numerical Bayes)."""
    def __init__(s_, w, need, shape, odds, phimult, nw, nb):
        r = random.Random(SEED + 5); s_.pts = []
        for _ in range(3000):
            s = need_draw(r, need, shape); s = s * odds / (s * odds + 1 - s)
            p4 = tri(r, INP["phi4"]) * phimult
            post = s / (s + (1 - s) * (1 - phi_w(p4, w)))
            s_.pts.append(((1 - s) * phi_w(p4, w), post, (1 - post) * phi_w(p4, 5)))
        s_.nw, s_.nb, s_.c = nw, nb, {}
    def mean(s_, k, k2=None):
        if (k, k2) not in s_.c:
            a = b = 0.0
            for pj, post, p2 in s_.pts:
                l = (binom(s_.nw, k, pj) if k is not None else 1) * (binom(s_.nb, k2, p2) if k2 is not None else 1)
                a += l * post; b += l
            s_.c[k, k2] = a / b if b else 0.0
        return s_.c[k, k2]

MEAN = {}
def prior_means(reg):
    m = {k: (v["lo"] + v["mode"] + v["hi"]) / 3 for k, v in reg["inp"].items()}
    m["full"] = HA * F.hectare(m)[0]; return m

def simulate(data, w, a, x1, x2, belief, controls=True, pbr=True, bids=True, real=E.REAL, liveoff=False, shared=1, reg=None):
    """x1, x2: forecast cost ceilings; None = gate not used."""
    m = prior_means(reg or E.region()); rc = real / P_SHIFT
    C = Tn = 0.0; L = []; st = dict(g1=0, consent=0, g2=0, run=0, good=0, good_pass=0, bad_pass=0)
    sdm = sum(INP["sd"][:3]) / 3
    se0 = sdm * math.sqrt(2 / N_BLOCK); err0 = ncdf(-EFFECT / 2 / se0)
    for x, u, g, s, full, uw, ub, ud, z in data:
        ph = phi_w(g["phi4"], w); post = s / (s + (1 - s) * (1 - ph))
        k = sum(v < (1 - s) * ph for v in uw) if w else None
        c = (g["screen"] + g["watch"] * sum(D(y) for y in range(1, w + 1))) * x["oh"] / shared
        t = 0.0; rc_ok = u["real"] < rc; shift = ud < P_SHIFT
        val = post * (rc_ok and shift)
        pr = 1 + (g["prem"] if pbr else 0)
        def unit(ops, extra, pay, setup, mrv, oh, prem):   # present cost of 30 years on all land, at start
            return oh * (HA * (setup + (ops * extra * prem + pay) * ANN) + mrv * ANN)
        es = belief.mean(k)
        ft = m["full"] * es * real
        fc = unit(m["ops"], m["extra"], m["pay"], m["setup"], m["mrv"], m["oh"], 1.13 if pbr else 1)
        go = x1 is None or fc / ft <= x1
        if s >= .5: st["good"] += 1; st["good_pass"] += go
        else: st["bad_pass"] += go
        if not go: st["g1"] += 1
        else:
            c += F.STUDY * D(w)
            fc2 = unit(x["ops"], m["extra"], x["pay"], x["setup"], m["mrv"], m["oh"], 1.13 if pbr else 1)
            if u["consent"] >= .8 * (g["cons"] if w else 1): st["consent"] += 1
            elif x1 is not None and bids and fc2 / ft > x1: st["g1"] += 1
            else:
                run_h = (x["ops"] * x["extra"] * pr + x["pay"])
                oh = x["oh"]; d0 = D(w); d5 = D(w + 5)
                gate2 = x2 is not None
                early = oh * (HA * a * (x["setup"] + run_h * ANN5) + x["mrv"] * ANN5) * d0
                if controls: early += oh * (CTRL_HA * g["fee"] + g["staff"]) * ANN5 * d0
                later = oh * (HA * a * run_h + x["mrv"]) * (ANN - ANN5) * d0
                tr2 = oh * (HA * (1 - a) * (x["setup"] + run_h * ANN) + x["mrv"] * (ANN - (ANN - ANN5) / D(5))) * d5 if a < 1 else 0.0
                tt = full * (a * d0 + (1 - a) * d5)
                stop = False
                if gate2:
                    k2 = sum(v < (1 - post) * phi_w(g["phi4"], 5) for v in ub)
                    sig = EFFECT * shift + g["sd"] * math.sqrt(2 / N_BLOCK) * z > EFFECT / 2
                    pd = P_SHIFT * (1 - err0) / (P_SHIFT * (1 - err0) + (1 - P_SHIFT) * err0) if sig else P_SHIFT * err0 / (P_SHIFT * err0 + (1 - P_SHIFT) * (1 - err0))
                    ft2 = m["full"] * belief.mean(k, k2) * rc * pd * (a * d0 + (1 - a) * d5)
                    stop = (later + tr2) / ft2 > x2
                c += early
                if stop:
                    c += .5 * oh * HA * a * run_h * d5; st["g2"] += 1       # half a year to wind down
                else:
                    c += later + tr2 + F.REG * tt; t = tt * val; st["run"] += 1
        if liveoff and t:
            y = dict(x); y["live"] = 0.0
            t *= F.hectare(y)[0] / F.hectare(x)[0] if F.hectare(x)[0] else 0
        C += c; Tn += t
        L.append(c / t if t > 0 else INF)
    return C, Tn, L, st

def finish(parts):
    C = sum(p[0] for p in parts); Tn = sum(p[1] for p in parts); L = sorted(v for p in parts for v in p[2]); n = len(L)
    st = {k: sum(p[3][k] for p in parts) for k in parts[0][3]}
    r = dict(e=C / Tn if Tn > 0 else INF, t=Tn / n, c=C / n, p10=L[n // 10], med=L[n // 2], p90=L[9 * n // 10], none=sum(v == INF for v in L) / n,
             le20=sum(v <= 20 for v in L) / n, le50=sum(v <= 50 for v in L) / n, le100=sum(v <= 100 for v in L) / n)
    r.update({k: st.get(k, 0) / n for k in ("g1", "consent", "g2", "run")})
    if st.get("good"): r.update(goodpass=st["good_pass"] / st["good"], badpass=st["bad_pass"] / max(1, n - st["good"]))
    return r

def runs(data, fns, chunk=20_000):
    """Apply several programmes to the same stream of draws."""
    parts = [[] for _ in fns]; data = iter(data)
    while True:
        block = list(itertools.islice(data, chunk))
        if not block: return [finish(p) for p in parts]
        for p, fn in zip(parts, fns): p.append(fn(block))

def simulate_one(data, fn): return runs(data, [fn])[0]

def ungated(data, liveoff=False, real=E.REAL):
    """fire_evidence_e20's programme on the same draws, need as a share."""
    C = Tn = 0.0; L = []
    for x, u, g, s, full, *_ in data:
        c, t = F.STUDY, 0.0
        if u["consent"] < .8:
            cc, t0 = F.project(x); c += cc
            if liveoff: y = dict(x); y["live"] = 0.0; t0 = F.project(y)[1]
            t = t0 * s if u["real"] < real else 0.0
        C += c; Tn += t; L.append(c / t if t > 0 else INF)
    return C, Tn, L, dict(consent=.2 * len(data), run=.8 * len(data))

def point(reg, which, w, lean=False):
    i = 0 if which == "floor" else 1
    x = {k: v["fav" if which == "floor" else "mode"] for k, v in reg["inp"].items()}
    oh = x["oh"]; g = {k: v[i] for k, v in INP.items()}
    t = HA * F.hectare(x)[0] * D(w)
    c = oh * (g["screen"] + g["watch"] * sum(D(y) for y in range(1, w + 1))) + F.STUDY * D(w)
    c += oh * (HA * (x["setup"] + (x["ops"] * x["extra"] * (1 + (0 if lean else g["prem"])) + x["pay"]) * ANN) + x["mrv"] * ANN) * D(w)
    if not lean: c += oh * (CTRL_HA * g["fee"] + g["staff"]) * ANN5 * D(w)
    return c / t + F.REG

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n"); wr.writerow(head); wr.writerows(rows)

def main():
    reg = E.region(); W, A = 4, 1
    bel = lambda w, need=E.ADD, shape="two", odds=1, phimult=1, nw=N_WATCH, nb=N_BLOCK: Belief(w, need, shape, odds, phimult, nw, nb)
    lab = lambda v: "none" if v is None else v
    # ---- search for the cheapest policy, on draws not used for the headline
    S = list(make(NS, SEED + 100, reg)); srows = []; best = {}
    for w in (0, 2, 4, 6, 8):
        b = bel(w); opts = [(x1, 1, None, False) for x1 in CEIL] + [(x1, a, x2, True) for x1 in CEIL[::2] for a in (1, .25) for x2 in (30, 45, None)]
        for x1, a, x2, ctl in opts:
            m = finish([simulate(S, w, a, x1, x2, b, controls=ctl, pbr=ctl)])
            srows.append([w, a, lab(x1), lab(x2), "yes" if ctl else "no", f(m["e"]), f(m["run"]), f(m["t"] / ANN / 1e6)])
            if m["run"] >= .05 and m["e"] < best.get((w, ctl), (INF,))[0]: best[w, ctl] = (m["e"], x1, a, x2)
    write("search.csv", ["wait_years", "pilot_share", "gate1_ceiling_usd_per_t", "gate2_ceiling_usd_per_t", "controls_and_pay_by_results", "expected_usd_per_net_t", "share_of_draws_run_to_end", "expected_mt_per_yr"], srows)
    for k, v in sorted(best.items()): print(k, v)
    X1 = best[W, False][1]; _, XC, AC, X2 = best[W, True]

    rows = []; R = {}
    def put(label, m):
        R[label] = m
        rows.append([label] + [f(m[k]) for k in ("e", "p10", "med", "p90", "none", "le20", "le50", "le100", "g1", "consent", "g2", "run")] + [f(m["t"] / ANN / 1e6), f(m["c"] / 1e6)])
    for which in ("floor", "central"):
        v = point(reg, which, W); R[which] = v; rows.append([which + ", lean design plus controls and pay by results", f(v)] + [""] * 13)
        v = point(reg, which, W, lean=True); R[which + " lean"] = v; rows.append([which + ", lean design", f(v)] + [""] * 13)
    b = bel(W); lean = dict(controls=False, pbr=False)
    sim = lambda w, a, x1, x2, be, **k: (lambda d: simulate(d, w, a, x1, x2, be, **k))
    L = [("ungated (fire_evidence_e20), need as a share", ungated),
         ("ungated, no tree gain", lambda d: ungated(d, True)),
         ("LEAN: wait, watch, gate 1, no controls", sim(W, 1, X1, None, b, **lean)),
         ("LEAN, no tree gain", sim(W, 1, X1, None, b, liveoff=True, **lean)),
         ("FULL: lean plus controls, pay by results, gate 2", sim(W, AC, XC, X2, b)),
         ("FULL, no tree gain", sim(W, AC, XC, X2, b, liveoff=True)),
         ("step: wait only, no stop rule", sim(W, 1, None, None, b, **lean)),
         ("step: wait and count, bids not used", sim(W, 1, X1, None, b, bids=False, **lean)),
         ("FULL with a pilot on a quarter of the land first", sim(W, .25, XC, X2, b)),
         ("FULL without pay by results", sim(W, AC, XC, X2, b, pbr=False))]
    for (n, _), m in zip(L, runs(make(N, SEED, reg), [fn for _, fn in L])): put(n, m)

    # ---- check (second AI session): joining speed of the land still out is not sourced. Operator still believes INP['phi4'].
    slow = list(make(N, SEED, reg, phimult=.5))
    put("CHECKED, carried: LEAN, others join half as fast, operator does not know", simulate_one(slow, sim(W, 1, X1, None, b, **lean)))
    put("CHECKED: FULL, others join half as fast, operator does not know", simulate_one(slow, sim(W, AC, XC, X2, b)))
    del slow
    for pm, nm in ((.25, "a quarter as fast"), (0, "not at all within the wait")):
        put("CHECKED: LEAN, others join " + nm + ", operator does not know", simulate_one(list(make(NV, SEED + 200, reg, phimult=pm)), sim(W, 1, X1, None, b, **lean)))
    ceil0 = R["ungated (fire_evidence_e20), need as a share"]["e"]
    put("CHECKED: LEAN, gate stated in advance (go on only if forecast beats the ungated figure)", simulate_one(list(make(NV, SEED + 200, reg)), sim(W, 1, ceil0, None, b, **lean)))
    for n in (1, 3):
        bn = bel(W, nw=n)
        put(f"CHECKED: LEAN, {n} independent holders, ceiling re-tuned", min((simulate_one(d, sim(W, 1, c, None, bn, **lean)) for d in [list(make(NV, SEED + 200, reg, nw=n))] for c in CEIL), key=lambda m: m["e"] if m["run"] >= .05 else INF))

    # ---- what carries it: lean design, ceiling re-tuned unless stated
    V = [("base", {}, {}), ("need 0.36", dict(need=.36), {}), ("need 0.50", dict(need=.5), {}),
         ("need spread in one hump (less to learn)", dict(shape="hump"), {}), ("need the same everywhere (nothing to learn, only the filter)", dict(shape="same"), {}),
         ("joiners half as quick, operator knows", dict(phimult=.5), {}), ("joiners half as quick, operator does not know", dict(phimult=.5), dict(blind=True)),
         ("6 independent holders watched", dict(nw=6), {}), ("30 independent holders watched", dict(nw=30), {}),
         ("desk screen raises the odds of need by 1.05 (as scoring did in the US reserve auction)", dict(odds=1.05), {}),
         ("desk screen raises the odds of need by 1.5", dict(odds=1.5), {}),
         ("gain real 0.65", {}, dict(real=.65)), ("gain real 0.85", {}, dict(real=.85)), ("gain shown real", {}, dict(real=.95)),
         ("screening and watching shared by 10 projects", {}, dict(shared=10)),
         ("GOOD END: need 0.5, gain real 0.85", dict(need=.5), dict(real=.85)),
         ("BAD END: need 0.36, one hump, joiners half as quick, gain real 0.65", dict(need=.36, shape="hump", phimult=.5), dict(real=.65))]
    for name, mk, sk in V:
        sk = dict(sk); blind = sk.pop("blind", False)
        be = b if blind else bel(W, **mk); ceil = (X1,) if blind else CEIL
        ms = runs(make(NV, SEED + 200, reg, **mk), [sim(W, 1, c, None, be, **lean, **sk) for c in ceil] + [lambda d: ungated(d, real=sk.get("real", E.REAL))])
        put("variant: " + name, min((m for m in ms[:-1] if m["run"] >= .05), key=lambda m: m["e"]))
        if mk.get("need") or mk.get("shape") or sk.get("real"): put("variant, ungated: " + name, ms[-1])
    write("results.csv", ["case", "usd_per_net_t", "p10", "median", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100",
                          "stopped_at_gate1", "refused", "stopped_at_gate2", "run_to_end", "expected_mt_per_yr_per_mha_offered", "expected_spend_usd_m"], rows)

    # ---- what the gates can see
    Tt = []; h = R["LEAN: wait, watch, gate 1, no controls"]; base = R["ungated (fire_evidence_e20), need as a share"]
    for k in range(N_WATCH + 1): Tt.append([f"need share expected on land still out if {k} of {N_WATCH} holders joined in {W} years", f(b.mean(k)), "D"])
    m = prior_means(reg); cost = m["oh"] * (HA * (m["setup"] + (m["ops"] * m["extra"] + m["pay"]) * ANN) + m["mrv"] * ANN)
    for k in range(5): Tt.append([f"forecast cost if {k} of {N_WATCH} joined, USD per net t", f(cost / (m["full"] * b.mean(k) * E.REAL)), "D"])
    Tt += [["gate 1 ceiling, USD per net t", X1, "searched"], ["gate 1 (count only): passes when at least half the land needs the money", f(h["goodpass"]), "D"],
           ["gate 1 (count only): passes when less than half does", f(h["badpass"]), "D"],
           ["need share without waiting; after waiting, before counting", f(E.ADD) + "; " + f(b.mean(None)), "D"],
           ["share of eventual joiners that joined within about 3 years of the first method", f(169637 / (472000 - 157146)), "D on S decade2026"],
           ["full design: pilot share; gate 1 ceiling; gate 2 ceiling", f"{lab(AC)}; {lab(XC)}; {lab(X2)}", "searched"]]
    for sd in INP["sd"][:3]:
        se = sd * math.sqrt(2 / N_BLOCK)
        Tt.append([f"year-5 fire comparison, {N_BLOCK} blocks a side, spread {sd}: error of the log change; chance of a wrong verdict", f(se) + "; " + f(ncdf(-EFFECT / 2 / se)), "D"])
    r = random.Random(SEED + 9); ls = []
    for _ in range(50_000):
        s = need_draw(r, E.ADD, "two"); ls.append(1 - (1 - s) * phi_w(tri(r, INP["phi4"]), W))
    left = sum(ls) / len(ls)
    Tt += [["share of the 15.7 Mha still outside any project after the wait", f(left), "D"],
           ["supply if all of it were offered, failures and stops counted, Mt a year", f(h["t"] / ANN / 1e6 * 15.7 * left), "D; ceiling, not all eligible"],
           ["same, ungated", f(base["t"] / ANN / 1e6 * 15.7), "D"]]
    x = {k: v["mode"] for k, v in reg["inp"].items()}
    for y, s in F.reversal(x).items():
        Tt.append([f"burning stops at year 30: share held at year {y}; lean expected USD per t still standing", f(s) + "; " + f(h["e"] / s), "D on A"])
    write("tests.csv", ["item", "value", "tag"], Tt)
    write("inputs.csv", ["input", "low", "mode", "high", "tag_and_reason"], [[k, *map(f, v[:3]), v[3]] for k, v in INP.items()] + [
        ["need share if the 2026 method draws the land", *map(f, DRAWN), "A: mean from fire_evidence_e20"], ["need share if not", *map(f, NOT), "A: mean from fire_evidence_e20"],
        ["chance that the method draws the land", "", f(q_for(E.ADD)), "", "D: gives the mean need 0.43"],
        ["independent holders watched", "6", N_WATCH, "30", "A"], ["blocks a side", "", N_BLOCK, "", "A"], ["control land, ha", "", CTRL_HA, "", "A"],
        ["chance that the fire pattern shifts", "", P_SHIFT, "", "A on S: 41 of 41 projects; the rest of the 0.75 is the carbon gain"],
        ["all other inputs", "", "", "", "unchanged from fire_evidence_e20 and fire_e20"]])
    own = f(x["own"]); inc = "screening; waiting and watching; 30 years of burning; setup; consent payment; checking; registry; overhead; refusals; stopped and non-additional projects"
    def led(name, m, extra): return ["savanna early burning, removal only (class C)", "expected (E20) " + name, "AI desk model", 2025, "", own, f(m["e"]), f(m["p10"]) if m["p10"] < INF else "", "C", f(m["t"] / ANN / 1e6), inc + extra,
        "PAPER CASE: gain never measured on a managed landscape; need, and the speed at which others join, judged; replaces the ungated fire_evidence_e20 row if used, do not add",
        "does land that stays out of the 2026 method really need the money", "decade2026;mla0538;rau2025;aspelund2026;murphy2023", "D on S and A"]
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"],
          [led("North Australia, wait 4 years, count who joins, then burn (lean gates), others join half as fast as assumed", R["CHECKED, carried: LEAN, others join half as fast, operator does not know"], ""), led("North Australia, same with lottery controls, pay by results and a year-5 stop", R["CHECKED: FULL, others join half as fast, operator does not know"], "; control land; results premium; gate staff")])
    for q in rows + Tt: print(q)

if __name__ == "__main__":
    main()
