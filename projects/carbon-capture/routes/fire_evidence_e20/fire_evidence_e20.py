#!/usr/bin/env python3
"""fire_evidence_e20: evidence on the two judged inputs of ../fire_e20 (gain, need), and the re-price.
AI desk model. Standard library only, deterministic (seed and draws come from ../fire_e20/).
Writes evidence.csv, inputs.csv, results.csv, tests.csv and ledger.csv beside itself.

Design, stated before the first run: the same deployment as ../fire_e20 (1 Mha of high-rainfall
northern Australian savanna in no project, burned early in the dry season for 30 years). Only two
inputs may change, and only where a source supports it:
 (a) dead matter: the trials' all-late to all-early gap is scaled by the shift projects really made;
     live trees and the 0.75 chance that the gain is real stay, because nothing read measures them better;
 (b) the chance that the land needs the money, rebuilt from the enrollment record and the 2026 rules."""
import csv, math, os, random, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "fire_e20"),
          os.path.join(HERE, "..", "..", "..", "..", "projects", "carbon-capture", "routes", "fire_e20")):
    if os.path.exists(os.path.join(p, "fire_e20.py")):
        sys.path.insert(0, p); break
import fire_e20 as F   # noqa: E402

KEY = "AU-wet"
OLD = F.REGIONS[KEY]
f = F.f

# ---- (a) what the projects really changed: measured burnt-area ratios, 41 projects [S decade2026]
LATE, EARLY, TOTAL = .285, 2.872, .826           # project period / own baseline
LATE_REL, EARLY_REL, TOTAL_REL = .37, 2.36, .921  # relative to land in no project
base_late = (EARLY - TOTAL) / (EARLY - LATE)      # late share of burnt area at baseline implied by the three ratios [D]
proj_late = base_late * LATE / TOTAL
other = dict(late=LATE / LATE_REL, early=EARLY / EARLY_REL, total=TOTAL / TOTAL_REL)
SHIFT = base_late - proj_late                     # part of the all-late to all-early contrast a project makes
GAP = 2.05                                        # t CO2/ha, all-late to all-early [N fire_e20, D on Ng 2026]
SEV = dict(early=(.19, .05), late=(.47, .32))     # moderate, high severity share of burnt area [S Murphy 2023]

def severe(l, e, i): return base_late * l * SEV["late"][i] + (1 - base_late) * e * SEV["early"][i]
cut = [1 - severe(LATE, EARLY, i) / severe(1, 1, i) for i in (0, 1)]
net = [(severe(other["late"], other["early"], i) - severe(LATE, EARLY, i)) / severe(1, 1, i) for i in (0, 1)]
SCEN = (.44, .53)                                 # the cut in Murphy's management scenario [S]
DRIFT = [1 - net[i] / SCEN[i] for i in (0, 1)]    # share of the modeled scenario that other land made anyway

DOM = F.I(GAP * SHIFT / 3, GAP * SHIFT, 5.2, 5.2, "D on S: trial gap 2.05 t CO2/ha times the measured project shift; low a third of that, high the Cook 2016 model, unchanged")

# ---- (b) need, two cases
P_DRAW = .65      # A: the 2026 method, which pays for the carbon too, draws the remaining land
ADD_IF_DRAWN, ADD_IF_NOT = .15, .75   # A: chance that the land still needs this money
ADD_AUTHOR = round(P_DRAW * ADD_IF_DRAWN + (1 - P_DRAW) * ADD_IF_NOT, 2)
# Check (second AI session): fire_e20's 0.5 already counted the 2026 method, and no source fixes either
# value, so the figure carried is the midpoint and both ends are reported as a range.
ADD = round((ADD_AUTHOR + OLD["p"]["additional"][0]) / 2, 2)
ADD_LO, ADD_HI, REAL, REAL_LO, REAL_HI = .2, .5, .75, .65, .85

AUD = .66
NEED_TEST = 450e3 * AUD       # A, sized on the A$454,491 CSIRO project [S gisera]
GAIN_TEST = 1.6e6 * AUD       # A: components in tests.csv

def region(dom=DOM, live=None, add=ADD, real=REAL):
    r = dict(OLD); r["inp"] = dict(OLD["inp"], dom=dom)
    if live is not None: r["inp"]["live"] = live
    r["p"] = dict(OLD["p"], additional=(add, ""), real=(real, ""))
    return r

def run(reg, **k):
    F.REGIONS[KEY] = reg
    try: return F.simulate(KEY, **k)
    finally: F.REGIONS[KEY] = OLD

def screened(reg, need_cost, gain_cost, hit, pass_bad):
    """Test first, build only on a pass. hit: chance a good block passes; pass_bad: chance a bad one does."""
    rng = random.Random(F.SEED + 1); p = reg["p"]; C = T = 0.0
    for x, u in F.draws(reg):
        C += need_cost + gain_cost
        good_need, good_gain = u["additional"] < p["additional"][0], u["real"] < p["real"][0]
        a, b = rng.random(), rng.random()
        if need_cost and a >= (hit if good_need else pass_bad): continue
        if gain_cost and b >= (hit if good_gain else pass_bad): continue
        C += F.STUDY
        if u["consent"] >= p["consent"][0]: continue
        c, t = F.project(x); C += c
        if good_need and good_gain: T += t
    return C / T

def plots_needed(signal, sd): return math.ceil(2 * ((1.96 + .84) * sd / signal) ** 2)

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)

def main():
    ev = [
     ("late share of burnt area before projects (implied)", base_late, "D on S decade2026"),
     ("late share of burnt area in projects, 2015-2024", proj_late, "D"),
     ("part of the all-late to all-early contrast really made", SHIFT, "D"),
     ("cut in moderate-severity burning, projects (Murphy scenario 0.44)", cut[0], "D"),
     ("cut in high-severity burning, projects (Murphy scenario 0.53)", cut[1], "D"),
     ("same, beyond what other land did: moderate", net[0], "D"),
     ("same, beyond what other land did: high", net[1], "D"),
     ("share of the modeled scenario that other land made anyway: moderate", DRIFT[0], "D; fire_e20 uses 0.3"),
     ("share of the modeled scenario that other land made anyway: high", DRIFT[1], "D; fire_e20 uses 0.3"),
     ("share of the high-rainfall zone in no project, 2025", 157146 / 472000, "D on S decade2026"),
     ("share in no project, text drafted December 2019", 1 - .69, "S mla0823, murphy2023"),
     ("credits from avoided gases, t CO2e/ha/y", .06, "S murphy2023"),
     ("extra credits expected under the 2026 methods, t CO2e/ha/y", 180 / 25 / 34.9, "D on S: 180 Mt over 25 years on 34.9 Mha"),
     ("extra income at A$29 a credit, A$/ha/y", 180 / 25 / 34.9 * 29, "D; price S murphy2023"),
     ("running cost in fire_e20 including hidden ranger cost, A$/ha/y, middle", .75 * 1.5, "N fire_e20"),
     ("Niassa, Mozambique, 50 plots 2005-2019: carbon growth, few fires less many fires, t CO2/ha/y", (.44 - .25) * 44 / 12, "D on S niassa2025"),
     ("Kruger, 60+ years without fire, whole ecosystem, t CO2/ha/y", .35 * 44 / 12, "D on S zhou2022"),
     ("Darwin trial, 9 years, live wood: early less late every 2 years, t C/ha", 29.8 - 18.2, "D on S levick2019"),
     ("tree gain carried, t CO2/ha/y, middle", OLD["inp"]["live"]["mode"], "N fire_e20, S murphy2023"),
    ]
    write("evidence.csv", ["quantity", "value", "tag_and_source"], [[a, f(b), c] for a, b, c in ev])

    o = OLD["inp"]["dom"]
    write("inputs.csv", ["input", "before", "after", "tag_and_reason"], [
     ["dead matter, t CO2/ha (low, middle, high)", "; ".join(f(o[k]) for k in ("lo", "mode", "hi")), "; ".join(f(DOM[k]) for k in ("lo", "mode", "hi")), DOM["why"]],
     ["live trees, t CO2/ha/y", "-0.02; 0.16; 0.37", "unchanged", "no measurement on a managed landscape found that is better"],
     ["chance the gain is real", "0.75", "0.75 (0.65-0.85)", "A: fire change confirmed, tree gain still unmeasured; evidence points both ways"],
     ["chance the land needs the money", "0.5", f"{f(ADD)} (range {f(ADD_AUTHOR)}-0.5; ends 0.2-0.5)", f"A: midpoint of 0.5 (fire_e20, which already counted the 2026 method) and {f(ADD_AUTHOR)} ({P_DRAW} that the method draws the land, then {ADD_IF_DRAWN}, else {ADD_IF_NOT}); no source fixes either"],
     ["share that would come anyway", "0.1; 0.3; 0.4", "unchanged", "D: recomputed by fire severity, see evidence.csv"]])

    new = region(); rows = []; L = {}
    def add(label, reg, **k):
        m = run(reg, **k); L[label] = m
        rows.append([label, f(m["e"]), f(m["p10"]), f(m["med"]), f(m["p90"]), f(m["none"]), f(m["le20"]), f(m["le50"]), f(m["le100"])])
    def pt(label, v): rows.append([label, f(v)] + [""] * 7); L[label] = v
    pt("floor", F.point(new, "floor")); pt("central", F.point(new, "central"))
    add("allowed and working", new, prob=dict(consent=1, additional=1, real=1))
    add("expected, before (fire_e20)", OLD)
    add("expected, after both changes", new)
    add("only the dead-matter change", region(add=.5))
    add("need range: 0.36 (first author value), new dead matter", region(add=ADD_AUTHOR))
    scaled = lambda gap, sh: F.I(gap * sh / 3, gap * sh, 5.2, 5.2, "")
    # Ng 2026 Table 3 controls (dead wood 1.85, litter 1.39 t C/ha) times response ratios
    gap_ext = (1.85 * ((.72 + 1.11) / 2 - .68) + 1.39 * ((.55 + .65) / 2 - (.35 + .67) / 2)) * 44 / 12
    gap_old = (1.85 * ((.54 + 1.15) / 2 - .68) + 1.39 * ((.44 + .78) / 2 - (.35 + .67) / 2)) * 44 / 12
    assert abs(gap_ext - GAP) < .01
    base_sev = severe(1, 1, 1)
    sev_shift = (base_sev - severe(LATE, EARLY, 1)) / (SEV["late"][1] - SEV["early"][1])   # contrast at the baseline burnt area
    add("check: dead matter from 2023-only trial ratios, middle " + f(gap_old * SHIFT), region(dom=scaled(gap_old, SHIFT)))
    add("check: dead matter scaled by high-severity fire avoided, middle " + f(GAP * sev_shift), region(dom=scaled(GAP, sev_shift)))
    assert abs(screened(new, 0, 0, 1, 1) - run(new)["e"]) < 1e-9   # screened() reproduces F.simulate
    add("only the need change", region(dom=o))
    add("range, good end: need 0.5, real 0.85", region(add=ADD_HI, real=REAL_HI))
    add("range, bad end: need 0.2, real 0.65", region(add=ADD_LO, real=REAL_LO))
    add("need 0.2", region(add=.2))
    add("real 0.85", region(real=.85)); add("real 0.65", region(real=.65))
    add("2026 method certainly draws the land (need 0.15)", region(add=ADD_IF_DRAWN))
    add("2026 method certainly does not (need 0.75)", region(add=ADD_IF_NOT))
    ZERO = F.I(0, 0, 0, 0, "")
    HALF = {k: (v / 2 if isinstance(v, float) else v) for k, v in OLD["inp"]["live"].items()}
    half_dom = {k: (v / 2 if isinstance(v, float) else v) for k, v in DOM.items()}
    OUT = [("gain as modeled", dict(real=1)), ("gain half", dict(real=1, dom=half_dom, live=HALF)),
           ("dead wood only, no tree gain", dict(real=1, live=ZERO)), ("trees only, no dead-wood gain", dict(real=1, dom=ZERO)),
           ("gain not measured", dict())]
    for g, kw in OUT:
        add("outcome: need shown; " + g, region(add=1, **kw))
        if g != "gain not measured": add("outcome: need still unknown; " + g, region(**kw))
    write("results.csv", ["case", "usd_per_net_t", "p10", "median", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100"], rows)

    T = []
    sc = [("need test alone, perfect", NEED_TEST, 0, 1, 0), ("need test alone, right 8 times in 10", NEED_TEST, 0, .8, .2),
          ("gain test alone, perfect", 0, GAIN_TEST, 1, 0), ("gain test alone, right 8 times in 10", 0, GAIN_TEST, .8, .2),
          ("both tests, perfect", NEED_TEST, GAIN_TEST, 1, 0), ("both tests, right 8 times in 10", NEED_TEST, GAIN_TEST, .8, .2)]
    for n, a, b, h, q in sc: T.append(["expected cost if tested first, one 1 Mha project pays: " + n, f(screened(new, a, b, h, q)), "USD per net t"])
    for k in (7, 6):
        T.append([f"expected cost if tested first, one 1 Mha project pays: need test alone, right {k} times in 10", f(screened(new, NEED_TEST, 0, k / 10, 1 - k / 10)), "USD per net t"])
    for a in (ADD_AUTHOR, .5):
        T.append([f"need test alone, right 8 times in 10, need chance {f(a)}", f(screened(region(add=a), NEED_TEST, 0, .8, .2)), "USD per net t"])
    for n, v in (("need test", NEED_TEST), ("gain test, first stage", GAIN_TEST), ("gain test, repeat after 10 years (A$1.5M)", 1.5e6 * AUD)):
        T.append(["price, USD: " + n, f(v), "A, sized on a CSIRO project of A$454,491 for about six drone-lidar sites"])
    for n, v in (("12 drone-lidar sites, two CSIRO-size projects", 908982), ("400 dead-wood transects at A$1,000", 400e3), ("remeasure 126 park plots at A$2,300", 126 * 2300)):
        T.append(["gain test part, A$: " + n, f(v), "S for A$454,491 each; rest A"])
    T.append(["plots per side, dead wood, if the gain is the model's 5.2 t CO2/ha (spread 2 t C/ha)", plots_needed(5.2 * 12 / 44, 2), "D on A"])
    T.append(["plots per side, dead wood, if the gain is the trials' middle (spread 2 t C/ha)", plots_needed(DOM["mode"] * 12 / 44, 2), "D on A"])
    ten = OLD["inp"]["live"]["mode"] * 12 / 44 * 10 * .7
    T.append(["extra live-tree carbon after 10 years at the middle rate, less change anyway, t C/ha", f(ten), "D"])
    T.append(["tagged plots per side to see it (spread of 10-year change 3 t C/ha)", plots_needed(ten, 3), "D on A"])
    see = (1.96 + .84) * 3 * math.sqrt(2 / 126) / 10 * 44 / 12
    T.append(["smallest tree gain 126 plots per side can see in 10 years, t CO2/ha/y", f(see), "D on A"])
    write("tests.csv", ["item", "value", "unit_or_tag"], T)

    m = L["expected, after both changes"]
    x = {k: v["mode"] for k, v in new["inp"].items()}
    tpy = F.HA * F.hectare(x)[0] / F.ANN / 1e6
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"],
      [["savanna early burning, removal only (class C)", "expected (E20) North Australia, unenrolled high-rainfall savanna, two inputs revised, need taken as midpoint", "AI desk model", 2025, "", f(x["own"]), f(m["e"]), f(m["p10"]), "C", f(tpy),
        "as fire_e20: burning 30 years; setup; consent payment; checking; registry; overhead; refusals; non-additional and failed projects",
        "PAPER CASE: gain never measured on a managed landscape; need judged; replaces the fire_e20 wet-zone row, do not add",
        "does the land need the money now that the 2026 method pays for the carbon", "decade2026;ng2026;murphy2023;mla0823;cer_reg;nit2026", "D on S and A"]])
    for r in ev: print(r[0], f(r[1]))
    for r in rows + T: print(r)

if __name__ == "__main__":
    main()
