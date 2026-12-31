#!/usr/bin/env python3
"""Desk check D8: how long does regrowing forest stand, and what that does to the forest price.

Forest regrowth is CLASS C storage (decades only). It is not durable removal.
AI calculation on published inputs. Standard library, no network, deterministic.
Writes survival.csv, results.csv, ledger.csv. sources.csv is kept by hand.
Tags: [S] read in a source opened this session, [D] derived, [A] assumed, [N] sibling note.

The hectare model restates ../forest_design/design.py (called FD below). Each input names its FD cell.
Nothing is imported or read from another folder.
"""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
exp, log, INF = math.exp, math.log, math.inf
N, FEW, SEED, R = 200_000, 40_000, 20261231, 0.075        # FD: N, SEED, R

# ---------------------------------------------------------------- forest_design's fixed inputs
CO2_C, ROOT, LIFE, LEVY, DEV = 44 / 12, .25, .02, .23, 20.0       # FD: CO2_C, ROOT, LIFE, LEVY, DEV
_s = [.5, .7, .9] + [1.15] * 17 + [.85] * 10
SHAPE = [s * 30 / sum(_s) for s in _s]                            # FD: SHAPE (growth over time) [A]

# ---------------------------------------------------------------- forest_design's distributions (low, high, mode)
SETTLED = dict(soil=(-.1, .415, .2), prem=(0, .6, .2), est=(190, 1024, 500), up=(10, 45, 20), mrv=(2, 15, 6),
               ovh=(.10, .45, .20), leak=(.05, .55, .25), bau=(.05, .35, .12), alb=(0, .15, .03),
               rent=(55, 91, 73), ag=(1.0, 3.0, 2.1))             # FD: SETTLED
DESIGN = dict(ag=(1.4, 3.0, 2.5), est=(170, 800, 350), prem=(0, .3, .1), mrv=(1, 8, 3))   # FD: D1..D4
CHEAP = dict(bau=(.05, .50, .20), ovh=(.10, .50, .25))            # FD: CHEAP
JURUA_RENT = 2996.05 * (770 / 17524) / 5.53                       # FD: rent(2996.05); INCRA price x lease yield / FX [N]
ORDER = ("soil", "prem", "est", "up", "mrv", "ovh", "leak", "bau", "alb")                 # FD: ORDER
CASES = {
    "Acre, all degraded pasture": dict(SETTLED, **DESIGN),                                # FD: SITES row 1; sites.csv $48.2
    "Acre far west: Jurua only": {**SETTLED, **DESIGN, **CHEAP, "rent": (15, 45, JURUA_RENT)},  # FD: SITES row 3; $36.7
}
AREA_HA = {"Acre, all degraded pasture": 100_000,                  # FD: enrolled ha, assumed [A]
           "Acre far west: Jurua only": 136936 / 1.92 * (380000 / (4568389 / 1.92)) * .5}  # FD: PAST x DEG x 0.5
STATUS = {"Acre, all degraded pasture": "documented land (price and area read in FD's sources), no contracted site",
          "Acre far west: Jurua only": "priced land, area derived from cattle counts, no site"}

# ---------------------------------------------------------------- the new loss inputs (this note)
HU = (.07, .09, .08)      # yearly re-clearing of unpaid regrowth (low, high, mode). [S->D] Amazon only: Nunes 7.2-8.6 %; Peru read by eye ~9
M = (.10, .50, .25)       # paid / unpaid clearing rate. [D, TRANSFER from avoided clearing] Ecuador .22 [S], Costa Rica .13 [N, via FD]; Uganda .47 is whole villages, 32 % enrolled [S], so an upper bound for enrolled land
P_NONE = .10              # chance payment does not slow re-clearing of paid regrowth at all. [A] never measured on paid regrowth
FIRE = (0, .010, .004)    # yearly carbon loss from fire. SENSITIVITY ONLY since the independent check: FD's growth (2.3, not the 2.61 of unburnt stands) already takes off about the same 12 % over 30 years
AFTER = (.25, 1.0, .65)   # rate after payments / unpaid rate. [S->D] Uganda villages .89, enrolled land about .66 = 1 - (.9/.32)/8.3; Ecuador, suspended, .41

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    return "0" if x == 0 else format(float(f"{x:.{n}g}"), "g")

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---------------------------------------------------------------- one enrolled hectare (FD: run)
def run(p, stop=30):
    """Present cost; discounted tonnes standing at year 30. Payments and costs end after `stop`."""
    pv = DEV * (1 + p["ovh"])
    if p["refused"]: return pv, 0.0
    g = CO2_C * (p["ag"] * (1 + ROOT) + p["soil"])
    nf = (1 - p["leak"]) * (1 - p["bau"]) * (1 - p["alb"]) * (1 - LIFE)
    o, h0, col = 1 + p["ovh"], p["h"], p["collapse"]
    yearly = (p["rent"] * (1 + p["prem"]) + p["up"] + p["mrv"]) * o
    alive = d = 1.0; cum = prev = pvg = 0.0; v = 1 / (1 + R); keep = 1 - h0
    pv += p["est"] * o * v
    for y in range(1, 31):
        if y == col: keep = 1 - min(.5, h0 + .10)
        if y == stop + 1: keep = 1 - p["ha"]
        d *= v
        c = alive * yearly if y <= stop else 0.0
        q = g * SHAPE[y - 1]; cum += q; pvg += q * d; alive *= keep
        stock = cum * alive * nf; dt = stock - prev; prev = stock
        if dt > 0 and y <= stop: c += LEVY * dt
        pv += c * d
    return pv, pvg * alive * nf

def draws(case, n, loss="new", pnone=P_NONE, fire=False, fix=None, mfix=None, base="fd", fail=(.10, .10), hu_fix=None):
    """Common random numbers: the first generator repeats FD's draw order; a second draws the new loss inputs."""
    a, b = random.Random(SEED), random.Random(SEED + 1)
    tri_a, tri_b = a.triangular, b.triangular
    for _ in range(n):
        p = {k: tri_a(*case[k]) for k in ORDER}
        h_fd = min(.3, .015 * exp(.84 * a.gauss(0, 1)))                    # FD: drawer, hmed .015
        p["collapse"] = a.randint(3, 30) if a.random() < fail[0] else 0    # FD: fail = (.10, .10)
        p["refused"] = a.random() < fail[1]
        p["rent"] = tri_a(*case["rent"]); p["ag"] = tri_a(*case["ag"])
        hu, none, m, hf, rat, f = tri_b(*HU), b.random(), tri_b(*M), tri_b(*FIRE), tri_b(*AFTER), tri_b(.25, 1.0, .75)
        if hu_fix is not None: hu = hu_fix
        if none < pnone: m = 1.0
        if mfix is not None: m = mfix
        hf = hf if fire else 0.0
        p["h"] = h_fd if loss == "fd" else m * hu + hf
        p["ha"] = rat * hu + hf
        p["hu"] = hu
        if base == "measured": p["bau"] = f * exp(-30 * hu)                # share f would start regrowing [A] x unpaid survival [D]
        if fix: p.update(fix)
        yield p

HORIZ = (30, 40, 50, 60, 100)

def stats(cost, tons, n):
    cs = sorted(c / t if t > 1e-9 else INF for c, t in zip(cost, tons))
    T = sum(tons)
    le = lambda x: sum(c <= x for c in cs) / n
    return dict(e=sum(cost) / T if T > 0 else INF, med=cs[n // 2], p10=cs[n // 10], p80=cs[8 * n // 10], p90=cs[9 * n // 10],
                none=sum(c == INF for c in cs) / n, le20=le(20), le50=le(50), le100=le(100), t=T / n)

def simulate(case, n=N, stop=30, horizons=(30,), hu=None, **k):
    if hu is not None: k["hu_fix"] = hu
    cost, tons = [], {H: [] for H in horizons}
    for p in draws(case, n, **k):
        c, t = run(p, stop); cost.append(c)
        for H in horizons: tons[H].append(t * exp(-p["ha"] * (H - 30)))     # payments over: after-payment rate from year 30
    return {H: stats(cost, tons[H], n) for H in horizons}

# ================================================================ survival table
SURV = []   # group, study, place, period, method_and_sample, measure, s10, s20, s30, tag, note
def study(group, name, place, period, method, measure, s10, s20, s30, tag, note=""):
    SURV.append([group, name, place, period, method, measure, s10, s20, s30, tag, note])
UN = "unpaid regrowth"
study(UN, "Nunes et al. 2020", "Brazilian Amazon, all states", "1985-2017", "MapBiomas annual 30 m, every annual cohort",
      "share of abandoned land not re-cleared: 65 % at 5 y", "0.43", "0.20-0.23", "0.10-0.20 (oldest cohorts, 21-32 y)", "S", "text sec. 3.2: 35/57/nearly 80 % re-cleared within 5/10/20 y; half-life 8 y")
_h = [.02, .10, .15, .165, .165, .155, .14, .12, .11, .095, .085, .075, .062, .055, .045, .04, .033, .028, .022, .018]
study(UN, "Schwartz et al. 2017", "one landscape, Peruvian Amazon (near Pucallpa)", "1985-2013", "Landsat, 19,805 regrowth patches sampled; model of yearly clearing by age",
      "product of (1 - yearly clearing probability)", sig(math.prod(1 - x for x in _h[:10]), 2), sig(math.prod(1 - x for x in _h), 2), "", "D", "curve of figure 3 read by eye; clearing peaks near age 5, about 0.02 a year at age 20")
study(UN, "Reid et al. 2018", "southern Costa Rica, 320 km2", "1947-2014", "aerial photographs", "not re-cleared", "", "0.50", "", "S", "abstract: 50 % within 20 y, 85 % within 54 y")
study(UN, "Piffer et al. 2022", "Brazilian Atlantic Forest", "1985-2019", "MapBiomas; 4.47 Mha regrown", "share of all regrowth still there in 2019, mixed ages: two thirds",
      "", "", "", "S", "not a survival curve; ephemeral patches lasted 7.9 y on average")
study(UN, "Smith et al. 2020", "Brazilian Amazon", "1985-2017", "MapBiomas 3.1", "60.6 % of all secondary forest mapped was cleared again by 2017; median age 7 y", "", "", "", "S", "mixed ages")
study("paid: planted trees", "Conservation Reserve Program (working paper 2025)", "United States cropland", "signups 1997-2003, trees seen to 2020", "regression discontinuity; satellite tree cover; 13,323 tracts",
      "effect on tree cover (share of tract) at 5-8, 9-12, 13-16, 17-20, >20 y after offer: .097 .082 .084 .076 .053", "0.84 (of the 5-8 y effect)", "0.78 (17-20 y)", "", "S", "enrolled share fell .258 to .028 as contracts ended; timber in a US market, not pasture")
study("paid: planted or retired land", "Zhang et al. 2024 (Grain for Green)", "China", "2001-2020", "MODIS land cover, cropland turned to forest in 2001 (not only contracted plots)",
      "still forest", "", "0.37 (18 y)", "", "S", "coarse sensor; 50 % back to cropland; weak")
study("paid: conservation of old forest", "Jayachandran et al., follow-up 2018", "Uganda", "2011-2016", "randomised villages, high-resolution satellite", "yearly tree loss 2.8 % paid vs 6.0 % control; after payments 7.4 vs 8.3 %", "", "", "", "S", "Table 3; old forest, not regrowth")
study("paid: conservation of old forest", "Socio Bosque suspension", "Ecuadorian Amazon", "2011-2017", "satellite; 63 enrolled, 449 not", "yearly loss 0.15 % paid vs 0.67 %; unpaid 2015-17: 0.43 vs 1.06 %", "", "", "", "S", "old forest, not regrowth")
study("planting survival", "Coleman et al. 2021", "Himachal Pradesh, India", "plantations to 2019", "Landsat, 430 plantations", "no gain in canopy cover even after 20+ years", "", "", "", "S", "not clearing; planting that did not take")
study("planting survival", "Banin et al. 2023 (university release)", "tropical Asia, 176 sites", "", "field plots", "planted saplings dead: 18 % year 1, 44 % year 5", "", "", "", "S", "stems, not area")

# derived curves for the three cases, from the distributions used below
def curves():
    cur = {"unpaid regrowth, Amazon (carried)": [], "paid regrowth, while paid (carried)": [], "after payments end, years since the end (carried)": []}
    fail = []
    for p in draws(CASES["Acre, all degraded pasture"], N):
        vals = (p["hu"] + 0.0, p["h"], p["ha"])
        for k, h in zip(cur, vals): cur[k].append(h)
    for k, hs in cur.items():
        hs.sort()
        mean = lambda t: sum(exp(-h * t) for h in hs) / len(hs)
        q = lambda t, f: exp(-hs[int((1 - f) * (len(hs) - 1))] * t)
        SURV.append(["derived", k, "Acre (transferred; nothing measured on paid land)", "", "this script",
                     f"mean share standing; yearly rate mean {sig(sum(hs) / len(hs))}, 10th {sig(hs[len(hs) // 10])}, 90th {sig(hs[9 * len(hs) // 10])}",
                     *(f"{sig(mean(t), 2)} ({sig(q(t, .1), 2)}-{sig(q(t, .9), 2)})" for t in (10, 20, 30)), "D", "mean (10th-90th); without programme collapse or refusal"])
curves()

# ================================================================ results
RES = []   # block, case, variant, expected, median, p10, p90, share_no_removal, le20, le50, le100, tonnes_per_ha_year, change_from_FD, note
def rec(block, case, variant, s, ref=None, note=""):
    RES.append([block, case, variant, sig(s["e"]), sig(s["med"]), sig(s["p10"]), sig(s["p80"]), sig(s["p90"]), sig(s["none"], 2), sig(s["le20"], 2), sig(s["le50"], 2), sig(s["le100"], 2),
                sig(s["t"] / 30), "" if ref is None or s["e"] == INF else sig(s["e"] - ref), note])
FD, NEW, AFT = {}, {}, {}
for name, case in CASES.items():
    FD[name] = simulate(case, loss="fd")[30]
    rec("check", name, "forest_design's own loss input (median 1.5 % a year), its draws", FD[name], None, "must give 48.2 and 36.7")
    AFT[name] = simulate(case, horizons=HORIZ)
    NEW[name] = AFT[name][30]
    rec("headline", name, "measured unpaid rate x paid/unpaid ratio + 10 % no effect", NEW[name], FD[name]["e"])
    for H in HORIZ[1:]:
        rec("payments stop at 30", name, f"carbon still standing at year {H}", AFT[name][H], NEW[name]["e"], "costs unchanged; after-payment rate from year 30; no new growth counted")
    for T in (10, 20):
        rec("payments stop early", name, f"payments end after year {T}; standing at year 30", simulate(case, FEW, stop=T)[30], NEW[name]["e"], "growth counted to 30; costs end at the stop")
    one = lambda label, note="", **k: rec("one change", name, label, simulate(case, FEW, **k)[30], NEW[name]["e"], note)
    one("headline at this draw count")
    one("fire added on top (as first published; repeats a growth discount)", fire=True)
    one("no chance of no effect", pnone=0.0)
    one("no collapse (kept: 10 % no effect)", fail=(0, .10))
    one("ratio .23 (Ecuador, matched), no chance of no effect", mfix=.23)
    one("chance of no effect 25 %", pnone=.25)
    one("payment never slows re-clearing (ratio 1)", mfix=1.0)
    one("ratio .13 (Costa Rica avoided clearing), no chance of no effect", mfix=.13)
    one("ratio .47 (Uganda, whole villages: upper bound), no chance of no effect", mfix=.47)
    one("no clearing on paid land", mfix=0.0)
    one("unpaid rate 3.5 % (Costa Rica, 50 % in 20 y) instead of Amazon", hu=.035)
    one("measured baseline instead of FD's share regrowing anyway", base="measured", note="s = f x unpaid survival to 30; f mode .75 [A]")
    one("no loss at all, no collapse or refusal", fix=dict(h=0.0, collapse=0), fail=(0, 0))

# single yearly rate that would give the old price, and the price at fixed rates
GRID = []
for name, case in CASES.items():
    for h in (0.0, .005, .01, .015, .02, .03, .04, .06, .08):
        rec("fixed yearly rate", name, f"loss on paid land fixed at {h:g}", simulate(case, FEW, fix=dict(h=h))[30], NEW[name]["e"])

# the single yearly rate (no separate fire) that returns forest_design's price
EQ = {}
for name, case in CASES.items():
    lo, hi = 0.0, .08
    for _ in range(9):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if simulate(case, FEW, fix=dict(h=mid))[30]["e"] < FD[name]["e"] else (lo, mid)
    EQ[name] = lo
    RES.append(["equivalent rate", name, "fixed yearly rate that returns forest_design's price", sig(FD[name]["e"]), *[""] * 8, "", "", f"rate {sig(lo, 2)} a year"])

# additionality floor: (r + k/(1-s)) / (g (1-l))
FL = []
s_base = [p["hu"] for p in draws(CASES["Acre, all degraded pasture"], N)]
su = lambda t: sum(exp(-h * t) for h in s_base) / len(s_base)
G = CO2_C * (2.1 * 1.25 + .2)                                      # FD: G_ACRE
for lab, s in (("nothing would regrow anyway", 0.0), ("all enrolled land would start regrowing: s = unpaid survival to 30", su(30)),
               ("three quarters would: s = .75 x unpaid survival", .75 * su(30)), ("Acre secondary share of deforested land, .18 (Nunes), young stands counted as full", .18),
               ("forest_design central", .12), ("forest_design cheap-land stress", .75)):
    for r, place in ((73, "Acre rent $73"), (JURUA_RENT, "Jurua rent $23.8")):
        FL.append(["additionality floor", place, f"{lab}; s = {sig(s, 2)}, k = $40, l = .28, no loss", sig((r + 40 / (1 - s)) / (G * (1 - .28))), *[""] * 8, "", "", "central growth 10.4 t CO2/ha/y; undiscounted formula"])
RES += FL
write("results.csv", ["block", "case", "variant", "expected_usd_per_net_t", "median", "p10", "p80", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100",
                      "net_t_per_ha_y", "change_usd_per_t", "note"], RES)
write("survival.csv", ["group", "study", "place", "period", "method_and_sample", "measure", "share_standing_10y", "share_standing_20y", "share_standing_30y", "tag", "note"], SURV)

# ================================================================ ledger
HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
        "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
ROUTE = "forest regrowth under a payment contract (class C)"
INC = "rent and owner premium; establishment; upkeep; monitoring and levy; overhead; leakage; additionality; re-clearing; fire (inside the growth rate); refusal and collapse; albedo; own emissions"
LG = []
def row(variant, s, name, miss):
    low = sig(s["p10"])
    if s["e"] <= 20: miss = "land status: " + STATUS[name] + "; class C storage; " + miss
    LG.append([ROUTE, variant, "AI calculation on published inputs", 2025, "", "", sig(s["e"]), low, "C", sig(AREA_HA[name] * s["t"] / 30 / 1e6, 2), INC, miss,
               "re-clearing of paid regrowth; land rent; leakage", "nunes2020;schwartz2017;uganda_after;ecuador_sb;ordonez_fd;heinrich;fd", "D on S and A"])
for name in CASES:
    miss = (f"{STATUS[name]}; paid-land re-clearing is transferred, not measured; no-effect weight assumed; leakage, premium, upkeep assumed (as forest_design); enrolled hectares assumed")
    row(f"expected (E20), {name}, carbon standing at year 30", NEW[name], name, miss)
    row(f"expected (E20), {name}, payments stop at 30, carbon standing at year 50", AFT[name][50], name, miss)
    row(f"expected (E20), {name}, payments stop at 30, carbon standing at year 100", AFT[name][100], name, miss)
write("ledger.csv", HEAD, LG)

for r in SURV:
    if r[0] == "derived": print(r[1], "|", r[5], "|", r[6], "|", r[7], "|", r[8])
    elif r[1].startswith("Schwartz"): print(r[1], r[6], r[7])
for r in RES:
    print(" | ".join(map(str, (r[0], r[1][:12], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[11], r[12]))))
for r in LG: print(r[1], r[6], r[7], r[9])
print("equivalent rate", {k: sig(v) for k, v in EQ.items()})
print("su", [sig(su(t)) for t in (5, 10, 20, 30)])
