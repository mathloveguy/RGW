#!/usr/bin/env python3
"""Carbonation designed into the tailings plan of unbuilt nickel mines. Standard library, deterministic.
Imports mineral_s20 (and through it mineral_t3, tailings_world_t3) by relative path; writes only beside itself.
Second session (2 January 2027): break-even inputs at Dumont, hired swamp-dozer rate, dearer lifts, Mount Keith variant at these pass prices
(checks.csv). No input or result of the design changed.
Revision after the source audit (2 January 2027): reacted shares 0.40 / 0.50 / 0.55 (stated by sources) and 0.25 (derived pessimistic case);
turning gains 21 / 15 / 3.7 t per hectare; carried rows are the range over the stated shares, the derived case apart; Dumont's brucite (assumed)
as a range; passmap.csv and the lowest passing brucite content (checks.csv) are built here.
Check of the revision (2 January 2027): low turning gain 3.2 t, not 3.7; the 0.40 share with its source's own grade and uptake; the cold factor
(0.60, 0.50) carried in the Dumont and Crawford ranges; pass map over both; pass map and break-evens in parallel processes, same results.
Second source audit (2 January 2027): carried turning gains 7.9 and 3.2 t (the cells at 20 turns); 15 t kept apart as an assumption; the 0.50 and 0.55
shares with the 2.5 % grade their sources state; sensitivities at 7.9 t; smaller tailings areas added.
After the red team (2 January 2027): thin-lift gain for the same area (11,000 t central at Mount Keith, not 18,100, which needs about twice the
area); winter 0.59 / 0.50; lifts.csv: twice the area with its cost, withdrawn scalings, thin lifts alone, turning alone.
Third source audit (2 January 2027): thin-lift gain per hectare (CO2 supply limits it), no longer by tonnes or by brucite above 2.5 %; the
tonnes-scaled figures and the brucite pass edges they gave are kept in lifts.csv as withdrawn."""
import csv, math, os, random, sys
from multiprocessing import Pool
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("..", "../../../../projects/carbon-capture/routes"):
    R = os.path.join(HERE, p)
    if os.path.isdir(os.path.join(R, "mineral_s20")):
        break
sys.path.insert(0, os.path.join(R, "mineral_s20"))
import mineral_s20 as s20
m, tw = s20.m, s20.tw

N, SEED = s20.N, s20.SEED
g = lambda x, n=0: f"{x:.{n}f}"
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# pass price (low, mode, high USD/ha), factor on yearly fixed measuring, one-off study and permit
DESIGN = dict(pu=(15, 30, 60), mrv=0.75, oneoff=1e6)
RETRO = dict(pu=(10, 25, 80), mrv=1.0, oneoff=2e6)          # mineral_s20's case: must reproduce it
# reacted share and the Mount Keith reference grade the model scales from (share = 39,800 t / capacity at that grade)
REFS = ((2.5, "0.25 derived"), (1.5, "0.40"), (1.2, "0.50"), (1.09, "0.55"))
STATED = (1.5, 1.2, 1.09)
SHARE_TAG = {2.5: "D: 39,800 t / 166,000 t", 1.5: "S: modelled, Paulo 2023", 1.2: "S: sentence without support", 1.09: "S: Wilson 2014 as quoted by Paulo 2023"}
CARRIED, ASSUMED = s20.CARRIED, s20.ASSUMED
GAINS = (21.0, 15.0, 7.9, 3.2)
WINTERS = (.59, .50)
GAIN_TAG = {21.0: "D from M: yearly rate of the cells, needs the interval not to matter", 15.0: "A: on no page", 7.9: "D from M: cells, weekly phase, 20 turns", 3.2: "D from M: cells, whole test, 20 turns"}
BRUCITE = (1.0, 1.5, 2.0, 3.0, 5.0)                          # Dumont, percent, all [A]; only "up to 10 %" is published
SITES = {3: ("Dumont", "Quebec", 1010, 616), 1: ("Baptiste", "British Columbia", 873, 552),
         2: ("Crawford", "Ontario", 1010, 616), 4: ("Turnagain", "British Columbia", 873, 552)}
CHEAP_C0 = 873          # cheapest Canadian row of the common table (Alberta middle)

def steady(i, ref, gain, d=DESIGN, gscale=1.0, n=N, lift=s20.LIFT, land=0.0, by_tonnes=False, turn=True, lifts=True, lscale=1.0):
    """mineral_s20.steady_tail (lifts) with the pass price, fixed measuring and one-off as arguments. Same seed and draw order."""
    tw.REF = ref; s = tw.W[i]
    fg, fl, fp, pf = tw.setup(s); mt, passive = m.MT, m.PASSIVE
    if by_tonnes: fl *= s20.by_tonnes(s)
    fl *= lscale
    r = random.Random(SEED + 11); t = lambda a, b, c: r.triangular(a, c, b)
    C = X = 0.0; lines_sum = {}
    cold = s20.key(s) in s20.COLD; st = s20.STEADY
    for _ in range(n):
        gt, gl, pa, pu, dt = t(0, 15, 30), t(*lift), t(10, 20, 50), t(*d["pu"]), t(.0245, .04, .09) * d.get("dt", 1.0)
        mrv, ovh, cr = t(.3e6, .5e6, .9e6) * d["mrv"], t(.1, .15, .3), t(.7, .85, .9)
        w = s20.weather(r, cold) * gscale * (0.5 if r.random() < st["under"] else 1.0)
        ton = t(0.7, 1.0, 1.1)
        dust = t(5e4, 1.5e5, 5e5) if r.random() < st["rule"] else 0.0
        m.MT = mt * ton
        gl_s = min(gl * fl, passive) * w * ton if lifts else 0.0
        if not lifts: dt = 0.0
        lines, net, _ = m.tail(gt * fg * gain / 15.0 * w if turn else 0.0, gl_s, pa * fp if turn else 0.0, pu * pf, dt, 0.2e6 if lifts else 0.0, 0.5 if turn else 0.0, mrv, ovh, 4.0, cr, d["oneoff"])
        oneoff = lines.pop("permits, one-off")
        lines["dust and metals rules"] = dust
        if land: lines["more tailings area"] = land
        L = s20.years(r, st["hazard"])
        for k, v in lines.items(): lines_sum[k] = lines_sum.get(k, 0.0) + v * L
        lines_sum["permits, one-off"] = lines_sum.get("permits, one-off", 0.0) + oneoff * 15
        C += L * sum(lines.values()) + oneoff * 15; X += L * net
    m.MT = mt; tw.REF = 2.5
    return C / X, X / n / 15.0, {k: v / X for k, v in lines_sum.items()}, C / n, X / n

AREA_USD_M2 = (197 + 23) * 0.76 * 1.057 / 23.0      # Crawford: C$220 million for 2,300 ha, as in ../minerals/deposition [D from S]
LAND = 2090e4 * AREA_USD_M2 * 0.075               # a second 2,090 ha at Dumont, $ a year at the campaign's 7.5 % capital charge
OLD = (0, 18100, 33000)
LIFT_CASES = (("carried: thin lifts on the planned area, and turning", {}),
              ("withdrawn: 18,100 t gain without the area it needs, by tonnes", dict(lift=OLD, by_tonnes=True)),
              ("18,100 t gain with a second 2,090 ha paid for", dict(lift=OLD, land=LAND)),
              ("withdrawn: same-area gain scaled by tonnes and brucite", dict(by_tonnes=True)),
              ("thin lifts only, planned area", dict(turn=False)),
              ("withdrawn: thin lifts only, 18,100 t gain without the area, by tonnes", dict(turn=False, lift=OLD, by_tonnes=True)),
              ("turning only, no thin lifts", dict(lifts=False)))
def lift_row(lab, kw, ref, gain, w):
    with_w(3, 6, w); c, t_, *_ = steady(3, ref, gain, **kw)
    return ["Dumont", lab, dict(REFS)[ref], gain if kw.get("turn", True) else "no turning", w, g(c), g(t_), "withdrawn" if lab.startswith("withdrawn") else "yes" if c <= 202 else "no"]
def lift_need(ref, gain, w):
    """Central thin-lift gain, in t a year at Mount Keith, at which designed-in Dumont meets $202 on the planned area."""
    with_w(3, 6, w); lo, hi = .5, 5.0
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if steady(3, ref, gain, n=40000, lscale=mid)[0] <= 202 else (mid, hi)
    return "none up to 55,000" if hi > 4.99 else g(hi * 11000, 0)

def works(i, ref, gain, d=DESIGN):
    tw.REF = ref
    p = dict(m.T_WORKS, gain_till=gain, pass_usd=d["pu"][1], mrv=0.5e6 * d["mrv"], oneoff=d["oneoff"])
    v, net = tw.scaled(tw.W[i], p, True)
    tw.REF = 2.5
    return v, net

def road(i, ref, Ct, Xt, built=None, refuse=0.30, test=3e6):
    s = tw.W[i]; built = s20.P_BUILT[s20.key(s)] if built is None else built
    tw.REF = ref; tw.setup(s)
    annual = sum(m.tail(**dict(m.T_WORKS, gain_till=0.0))[0].values()); tw.REF = 2.5
    go = built * (1 - refuse)
    C = test + built * refuse * 0.5e6 + go * (s[9] * 2 * annual + (1 - s[9]) * Ct)
    X = go * (1 - s[9]) * Xt
    return C / X, 1 - go * (1 - s[9])

def with_w(i, idx, val):
    row = list(tw.W[i]); row[idx] = val; tw.W[i] = tuple(row)

def case(i, design, share, stag, br, btag, ref, gain, cold):
    keep = tw.W[i]; with_w(i, 5, br); with_w(i, 6, cold)
    if design == "designed in":
        b = works(i, ref, gain)[0]; c, _n, _l, Ct, Xt = steady(i, ref, gain); d = road(i, ref, Ct, Xt)[0]
    else:
        b = s20.works_tail(i, ref, gain)[0]; c, _n, _l, Ct, Xt = s20.steady_tail(i, ref, gain)
        tw.REF = ref; tw.setup(s20.site(i, ref))
        ann = sum(m.tail(**dict(m.T_WORKS, gain_till=0.0))[0].values()); tw.REF = 2.5
        d = s20.road(i, Ct, Xt, ann)[0]
    tw.W[i] = keep
    own, name = (1010, "Dumont") if i == 3 else (607, "Mount Keith")
    return [name, design, share, stag, br, btag, f"{gain:g}", GAIN_TAG[gain], g(b), g(c), g(d), own, "yes" if c <= .2 * own else "no",
            ("yes" if c <= .2 * CHEAP_C0 else "no") if i == 3 else "",
            "range case: rests on assumed brucite, mine not built" if i == 3 else "no: nothing at an existing mine is carried as a pass", cold]

def lowest(ref, gain, target, cold, what="brucite"):
    """Lowest brucite content, percent, or lowest turning gain at 2 % brucite, at which designed-in Dumont (c) meets the target."""
    lo, hi = .3, 10.0 if what == "brucite" else 40.0
    top = hi
    for _ in range(12):
        mid = (lo + hi) / 2
        keep = tw.W[3]; with_w(3, 6, cold)
        if what == "brucite": with_w(3, 5, mid)
        c = steady(3, ref, gain if what == "brucite" else mid, n=40000)[0]; tw.W[3] = keep
        lo, hi = (lo, mid) if c <= target else (mid, hi)
    return f"none up to {top:g}" if hi > top - .01 else g(hi, 2)

def passmap():
    """Pass map: every case on the stable-state expected cost (c), against the site's own machine and against $873."""
    def add(i, design, share, stag, br, btag, ref, gain):
        rows.append(case(i, design, share, stag, br, btag, ref, gain, 1.0))
    jobs = [(3, design, rl.split()[0], SHARE_TAG[ref], br, "A", ref, gain, cold) for design in ("designed in", "retrofit") for cold in WINTERS
            for ref, rl in REFS for br in BRUCITE for gain in GAINS]
    with Pool() as pool:
        rows = pool.starmap(case, jobs)
    # Mount Keith at its measured 2.5 % brucite: a larger stated share means more untouched uptake
    setup = tw.setup
    for share, stag in ((None, SHARE_TAG[2.5]), (.40, SHARE_TAG[1.5]), (.50, SHARE_TAG[1.2]), (.55, SHARE_TAG[1.09])):
        def raised(s, _share=share):
            out = setup(s)
            if _share: m.PASSIVE = _share * m.FULL
            return out
        tw.setup = raised
        for design in ("designed in", "retrofit"):
            for gain in GAINS:
                add(0, design, f"{share:.2f}" if share else "0.25", stag, 2.5, "M: measured average", 2.5, gain)
    tw.setup = setup
    # the notes' other reading lowers Mount Keith's grade instead (published range 1-2.5 %)
    for ref, rl in REFS[1:]:
        keep = tw.W[0]; with_w(0, 5, ref)
        for design in ("designed in", "retrofit"):
            for gain in GAINS:
                add(0, design, rl, SHARE_TAG[ref], ref, "S: lower grade, paired with the share", ref, gain)
        tw.W[0] = keep
    write("passmap.csv", "site,design,reacted_share,share_tag,brucite_pct,brucite_tag,gain_t_per_ha,gain_tag,if_works_b,steady_expected_c,with_road_d,own_machine_usd,passes_own_machine,passes_at_873,carried,cold_factor".split(","), rows)

def main():
    readings, lines, summary, supply, sens, need = [], [], [], [], [], []
    ratios, ledger = [], []
    # reproduction of the imported function at mineral_s20's own inputs
    a = steady(3, 2.5, 15.0, RETRO, n=20000)[0]; b = s20.steady_tail(3, 2.5, 15.0, n=20000)[0]
    assert abs(a - b) < 1e-9, (a, b)
    got = {}
    for i, (name, prov, c0, lo) in SITES.items():
        tw.REF = 2.5
        floor = tw.best(tw.W[i], m.T_FLOOR)[0][0]
        cold0 = tw.W[i][6]; winters = s20.WINTER.get(i, (cold0,))
        for w in winters:
            with_w(i, 6, w)
            for ref, rl in REFS:
                for gain in GAINS:
                    bc, bn = works(i, ref, gain)
                    c, cn, ln, Ct, Xt = steady(i, ref, gain)
                    d, never = road(i, ref, Ct, Xt)
                    retro = s20.steady_tail(i, ref, gain)[0]
                    got[i, ref, gain, w] = (floor, bc, c, d, bn, cn, never, retro)
                    readings.append([name, rl, gain, g(floor), g(bc), g(c), g(d), g(100 * c / c0, 1), g(.2 * c0), "yes" if c <= .2 * c0 else "no",
                                     "yes" if c <= .2 * CHEAP_C0 else "no", "yes" if c <= .2 * lo else "no", g(retro), g(cn), g(5 * c), w])
                    if gain in CARRIED and w == cold0:
                        for k, v in ln.items(): lines.append([name, rl, gain, k, g(v, 1), g(.2 * c0)])
        with_w(i, 6, cold0)
        for derived, refs, gains in ((False, STATED, CARRIED), (True, (2.5,), CARRIED), (False, STATED, ASSUMED)):
            v = [got[i, ref, gain, w] for w in winters for ref in refs for gain in gains]
            tag = " (derived share 0.25)" if derived else " (assumed gain 15 t)" if gains == ASSUMED else ""
            limit = "mine not built; extra uptake unmeasured" + ("; rests on an assumed 2 % brucite and on the winter" if name == "Dumont" else "")
            rng = lambda j: (min(x[j] for x in v), max(x[j] for x in v))
            rs = lambda j: f"{g(rng(j)[0])}-{g(rng(j)[1])}"
            fr = lambda j: f"{rng(j)[0] / c0:.3f}-{rng(j)[1] / c0:.3f}"
            meets = lambda j: "yes" if rng(j)[1] <= .2 * c0 else "in part" if rng(j)[0] <= .2 * c0 else "no"
            summary.append([name + tag, prov, c0, g(.2 * c0), g(v[0][0]), rs(1), rs(2), rs(3), fr(2), meets(1), meets(2), meets(3), rs(5), g(v[0][6], 2)])
            ratios.append([f"{name}, {prov}: designed-in tailings{tag}", name, "A", c0, g(.2 * c0), "thin rotating lifts from the first day, turned by the mine's machines",
                           "1 (pilot-tailings plots, then 1 operation for 3+ years)", g(v[0][0]), rs(1), rs(2), rs(3), g(v[0][6], 2), "not computed",
                           f"{v[0][0] / c0:.3f}", fr(1), fr(2), fr(3), meets(2), meets(3), rs(5), limit])
            for variant, val in (("current cost (T3)", (c0, c0)), ("floor (T3)", (v[0][0],) * 2), ("if it works (T3)", rng(1)), ("steady expected (S20)", rng(2)), ("expected (E20)", rng(3))):
                ledger.append(["designed-in turned tailings" + (", derived pessimistic case" if derived else ", assumed gain 15 t" if gains == ASSUMED else ""), f"{variant}: {name}", "AI model " + ("floor" if variant[0] == "f" else "design"), 2025, "", "",
                               g(val[0]), g(v[0][0]), "A", "" if variant[0] in "cf" else g(rng(5)[0] / 1e6, 4),
                           "turning, thin lifts, measuring, overhead, fee, one-off, steady risks",
                           ("PAPER CASE: " if val[0] <= 100 else "") + "mine not built; no uptake measured at scale", "gain per turn; share reacting anyway; brucite grade", "sources.csv", "D on A, S, U"])
    for w in WINTERS:
        for ref, rl in REFS:
            for gain in GAINS:
                at = {i: got.get((i, ref, gain, w)) or got[i, ref, gain, tw.W[i][6]] for i in SITES}
                hit = [(SITES[i][0], at[i][5]) for i in SITES if at[i][2] <= .2 * SITES[i][2]]
                cheap = [(SITES[i][0], at[i][5]) for i in SITES if at[i][2] <= .2 * CHEAP_C0]
                supply.append([rl, gain, g(sum(x for _, x in hit)), "; ".join(x for x, _ in hit) or "none", g(sum(x for _, x in cheap)), "; ".join(x for x, _ in cheap) or "none", w])
    # what measured gain would be needed (factor on both uptake draws), every site and the two end readings
    for i, (name, prov, c0, lo) in SITES.items():
        for ref, gain, rl in ((1.2, 7.9, "share 0.50, 7.9 t"), (1.5, 7.9, "share 0.40, 7.9 t"), (1.5, 3.2, "share 0.40, 3.2 t"), (2.5, 3.2, "share 0.25 derived, 3.2 t")):
            low, high = 0.2, 8.0
            for _ in range(18):
                mid = math.sqrt(low * high)
                if steady(i, ref, gain, gscale=mid, n=20000)[0] > .2 * c0: low = mid
                else: high = mid
            need.append([name, rl, g(high, 2), g(steady(i, ref, gain, gscale=high, n=20000)[1])])
    # what designing in is worth, item by item, and inputs that could knock a pass over (two readings with 15 t)
    for i in (3, 2):
        name = SITES[i][0]
        for ref, rl in REFS:
            for lab, d in (("retrofit (mineral_s20 inputs)", RETRO), ("+ mine's own machines", dict(RETRO, pu=DESIGN["pu"])),
                           ("+ shared measuring", dict(RETRO, pu=DESIGN["pu"], mrv=.75)), ("+ smaller one-off: designed in", DESIGN),
                           ("not adopted: pass price 5/12/40 (mineral_s20 V1)", dict(DESIGN, pu=(5, 12, 40))),
                           ("pass price at contract farm rates 30/50/80", dict(DESIGN, pu=(30, 50, 80))),
                           ("measuring not shared", dict(DESIGN, mrv=1.0))):
                sens.append([name, rl, lab, g(steady(i, ref, 7.9, d)[0])])
    for i, idx, val, lab in ((3, 5, 1.0, "brucite 1.0 % instead of the assumed 2.0 %"), (3, 5, 1.5, "brucite 1.5 % instead of 2.0 %"), (3, 5, 2.5, "brucite 2.5 %"), (3, 5, 12.5, "brucite 12.5 % (middle of the 10-15 % assumed in a 2013 paper)"),
                             (3, 6, .58, "cold factor 0.58 (five months of twelve)"), (3, 6, .50, "cold factor 0.50 (April lost too)"), (3, 6, .45, "cold factor 0.45 instead of 0.59"), (3, 4, 1500, "tailings area 1,500 ha instead of 2,090"), (3, 4, 1045, "tailings area halved"), (2, 10, .25, "a quarter of the brucite left for air after slurry injection"),
                             (2, 10, .10, "a tenth left for air"), (2, 10, 1.0, "no injection: all left for air"), (1, 5, 1.0, "brucite 1.0 % instead of 1.8 %")):
        keep = tw.W[i]; with_w(i, idx, val)
        for ref, rl in REFS:
            sens.append([SITES[i][0], rl, lab, g(steady(i, ref, 7.9)[0])])
        tw.W[i] = keep
    for i in (3, 2):
        for ref, rl in REFS:
            c, cn, ln, Ct, Xt = steady(i, ref, 7.9)
            for lab, kw in (("(d) refusal 0.50 once built", dict(refuse=.5)), ("(d) mine certain to be built", dict(built=1.0))):
                sens.append([SITES[i][0], rl, lab, g(road(i, ref, Ct, Xt, **kw)[0])])
    chk = []
    def edge(f, lo, hi, rising):                  # value of an input at which Dumont's (c) equals its target
        for _ in range(13):
            mid = (lo + hi) / 2
            if (f(mid) > 202.0) == rising: hi = mid
            else: lo = mid
        return (lo + hi) / 2
    def at_brucite(b, ref, gain):
        keep = tw.W[3]; with_w(3, 5, b); c = steady(3, ref, gain, n=20000)[0]; tw.W[3] = keep
        return c
    jobs, labs = [], []
    for w in WINTERS:
        for ref, rl in REFS:
            for tg, tl in ((202.0, "$202"), (.2 * CHEAP_C0, "$174.6 (cheapest Canadian machine)")):
                for gain in GAINS:
                    jobs.append((ref, gain, tg, w)); labs.append([f"share {rl}, {gain:g} t, cold factor {w:.2f}", f"lowest brucite content that passes against {tl}, %"])
            jobs.append((ref, 0.0, 202.0, w, "gain")); labs.append([f"share {rl}, 2 % brucite, cold factor {w:.2f}", "lowest turning gain that passes against $202, t a hectare a year"])
    with Pool() as pool:
        for lab, v in zip(labs, pool.starmap(lowest, jobs)): chk.append(["Dumont", *lab, v])
    for ref, gain, rl in ((1.5, 7.9, "share 0.40, 7.9 t"), (1.5, 3.2, "share 0.40, 3.2 t"), (1.2, 7.9, "share 0.50, 7.9 t")):
        chk.append(["Dumont", rl, "highest mean pass price that passes, $ a hectare before the 1.2 cold factor", g(edge(lambda x: steady(3, ref, gain, dict(DESIGN, pu=(.99 * x, x, 1.01 * x)), n=20000)[0], 0, 400, True))])
        chk.append(["Dumont", rl, "highest factor on thin-lift cost that passes", g(edge(lambda x: steady(3, ref, gain, dict(DESIGN, dt=x), n=20000)[0], 0, 4.0, True), 2)])
    for ref, rl in REFS:
        for gain in CARRIED:
            chk.append(["Dumont", f"{rl}, {gain} t", "(c) with a hired swamp dozer, $150-260 a pass", g(steady(3, ref, gain, dict(DESIGN, pu=(150, 200, 260)))[0])])
            keep = tw.W[0]; with_w(0, 5, ref)
            for lab, pu in (("$5-40 a pass, as mineral_s20's variant", (5, 12, 40)), ("$15-60 a pass", (15, 30, 60)), ("$30-80 a pass (farm contract)", (30, 50, 80))):
                chk.append(["Mount Keith", f"{rl}, {gain} t", "(c) own machines, measuring shared with another site, " + lab, g(steady(0, ref, gain, dict(pu=pu, mrv=.6, oneoff=2e6))[0])])
            tw.W[0] = keep
    with Pool() as pool:
        lj = [(a, kw, ref, gain, w) for a, kw in LIFT_CASES for w in WINTERS for ref, _r in REFS for gain in (CARRIED if kw.get("turn", True) else (7.9,))]
        lrows = pool.starmap(lift_row, lj)
        nj = [(ref, gain, w) for w in WINTERS for ref, _r in REFS for gain in CARRIED]
        for (ref, gain, w), v in zip(nj, pool.starmap(lift_need, nj)):
            chk.append(["Dumont", f"share {dict(REFS)[ref]}, {gain:g} t, cold factor {w:.2f}", "central thin-lift gain that passes, t a year at Mount Keith (11,000 used)", v])
    write("lifts.csv", "site,case,reacted_share,gain_t_per_ha,cold_factor,steady_expected,net_t_per_yr,passes_202".split(","), lrows)
    for x in lrows: print(x)
    passmap()
    write("checks.csv", "site,reading,check,value".split(","), chk)
    for x in chk: print(x)
    write("readings.csv", "site,reacted_share,gain_t_per_ha,floor,if_works,steady_expected,with_road,steady_pct,target20,passes,passes_at_cheapest_canadian_873,passes_at_low_c0,retrofit_steady,net_t_per_yr,machine_cost_needed,cold_factor".split(","), readings)
    write("summary.csv", "site,province,machine_c0,target20,floor,if_works,steady_expected,with_road,steady_ratio,pass_if_works,pass_steady,pass_road,net_t_per_yr,chance_never_stable".split(","), summary)
    write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","), ratios)
    write("cost_lines.csv", "site,reacted_share,gain_t_per_ha,line,steady_usd_per_net_t,target20".split(","), lines)
    write("supply.csv", "reacted_share,gain_t_per_ha,net_t_per_yr_passing,sites,net_t_per_yr_passing_at_873,sites_at_873,cold_factor_dumont_crawford".split(","), supply)
    write("needed.csv", "site,reading,factor_on_both_uptake_draws,net_t_per_yr_at_pass".split(","), need)
    write("sensitivity.csv", "site,reacted_share,change,usd_per_net_t".split(","), sens)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), ledger)
    for x in readings + summary + supply + need + sens: print(x)
    for x in lines:
        if x[0] in ("Dumont", "Crawford"): print(x)

if __name__ == "__main__":
    main()
