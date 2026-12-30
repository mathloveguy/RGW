#!/usr/bin/env python3
"""Reconciles two AI desk models of steel slag on a tidal shore. Standard library only, deterministic.
Reads ../../challenge/lines.csv, ../slag/results.csv and ../slag/comparison.csv.
Writes bridge.csv, quote.csv, ledger.csv here. 2025 USD per net tonne of CO2 unless a row says otherwise."""
import csv, math, os
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
UP2 = os.path.join(HERE, "..", "..")
RATE, M = 0.075, 0.044                       # yearly charge; t CO2 per keq at 1 mol/eq


def read(*p):
    with open(os.path.join(*p), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write(name, hdr, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(hdr)
        w.writerows(rows)


# ------------------------------------------------------------------ inputs of both models
lines = read(UP2, "challenge", "lines.csv")
res = {(r["item"], r["case"]): r["value"] for r in read(HERE, "..", "slag", "results.csv")}
cmp_ = {(r["item"], r["case"]): r for r in read(HERE, "..", "slag", "comparison.csv")}
NAMES = {"documented": "documented_worst", "central": "central", "favorable": "favorable"}
STUDY_SHARE = {"documented": .036, "central": .15, "favorable": .50}     # N challenge, SH
STUDY_UP = {"documented": .7, "central": .7, "favorable": .8}            # N challenge, UP
EQ = 10.7                                                                # N eq/kg yardstick


def study_line(case, start, disc=False):
    for r in lines:
        if (r["attempt"] == "tidal shore, evidence" and r["case"].startswith(case) and "Puro" in r["case"]
                and ("; discounted" in r["case"]) == disc and r["line"].startswith(start)):
            return float(r["usd_per_gross_t"])
    raise KeyError((case, start))


STUDY_USD = {c: study_line(c, "TOTAL") for c in NAMES}
STUDY_DISC = {c: study_line(c, "TOTAL", True) for c in NAMES}
PURO_MON = study_line("central", "MRV")
ISO_MON = next(float(r["usd_per_gross_t"]) for r in lines if r["attempt"] == "tidal shore, evidence"
               and r["case"].startswith("central") and "Isometric" in r["case"] and r["line"] == "MRV")

GROUPS = [("slag price", ("price",)), ("baseline uptake and lost present use", ("base", "disp")),
          ("crushing or screening", ("crush",)), ("loading and haul", ("haul",)),
          ("placing and re-working", ("place",)), ("share reacting in ten years (with grain size)", ("share",)),
          ("alkali content, CO2 per alkali, crust loss", ("eq", "up", "keep")),
          ("own emissions (net-to-gross)", ("nf", "emis")),
          ("monitoring, registry, metals and pH", ("mon",)), ("staff, permits, closure overhead", ("ovh", "mm"))]


def gross(p):
    return p["eq"] * p["share"] * p["up"] * p["keep"] * M


def net(p):
    return gross(p) * p["nf"] - p["emis"] - p["base"] - p["disp"]


def slag_cost(p):
    return (p["price"] + p["crush"] + p["haul"] + p["place"]) * (1 + p["ovh"])


def cost(p):
    return slag_cost(p) / net(p) + p["mon"] * p["mm"] if net(p) > 0 else None


def study(c):
    return dict(price=0., base=0., disp=0., crush=0., haul=1.31, place=0., share=STUDY_SHARE[c], eq=EQ, up=STUDY_UP[c],
                keep=1., nf=.95, emis=0., mon=PURO_MON, ovh=.10, mm=1.1 / .95)


def blind(c):
    g = lambda k: float(res["input_" + k, NAMES[c]])
    return dict(price=g("slag"), base=g("baseline"), disp=g("displace"), crush=g("process"), haul=g("load") + g("km") * g("tkm"),
                place=g("place") + g("rework"), share=min(g("cap"), 1 - (1 - 10 * g("k_um") / (g("D_mm") * 500)) ** 3),
                eq=g("ta"), up=g("eta"), keep=g("precip"), nf=1., emis=(g("km") * g("ef_tkm") + g("ef_hand")) / 1000,
                mon=g("mrv_fix") / 1e6 + g("registry"), ovh=g("ovh"), mm=1.)


# ------------------------------------------------------------------ reaction: one depth law for both models
def depth(share, mm):                        # mm of surface consumed that gives this share of a sphere
    return mm / 2 * (1 - (1 - share) ** (1 / 3))


def share_of(d, mm):
    return 1 - max(0., 1 - 2 * d / mm) ** 3


D_STUDY = {c: depth(STUDY_SHARE[c], 20.) for c in NAMES}                 # the study's shares are for about 20 mm lumps
D_BLIND = {c: float(res["input_k_um", NAMES[c]]) / 100 for c in NAMES}   # um/y over ten years, in mm
D_CEN = math.sqrt(D_STUDY["central"] * D_BLIND["central"])               # judgment: geometric middle


def dfac(d, mm):                             # depth grows with the square root of time (A: crusted surface)
    F = [share_of(d * math.sqrt(t / 10), mm) for t in range(11)]
    return sum((F[t] - F[t - 1]) / (1 + RATE) ** t for t in range(1, 11)) / F[10]


def timed(p, D):                             # emissions and lost use at once; uptake and baseline over ten years
    n = (gross(p) * p["nf"] - p["base"]) * D - p["emis"] - p["disp"]
    return slag_cost(p) / n + p["mon"] * p["mm"] if n > 0 else None


# ------------------------------------------------------------------ reconciled inputs
GBP, INFL03, INFL08, DENS = 1.32, 1.85, 1.60, 1.8   # USD/GBP 2025 [U excerpt]; UK price level to 2025 [U, recalled]; t/m3 [A]
SEAFORD = 451 / 360 * INFL03 * GBP / DENS            # S: 360,000 m3 for GBP 451k, haul at most 2 km, 2002-03
CIRIA = [v * INFL08 * GBP / DENS for v in (1.5, 20.)]   # S: GBP 1.50-20/m3, 2008
CIRIA_MID = math.sqrt(CIRIA[0] * CIRIA[1])
BASE10 = [v * math.sqrt(10 / 30) / 1000 for v in (8.7, math.sqrt(8.7 * 29.2))]  # N 8.7-29.2 kg/t after 30 y, root-time scaled
ECO = 1.0                                    # A: USD 1M/y for metals, pH and shore sampling at 1 Mt/y

b = blind("central")
# Independent check: unused slag is abundant, and the central depth is the study's (the one informed by a seawater test)
CEN = dict(price=0., base=BASE10[1], disp=0., crush=3., haul=b["haul"], place=b["place"], share=share_of(D_STUDY["central"], 5.), eq=EQ, up=.7, keep=.9,
           nf=1., emis=b["emis"], mon=ISO_MON + ECO, ovh=.15, mm=1.)
FAV = dict(price=0., base=BASE10[0], disp=0., crush=0., haul=SEAFORD, place=0., share=.50, eq=EQ, up=.8, keep=1.,
           nf=1., emis=.0027, mon=PURO_MON + ECO, ovh=.10, mm=1.)
DOC = dict(CEN, price=5., disp=.005, crush=1., share=STUDY_SHARE["documented"], keep=1.)
LOCAL = dict(FAV)                             # 2 km haul: the first pass's favorable case
BARGE_KM = 200.                              # A: mean barge leg when the placing front is hundreds of km long
FAV = dict(FAV, haul=1.31 + BARGE_KM * .008 + SEAFORD, emis=LOCAL["emis"] + BARGE_KM * float(res["input_ef_tkm", "favorable"]) / 1000)
D_FAV = D_STUDY["favorable"]
T_CEN, T_FAV, T_DOC = dfac(D_STUDY["central"], 5.), dfac(D_FAV, 20.), dfac(D_STUDY["documented"], 20.)


def f(x, n=1):
    return "no net removal" if x is None else f"{x:.{n}f}"


# ------------------------------------------------------------------ bridge: average over every order of swaps
def bridge(a, z, fn):
    k = len(GROUPS)
    val = {}
    for bits in range(1 << k):
        p = dict(a)
        for i in range(k):
            if bits >> i & 1:
                p.update({q: z[q] for q in GROUPS[i][1]})
        val[bits] = fn(p)
    if any(v is None for v in val.values()):
        raise ValueError("a swap has no net removal")
    out = []
    for i in range(k):
        s = 0.
        others = [j for j in range(k) if j != i]
        for n in range(k):
            wt = math.factorial(n) * math.factorial(k - 1 - n) / math.factorial(k)
            for sub in combinations(others, n):
                bits = sum(1 << j for j in sub)
                s += wt * (val[bits | 1 << i] - val[bits])
        out.append(s)
    assert abs(sum(out) - (fn(z) - fn(a))) < 1e-6
    return out


WHY = {
 "slag price": ("study, for unused slag", "Over a quarter of European and most Chinese steel slag is not recovered; steel slag sells for cents to a few dollars; upper average for non-granulated US slag 7.7 [N, from USGS]; zero holds only for unused slag"),
 "baseline uptake and lost present use": ("rebuild on baseline; no lost use for unused slag", "Study's own rule subtracts baseline uptake but its shore rows set it to zero; 8.7-29.2 kg/t in 30 years [N]"),
 "crushing or screening": ("rebuild, but not an extra cost for lumps", "Works already crush slag to recover iron [S, Nippon Steel report 109]; finer sizes are extra; Bond energy is cents, plant cost assumed"),
 "loading and haul": ("rebuild; at 1 Mt/y even the best site needs a barge leg", "Study's 1.31 is an open-pit haul of 6-10 minutes; a 2 km shingle beach contract cost about 1.7 with placing [S, D]; barge rate per t-km assumed"),
 "placing and re-working": ("rebuild", "Study left it out; beach contracts GBP 1.5-20/m3 including haul [S]"),
 "share reacting in ten years (with grain size)": ("study, weakly; judgment on both sides", "Nothing measured past 44 days; study 0.53 mm and rebuild 0.30 mm of surface consumed; the study's is informed by a seawater test"),
 "alkali content, CO2 per alkali, crust loss": ("study", "0.6-0.8 mol per eq modeled near coasts; 10.7 eq/kg from milled slag; crust loss unmeasured"),
 "own emissions (net-to-gross)": ("rebuild", "Study's flat 5 % ignores that emissions follow slag mass, not CO2"),
 "monitoring, registry, metals and pH": ("study plus an ecology line", "Published registry fee plus a built-up programme; no price for shore placement exists"),
 "staff, permits, closure overhead": ("neither", "10 % or 15 % of operations, both assumed"),
}


def vals(p, keys):
    return " / ".join(f"{p[k]:.3g}" for k in keys)


rows = []
for c, rec in (("central", CEN), ("favorable", FAV)):
    s, z = study(c), blind(c)
    B, R = bridge(s, z, cost), bridge(s, rec, cost)
    rows.append([c, "usd per net t", "STUDY figure", "", "", "", f(cost(s), 2), "", f(cost(s), 2), "", "undiscounted, Puro fee"])
    run, run2 = cost(s), cost(s)
    for (g, keys), x, y in zip(GROUPS, B, R):
        run, run2 = run + x, run2 + y
        rows.append([c, "usd per net t", g, vals(s, keys), vals(z, keys), vals(rec, keys), f"{x:.2f}", f"{run:.2f}", f"{y:.2f}", *WHY[g]])
    rows.append([c, "usd per net t", "REBUILD / RECONCILED figure", "", "", "", f(cost(z), 2), f"{run:.2f}", f(cost(rec), 2), "", "undiscounted"])
    ts, tz = STUDY_DISC[c] - STUDY_USD[c], float(res["cost_time_charged_10y", c]) - cost(z)
    tr = timed(rec, T_CEN if c == "central" else T_FAV) - cost(rec)
    rows.append([c, "usd per net t", "time charge at 7.5% (added to each total)", f"{ts:.2f}", f"{tz:.2f}", f"{tr:.2f}", f"{tz - ts:.2f}", f"{run + STUDY_DISC[c] - STUDY_USD[c] + tz - ts:.2f}",
                 f"{tr - ts:.2f}", "neither", "reaction over time is unmeasured; study log time, rebuild steady, reconciled square-root time"])
s, z = study("documented"), blind("documented")
for label, fn, k in (("usd per t slag, with overhead", slag_cost, 1), ("net kg CO2 per t slag", net, 1000)):
    B, R = bridge(s, z, fn), bridge(s, DOC, fn)
    rows.append(["documented", label, "STUDY figure", "", "", "", f"{fn(s) * k:.2f}", "", f"{fn(s) * k:.2f}", "", "no dollar bridge exists because the rebuild has no net removal"])
    run = fn(s) * k
    for (g, keys), x, y in zip(GROUPS, B, R):
        if abs(x) + abs(y) < 1e-9:
            continue
        run += x * k
        rows.append(["documented", label, g, vals(s, keys), vals(z, keys), vals(DOC, keys), f"{x * k:.2f}", f"{run:.2f}", f"{y * k:.2f}", *WHY[g]])
    rows.append(["documented", label, "REBUILD / RECONCILED figure", "", "", "", f"{fn(z) * k:.2f}", f"{run:.2f}", f"{fn(DOC) * k:.2f}", "", ""])
write("bridge.csv", ["case", "unit", "row", "study_input", "rebuild_input", "reconciled_input", "study_to_rebuild", "running", "study_to_reconciled", "better_supported", "why"], rows)

# checks that both models are reproduced
for c in NAMES:
    assert abs(cost(study(c)) - STUDY_USD[c]) < .06, c
    q = cost(blind(c))
    assert f(q, 2) == cmp_["usd_per_net_t_uncharged", NAMES[c]]["blind_frozen"] or q is None, (c, q)

# ------------------------------------------------------------------ quoted figures and sensitivities
Q = []


def quote(name, p, D, note, lo="", hi=""):
    n = net(p)
    Q.append([name, f(cost(p)), f(timed(p, D)), lo, hi, f"{p['share']:.3f}", f"{gross(p) * 1000:.0f}", f"{n * 1000:.0f}",
              f"{slag_cost(p):.2f}", f"{p['mon'] * p['mm']:.2f}", f"{1 / n:.1f}" if n > 0 else "", note, "D on A"])
    return cost(p)


SITE = dict(CEN, haul=CIRIA_MID, place=0., emis=.005)
LOW_C = SITE
F_ALL = dict(FAV, share=1.)
F_BAD = dict(FAV, share=.25, haul=2 * FAV["haul"])
quote("documented", DOC, T_DOC, "3.6% is a land heap of mostly blast-furnace slag; central cost lines, no fine crushing")
quote("documented share with every favorable cost line", dict(FAV, share=.036, up=.7), T_DOC, "5 kg/t baseline subtracted")
quote("documented share, favorable cost lines, no baseline", dict(FAV, share=.036, up=.7, base=0.), T_DOC, "generous")
quote("CENTRAL", CEN, T_CEN, "unused slag, crushed to 5 mm, 150 km by barge, study's reacted depth", f(cost(LOW_C)), "no net removal")
quote("central, study's 15% lump slag, screened only", dict(CEN, crush=1., share=.15, keep=1.), dfac(D_STUDY["central"], 20.), "same cost lines")
quote("central, reacted depth as in the rebuild (0.30 mm)", dict(CEN, share=share_of(D_BLIND["central"], 5.)), dfac(D_BLIND["central"], 5.), "")
quote("central, reacted depth 0.12 mm (3.6% of lumps)", dict(CEN, share=share_of(D_STUDY["documented"], 5.)), dfac(D_STUDY["documented"], 5.), "")
quote("central, reacted depth 0.40 mm (middle of the two models)", dict(CEN, share=share_of(D_CEN, 5.)), dfac(D_CEN, 5.), "")
quote("central, USD 5 slag with a present use, depth 0.40 mm (first pass's central)", dict(CEN, price=5., disp=.005, share=share_of(D_CEN, 5.)), dfac(D_CEN, 5.), "")
quote("central, half the alkalinity lost to carbonate crust", dict(CEN, keep=.5), T_CEN, "sensitivity")
for v in (1., 10.):
    quote(f"central, crushing and screening USD {v:.0f} per t", dict(CEN, crush=v), T_CEN, "sensitivity")
quote("central, haul within a few km (low end of range)", LOW_C, T_CEN, "small site only: 1 Mt/y needs hundreds of km of shore")
quote("FAVORABLE", FAV, T_FAV, "20 mm lumps, half reacted, unused slag, 200 km barge leg plus beach rate", f(cost(F_ALL)), f(cost(F_BAD)))
quote("favorable, 2 km haul only (first pass's favorable)", LOCAL, T_FAV, "small site only; monitoring not raised for small scale")
quote("favorable, 2 mm sand (0.5 mm depth, USD 3.5 crushing)", dict(FAV, crush=3.5, share=share_of(.5, 2.), emis=.0047), dfac(.5, 2.), "no sand loss")
quote("favorable, everything reacts", F_ALL, 1 / (1 + RATE), "paper")
quote("favorable, 25% reacts and handling doubles", F_BAD, dfac(depth(.25, 20.), 20.), "")
quote("favorable, handling free, half reacts", dict(LOCAL, haul=0.), T_FAV, "PAPER: replaces the study's 3.7; monitoring alone")
quote("favorable, handling free, Isometric fee", dict(LOCAL, haul=0., mon=ISO_MON + ECO), T_FAV, "PAPER")

# coastal works that already pay for placing slag
PURO100 = 4.0 * 1.13                         # N Puro EUR 4.00 at 100 kt/y, held below that


def mon_small(q):                            # study's programme (one site), fee, data; half the ecology budget
    e = max(0., min(1., math.log10(q / 1e5)))
    fee = PURO100 + (0.9 * 1.13 - PURO100) * e
    return (893666 + 226339 + .5e6) / q + fee + .39


EU = .7                                      # U Mt/y steelworks slag in EU+GB hydraulic engineering, 2023
for name, d, mm, u in (("coastal works, armour stone 200 mm, central depth", D_CEN, 200., .7), ("coastal works, armour stone 200 mm, favorable depth", D_FAV, 200., .8),
                       ("coastal works, 100 mm stone, central depth", D_CEN, 100., .7), ("coastal works, 100 mm stone, favorable depth", D_FAV, 100., .8),
                       ("coastal works, loose 20 mm fill, central depth", D_CEN, 20., .7), ("coastal works, loose 20 mm fill, favorable depth", D_FAV, 20., .8)):
    p = dict(LOCAL, haul=0., share=share_of(d, mm), up=u, emis=0.)
    n = net(p) * EU * 1e6
    p["mon"] = mon_small(n) if n > 0 else 0.
    quote(name, p, 1., f"SPECIAL SETTING: works pay all handling and would not otherwise use slag; all {EU} Mt/y of it gives {max(n, 0) / 1000:.0f} kt CO2/y")
# ------------------------------------------------------------------ cooling-water variant (added later; checked by a second session, 31 Dec)
FLOW = 6.04 * 8.76 * .6 * .156e9             # N m3/y, Dangjin-size coal station at 60 % load (../../challenge)
ANC = {(r["line"], r["case"]): float(r["value"]) for r in read(HERE, "..", "ancillary", "results.csv") if r["scale"] == "100kt"}
GRIND, E_GRIND = 45 * .08 + 2.0, 45 * .4 / 1000   # N 45 kWh/t to about 40 um at $0.08, plus mill $2/t [A]; t CO2 per t slag
T_WATER = sum(1 / (1 + RATE) ** t for t in (1, 2, 3)) / 3    # A: air-sea uptake spread over years 1-3
WATER = {}


def water(name, note, share, up, keep, cap, haul, e_haul, base, capex, opex, permit, mon, ovh, price=0., disp=0., lone=False, lo="", hi="", grind=GRIND):
    """cap: added alkalinity, mol/kg. One outfall; capex $, opex and permit monitoring $/y; mon $/net t."""
    p = dict(price=price, base=base, disp=disp, crush=grind, haul=haul, place=0., share=share, eq=EQ, up=up, keep=keep, nf=1., emis=e_haul + E_GRIND, mon=0., ovh=ovh, mm=1.)
    q = FLOW * 1025 * cap / 1000 * up * keep * M            # gross t CO2/y; cap/1000 turns eq/kg into keq/kg
    slag = q / gross(p)
    p["place"] = (capex * RATE + opex) / slag               # dosing equipment and crew, $/t slag
    qn = slag * net(p)
    if isinstance(mon, str):                                 # checker: fixed programme divided by this outfall's own tonnes
        fix, lab, fee = (ANC["d_inplace_" + x, mon] for x in ("fixed_program", "sampling_lab", "registry_fee"))
        mon = fix * 1e5 / qn + lab + fee
    p["mon"] = (mon if not lone else (893666 + 226339) / qn + PURO100 + .39) + permit / qn
    WATER[name] = (q / 1e6, slag / 1e6, qn / 1e6)
    return quote(name, p, T_WATER, f"{note}; one outfall: {q / 1000:.0f} kt gross, {qn / 1000:.0f} kt net CO2/y, {slag / 1000:.0f} kt slag/y", lo, hi)


W_C = dict(share=.65, up=.7, keep=.9, cap=250e-6, haul=CEN["haul"], e_haul=(b["emis"]), base=BASE10[1], capex=5e6, opex=.5e6, permit=.25e6, mon="central", ovh=.15)
W_F = dict(share=1., up=.8, keep=1., cap=500e-6, haul=SEAFORD, e_haul=LOCAL["emis"], base=BASE10[0], capex=2e6, opex=.3e6, permit=.1e6, mon="low", ovh=.10)
W = "cooling water, "
water(W + "laboratory-documented 75% (bottles, 48 h), central costs", "NO OUTFALL MEASUREMENT EXISTS", **dict(W_C, share=.75))
c_lo = water(W + "central, slag from the works' own yard (2 km)", "sensitivity", **dict(W_C, haul=SEAFORD, e_haul=LOCAL["emis"]))
c_hi = water(W + "central, half the central share (32.5%)", "settling or slow release", **dict(W_C, share=.325))
water(W + "central, mill capital and wear USD 8 per t slag", "sensitivity", **dict(W_C, grind=45 * .08 + 8.0))
water(W + "favorable, dose held at +250 umol/kg", "sensitivity", **dict(W_F, cap=250e-6))
water(W + "central, one outfall with its own programme", "sensitivity", **dict(W_C, lone=True))
water(W + "central, USD 5 slag with a present use (Korea)", "sensitivity", **dict(W_C, price=5., disp=.005))
f_lo = water(W + "favorable, monitoring pooled over 1 Mt/y", "ten or more outfalls", **dict(W_F, mon=PURO_MON))
f_hi = water(W + "favorable costs, central reaction and dose", "65%, 0.7, +250", **dict(W_F, share=.65, up=.7, keep=.9, cap=250e-6))
water(W + "CENTRAL", "unused slag ground to 40 um, checked shore haul, +250 umol/kg, programme as at 100 kt/y divided by its own tonnes", **W_C, lo=f(c_lo), hi=f(c_hi))
water(W + "FAVORABLE", "works' own outfall, 2 km, everything dissolves, +500 umol/kg", **W_F, lo=f(f_lo), hi=f(f_hi))
write("quote.csv", ["case", "usd_per_net_t", "usd_per_net_t_time_charged", "low", "high", "share_ten_years", "gross_kg_per_t_slag", "net_kg_per_t_slag",
                    "usd_per_t_slag", "monitoring_usd_per_net_t", "t_slag_per_net_t", "note", "tag"], Q)

# ------------------------------------------------------------------ ledger
HDR = list(read(UP2, "challenge", "ledger.csv")[0].keys())
MISS = "no site; ten-year reaction in the sea unmeasured; shore lease or seabed rent; coastal and waste permits beyond overhead; removal or repair if metals or crust cause harm; loss of slag by waves; slag supply contract; UK rates inflated with recalled indices"
INC = "slag price; screening or crushing; loading, haul, placing; overhead for staff, permits, closure; monitoring with published registry fee; $1M/y ecology; own emissions; baseline uptake; lost present use"
qd = {r[0]: r for r in Q}
L = []
for key, var, low, scale, miss, bind in (
    ("documented", "slag on tidal shore, reconciled documented: 3.6% reacts in ten years (land heap); no net removal", "", "", MISS, "baseline and own emissions exceed uptake"),
    ("CENTRAL", "slag on tidal shore, reconciled central: unused slag at a coastal works, crushed to 5 mm, 150 km barge, undiscounted", qd["CENTRAL"][3], "1 (assumed)", MISS, "share reacting in ten years; handling per tonne of slag"),
    ("FAVORABLE", "slag on tidal shore, reconciled favorable: unused 20 mm slag, 200 km barge leg, 50% reacts in ten years, undiscounted", qd["FAVORABLE"][3], "1 (assumed)", MISS, "share reacting in ten years; handling per tonne of slag"),
    ("favorable, handling free, half reacts", "PAPER CASE: slag on tidal shore, reconciled, all handling free, 50% reacts, 1 Mt/y; monitoring only", "", "1 (assumed)", MISS + "; loading, haul and placing (assumed free; no such stream found at this scale)", "no free slag stream of this size"),
    ("coastal works, loose 20 mm fill, favorable depth", "PAPER CASE: coastal works already pay for placing loose 20 mm slag, 50% reacts; all 0.7 Mt/y used in EU and GB water works", "", "", MISS + "; proof that the works would otherwise not use slag; price difference against rock", "tonnage and additionality"),
    ("coastal works, armour stone 200 mm, central depth", "coastal works, 200 mm slag armour stone, central reacted depth; no net removal", "", "", MISS, "large stone hardly reacts")):
    r = qd[key]
    num = r[1] if "no" not in r[1] else ""
    n, g = float(r[7]), float(r[6])
    if key.startswith("coastal") and num:
        scale = f"{n * EU / 1000:.3f}"
    L.append(["replication/reconcile_slag", var, "AI reconciliation of two AI desk estimates", "2025 (inherited fees and wages mixed)", f"{float(num) * n / g:.1f}" if num else "",
              f"{n / g:.2f}", num, low or num, "A", scale, INC if "handling free" not in var else "monitoring with published registry fee; $1M/y ecology; baseline uptake; residual emissions; handling set to zero", miss + (f"; with time charge {r[2]}" if num else ""), bind, "study;rebuild;ea_coast;slag_seawater;slag_land;oosterschelde", "D on A"])
INC_W = "grinding to 40 um with assumed mill cost; loading and haul; dosing equipment and crew; overhead for staff, permits, closure; monitoring programme as at 100 kt/y divided by the outfall's own tonnes, with registry fee; metals and pH permit sampling; own emissions; baseline uptake; carbonate loss (central)"
MISS_W = "no outfall measurement; grain settling measured nowhere; discharge or waste permit may be refused; metals removal; slag price and lost present use (unused slag assumed); dust and slurry handling; outfall owner's fee; closure of the host power station"
for key, var in ((W + "laboratory-documented 75% (bottles, 48 h), central costs", "ground slag in cooling water, 75% dissolves as in 48 h bottle test, central costs; no outfall measurement; checked by a second AI session"),
                 (W + "CENTRAL", "ground slag in cooling water, reconciled central: unused slag at a coastal works, 65% dissolves, +250 umol/kg, one Dangjin-size outfall, undiscounted; checked by a second AI session"),
                 (W + "FAVORABLE", "ground slag in cooling water, reconciled favorable: works' own outfall, all dissolves, +500 umol/kg, undiscounted; checked by a second AI session")):
    r = {x[0]: x for x in Q}[key]
    n, g = float(r[7]), float(r[6])
    paper = "PAPER CASE: " if float(r[1]) <= 5 else ""
    L.append(["replication/reconcile_slag", paper + var, "AI reconciliation of two AI desk estimates", "2025 (inherited fees and wages mixed)", f"{float(r[1]) * n / g:.1f}", f"{n / g:.2f}", r[1], r[3] or r[1], "A",
              f"{WATER[key][2]:.3f} per outfall", INC_W, MISS_W + f"; with time charge {r[2]}", "handling and grinding per tonne of slag; dose cap per outfall; unmeasured dissolution in a plume", "study;rebuild;slag_seawater;ancillary;korea", "D on A"])
write("ledger.csv", HDR, L)

print("beach contract, USD/t slag:", f"{SEAFORD:.2f}", "CIRIA range", [round(v, 2) for v in CIRIA], "middle", round(CIRIA_MID, 2))
print("reacted depth mm, study / rebuild:", {c: (round(D_STUDY[c], 3), D_BLIND[c]) for c in NAMES}, "reconciled", round(D_CEN, 3))
print("Bond energy 100 mm to 5 / 2 mm at 16 kWh/st:", [round(160 * (p ** -.5 - 1e5 ** -.5) * 1.1023, 2) for p in (5000, 2000)], "kWh/t")
need = 5 - FAV["mon"]
print("favorable: slag cost with overhead allowed for $5 at 50 / 100 %:", [round(need * net(dict(FAV, share=x)), 2) for x in (.5, 1.)])
for usd in (20, 40):
    s10 = (slag_cost(FAV) / (usd - FAV["mon"]) + FAV["emis"] + FAV["base"]) / (EQ * .8 * M)
    print(f"favorable handling, share needed for ${usd}: {s10:.0%}, depth on 20 mm lumps {depth(min(s10, 1.), 20.):.2f} mm")
print("EA imported recharge GBP 8-32/m3 as USD/t:", [round(v * INFL08 * GBP / DENS, 1) for v in (8, 32)])
print("barge, St. Louis USD/short ton 13.01 over about 1,700 km [U]:", round(13.01 / .9072 / 1700, 4), "USD/t-km")
print("favorable Mt slag/y, km of 50 m x 0.1 m shore per year:", round(1 / net(FAV), 1), round(1e6 / net(FAV) / 1e4), "central", round(1 / net(CEN), 1), round(1e6 / net(CEN) / 1e4))
for r in Q:
    print(r[:5], r[5:11])
for r in rows:
    print(r[0], "|", r[2], "|", r[3], "|", r[4], "|", r[5], "|", r[6], r[7], r[8])
