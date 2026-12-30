#!/usr/bin/env python3
"""Ranks the proposed measurements and computes the sample sizes quoted in README.md.
Stdlib only, deterministic, no network. Imports no other note; writes only tests.csv and after_reconciliation.csv here.
Numbers taken from other notes are constants here. Thin-lift lime costs: ../inplace/ledger.csv (5,000 and 25,000 ha) and
calls of lift("best", A=..., over=...) in a scratch copy of ../inplace/inplace.py (500 and 2,000 ha; dumped-pile shares). Nothing here is a result: it is a work plan.
To re-rank, change p, reach, gate, cost or months in T and run again.
Tags: [S] opened source, [N] sibling note, [D] derived here, [A] assumed, [U] unverified."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))

# score = p * gate * reach / (cost * months)      units: t CO2/y per dollar-month
#   p      chance [A] that the result moves the route across a go / no-go line (favorable stack at or below $10)
#   gate   chance [A] that the earlier test which must come first leaves this one worth doing
#   reach  Mt/y the route could deliver at its favorable price (from the notes, or [A])
#   cost   thousand dollars including labor at $600 a day [A]; floors of $10k and 2 months are applied,
#          because arranging any test costs about that much time [A]
KEYS = ("id test route claim need_5 need_20 best_estimate estimate_tag pass_threshold kill_threshold method scale "
        "months cost_kusd cost_tag cost_basis needs_a_person usd_from usd_to p gate reach_mt_y reach_basis note").split()
def t(*a):
    assert len(a) == len(KEYS), (a[0], len(a), len(KEYS)); return dict(zip(KEYS, a))
T = [
 t("M1", "Re-analyse the open field data on seed-applied weathering microbes", "microbial; coverage",
   "extra inorganic carbon per hectare, with the field as the unit", "4.8 t CO2/ha/y with best inputs; 21 central [N]", "0.9 t/ha/y with best inputs [D on N]",
   "7.5 (95% interval about 0 to 15) as an upper limit, one season; 0.8-1.5 in soil columns", "S/D",
   "go to M2: L90 at least 2.0 t/ha/y (field-level one-sided 90% lower bound); report separately whether L90 is at or below 0", "stop for the $5 question (wins over go): U90 below 4.8 t/ha/y, or adjusting for starting carbonate halves the estimate and takes its lower bound to 0 or below; otherwise hold",
   "written script: Welch test on field means, permutation, baseline adjustment (../microbial/reanalysis)", "desk, public data", 0.1, 0.1, "A", "script written; one 36.5 kB download and a run of seconds remain", "owner's explicit approval to download Field trial dataset.xlsx (36.5 kB, CC BY 4.0)",
   "3.7", "16 (column rate), or no removal", .2, 1, 10, "A: about 5 Mha at 2 t/ha/y", "READY, NOT RUN; likeliest outcome hold; cannot kill the route, show a silicate source or replicate; no coordinates, dates or per-point bulk density; company-funded trial; p is the chance of go or stop [A]"),
 t("L1", "Carbide-lime paper trail: idle stock census, sample depths behind 68.7%, registry rules", "inplace thin lifts; challenge pools; levers (d)",
   "how much lime is unused, flat and unwanted by kilns", "about 8.7 Mt/y wet lime and 36,000 ha; 6 Mt/y and 25,000 ha give $5.1 [N]", "0.4 Mt/y wet and 500 ha at favorable inputs [D]",
   "unused share 0, 25 or 60%; one short search verified no large idle deposit", "S, conflicting",
   "a cluster with at least 0.8 Mt/y wet idle lime and 2,000 ha", "none found above 0.4 Mt/y and 500 ha (set aside, not disproven)",
   "satellite images, city waste bulletins, letters to authors and registries", "desk and data request", 1.5, 9, "A", "remaining: about 12 analyst days, $2k images",
   "letters to the slag-inventory authors and to two registries", "5.1 (humid); 7.6-18 arid", "16.9 (500 ha), or no route", .35, 1, .6, "A: a third of the inplace supply; arid lime cannot reach $5", "PARTLY DONE; kill mark still open; Wuhai 2025 0.56 Mt/y landfilled (mixed category), area unknown; a humid-climate source would raise p and reach again"),
 t("E1", "Screen public discharge data for large acid-neutralized alkaline effluents", "waters, alkaline effluent",
   "one site discards enough dissolved alkalinity", "61 kt CO2/y without a registry fee; 180 with Puro, 320 with Isometric [N]", "about 24 kt/y with Puro [D]", "no site found; 11-32 Mt/y global claim (abstract)", "S/U",
   "one coastal or large-river site at or above 180 kt CO2/y (about 230 kt/y sulfate)", "no site above 24 kt CO2/y (about 31 kt/y sulfate)",
   "sulfate and chloride loads as a tracer of the acid used", "desk, public data", 2, 5, "A", "remaining: one hand-run regulator query and soda ash permits", "a person to run the query; permission from any site",
   "Rosignano 12-64 (17-69 with fee) [N]", "5 (180 kt/y), or no route", .2, 1, 1, "A: a few large sites", "RUN, verdict HOLD: screen not completed; Rosignano 19-26 kt/y inferred from permits (../evidence/effluents); US data only at first; sulfate is reported only where a permit requires it"),
 t("S1", "Alkalinity released by unground slag in seawater against time (retired as a deciding test)", "challenge, cooling water and tidal shore; waters; korea",
   "eq of alkalinity per kg slag within hours, 30 days and longer", "not reachable: a charged-haul shore at any share; cooling water 32 at 100% yield [N]", "shore: 12 at a 50% ten-year share, 34 at 15% [N]", "gravel 1-15% of 10.7 eq/kg at 30 days, 4-60% at ten years (judgment); fine slag 6.9-12.7 eq/kg in days (lab)", "A/S",
   "none for $5; $10 on a shore needs 6.9 eq/kg (8.4 discounted) within ten years [N]", "none: a 30-day result does not bound the ten-year share", "only if revived: abrasion and a much longer endpoint", "bench", 3, 18, "A", "as the earlier design",
   "slag samples from a steelmaker; a laboratory", "shore 12 favorable, 34 central, 132 documented; cooling water 32, 86", "unchanged by any 30-day result", .02, 1, 1, "A: mills beside large outfalls", "RETIRED for the $5 question; science value remains; see ../evidence/slag_seawater and ../challenge"),
 t("L2", "Core one old carbide-lime yard", "inplace; challenge pools; levers (d); evidence",
   "share of the pile already carbonated, by depth", "not reachable at 5,000 ha (7.1 with no baseline) [D]", "pile below about 59% at favorable inputs, 5,000 ha [D]", "0.4% modeled, 4-10% if it errs as elsewhere; 68.7% a year in a preprint", "D/S, disputed",
   "pile average at or below 10%", "pile average at or above 23% (favorable cost passes $10 at 5,000 ha)", "coulometry, thermogravimetry, bulk density, X-ray diffraction", "site core", 4, 24, "A with S drill and TGA prices", "itemized in README",
   "a site owner's agreement; excavation and safety permits; driller; laboratory", "7.1 (no baseline)", "9.3 at 20%, 16.0 at 50% (5,000 ha)", .2, .5, .6, "A", "gate: L1 finds a yard worth coring; arid yard cannot reach $5, a humid one would revive it"),
 t("M2", "Blinded closed soil columns with traced cations, microbe on and off", "microbial", "carbon gain from silicate, not from existing carbonate",
   "4.8 t/ha/y", "0.9 t/ha/y", "0.8-1.5 t/ha in 63 days", "S/D", "at least 2 t/ha a season traced to silicate", "below 0.9", "closed columns; all carbon and cation pools; isotopes", "column", 12, 400, "A (N)", "stage A in microbial.py",
   "a laboratory; inoculant supply", "3.7", "16 or more", .5, .4, 10, "A", "gate: M1"),
 t("M3", "Split-field strips, eight fields, two seasons", "microbial", "as M2, in the field and to 1 m depth", "4.8 t/ha/y", "0.9 t/ha/y", "7.5 upper limit", "S/D", "at least 2 t/ha/y from silicate", "below 0.9", "cores to 1 m, isotopes, lysimeters", "plot", 24, 746, "A (N)", "stage B in microbial.py",
   "farmers; inoculant supply", "3.7", "16 or more", .5, .15, 10, "A", "gates: M1, M2"),
 t("B1", "Map soda lakes by distance to sea, alkalinity and arsenic", "hybrids, soda brine", "a low-arsenic brine near the sea", "not reachable: 8.3 best", "low arsenic", "34 with arsenic treatment", "D on A",
   "a lake whose cost is at or below $10 with a published fee", "none", "public water chemistry", "desk, public data", 0, 0, "A", "done; nothing remains", "nobody", "34", "9.7-11.8", 0, 1, .065, "N: Magadi inflow", "RUN, verdict KILL (set aside): Magadi $30 ($49 treated), 440 km inland (../evidence/soda_lakes)"),
 t("L3", "Outdoor boxes: fresh lime in 5 cm lifts left alone or turned, and slurry tanks", "inplace; challenge pools", "uptake per m2 and crusting in real weather", "75 t/ha/y net", "about 32 t/ha/y at favorable costs [D]", "47 central, 98 favorable at 4 passes, 5 cm", "D",
   "at least 75 t/ha/y pace", "below 40", "24 boxes of 1 m2 weighed and cored; inorganic carbon", "bench, outdoors", 8, 35, "A", "boxes $6k, assays $12k, labor $17k", "fresh lime from a plant; an outdoor yard", "7.3", "14 (at 42 t/ha/y)", .45, .35, 1, "A", "added here as a gate before L4; lowered for arid sites"),
 t("L4", "Fresh-lime plots: 24 plots in six blocks, 12 months", "inplace", "net gain over the dumped pile", "75 t/ha/y", "about 32 t/ha/y at favorable costs [D]", "42 central, 95 favorable", "D", "at least 75", "below 55 (inplace)", "cores at 0, 3, 6, 12 months; flux chambers; dust; runoff", "plot", 15, 225, "A", "inplace: $150-300k", "plant owner; permit for open spreading", "7.3", "about 11 at 55", .35, .15, .6, "A", "gates: L1, L2, L3; lowered for arid sites"),
 t("S2", "Paired tilled and untilled plots in a mandatory slag-ageing yard", "korea; minerals; evidence/slag", "natural and tilled uptake against time in ordinary air", "not reachable: 40 favorable, 24 best-defensible [N]", "15 t/ha/y additional [N]", "9-107 kg/t over unknown times", "S",
   "15 t/ha/y additional", "below 15", "thermogravimetry, isotopes, flux", "plot", 12, 55, "A", "small plots, 200 assays", "a steelmaker's agreement", "24-40", "24-40", .1, 1, .5, "N: 0.1-1.2", "also gives a baseline for S1; korea note: 1-3 months is too short"),
 t("S3", "Slag uptake in 420 ppm air: thin layers and 1 m columns", "minerals; evidence/slag", "uptake-time curve that nobody has published", "not reachable", "see S2", "none for plain air", "S (gap)", "60 kg/t in a year", "below 20 kg/t", "inorganic carbon over 12 months", "column", 12, 30, "A", "150 assays and labor", "slag samples; laboratory", "24-40", "24-40", .1, 1, .5, "N", ""),
 t("H1", "Recirculated leachate column, 3 m, 8 weeks", "minerals/leachate", "leachate stays lime-saturated", "20 mmol/L out", "10 mmol/L", "1-5 field, 18-27 in some old slag", "S", "20 mmol/L throughout", "below 10", "calcium, alkalinity, vanadium", "column", 3, 15, "A", "one column, 60 assays, labor", "aged slag; laboratory", "7.3", "13.4 (weaker water)", .4, 1, .1, "N: 0.1-0.4 at far above $5", ""),
 t("D1", "Core an existing brucite tailings facility and count carbonate per lift", "minerals/deposition", "carbonate gained per lift against lift thickness", "4.6 kg/m2/y extra", "not computed", "0.7 extra modeled", "D", "4.6", "below 2", "inorganic carbon, brucite, bulk density", "site core", 6, 50, "A", "deeper drilling than L2", "a mine's agreement", "8.7 (5% brucite, assumed mine)", "above 100", .2, .5, .1, "N", "no mine with 5% brucite known"),
 t("D2", "Nine deposition plots of 50 x 50 m, 12 months", "minerals/deposition", "as D1", "4.6 kg/m2/y extra", "not computed", "as D1", "D", "4.6", "below 2", "as D1 plus flux and crew hours", "plot", 14, 400, "A", "crew, pipes, 1,000 assays", "a working mine", "8.7", "above 100", .3, .1, .1, "N", "gate: D1"),
 t("D3", "Tailings tilled 0, 1, 4, 12 times a year", "minerals; inplace; evidence/tailings", "gain per pass at low frequency", "not reachable: 41 best-defensible (reconciled), 51 in-place favorable", "15 t/ha per pass at farm rates", "about 2x from daily churning", "S (company)", "15 t/ha per pass", "below 5", "flux, inorganic carbon", "plot", 14, 200, "A", "as L4", "a site; asbestos controls", "41", "51", .05, 1, .1, "N", "routes disagree on the model"),
 t("E2", "One year of flow and titrated alkalinity at the sites E1 finds", "waters", "tonnes of alkalinity truly available and where the acid goes", "61-180 kt CO2/y", "24 kt/y", "none", "-", "180 kt/y", "below 24", "monthly titration, acid purchase records", "site", 14, 150, "A", "ten sites, 12 visits", "site owners", "11", "5", .5, .1, 1, "A", "gate: E1 (hold); Rosignano alone cannot reach $5"),
 t("W1", "Dissolution of real quarry fines in river water, then paired stations", "waters, river limestone", "share dissolved before settling", "about 90% and free fines", "not computed", "none", "-", "90%", "below 50%", "calcium and alkalinity flux", "bench then site", 4, 25, "A", "columns, 120 assays", "river permit for the second stage", "10", "67", .1, 1, 1, "A", "fines assumed free"),
 t("A1", "Thin spreading of fresh oil-shale or lignite ash against normal placement", "inplace; evidence/ash", "uptake per ha without daily mixing", "not reachable: 18 favorable", "as favorable stack", "96.5% of free lime with daily mixing; far less unmixed", "S", "100% above placement", "below 30%", "inorganic carbon", "plot", 9, 80, "A", "small L4", "a power plant", "18", "135", .05, 1, .02, "N", ""),
 t("O1", "Deep export of an iron bloom against a control, repeated", "iron", "share of added carbon passing 1,000 m", "35% of bloom carbon", "not computed", "about 3%; about half once", "S/D", "35%", "below 22%", "ships, traps, floats", "ocean", 60, 160000, "S (N): ExOIS plan", "$160M over five years", "international permits", "2.35 (stacked)", "310", .5, 1, 100, "A", "class B at best"),
 t("O2", "Carbon-to-phosphorus ratio of matter exported after phosphate addition", "iron/macronutrient", "exported C:P after phosphate addition", "above about 333 with every other factor at best [D on N]", "not computed", "177 in one budget (text about 220); up to 355 unverified", "S/U", "above 333", "below 333", "traps in enclosures", "ocean enclosure", 12, 1500, "A", "enclosure campaign", "ship; permits", "8.4 (stacked)", "4.7 at C:P 355", .02, 1, 100, "A", "class B; phosphate itself lowers C:P"),
 t("C1", "Humidity-swing chain: chamber, 1-5% CO2 sink column, ageing, 1 t/y rig", "enrich/plant, sorbent, sink; cycle", "gas yield, life, sink capacity", "not reachable: 17 with free sorbent", "stacked advances only", "35 best, 191 central", "D", "plant-note marks", "plant-note marks", "four stages", "bench to pilot", 27, 480, "A (N)", "40+60+80+300", "laboratory; site", "35", "17", 0, 1, 1, "A", "cannot reach $5"),
 t("C2", "Contactor sheets in wind; soda liquor through a lime lagoon", "levers contactor, regeneration", "flutter; conversion and permeability", "not reachable: 7.3 with every lever, including these two [N]", "already below on that stack", "none", "-", "no contact at 10 m/s; 90% in 8 h", "either fails", "wind rig; jar and 1 m column", "bench", 4, 35, "A", "two rigs", "laboratory", "39", "7.3 only with all other levers too", .1, .5, 1, "A", "cannot reach $5, but can matter at the $10 line; gate: unused lime (L1)"),
 t("C3", "Graft E ten-minute rejection test (airlab/bench)", "earlier cyclic sorbent work", "capacity, water, rate of one graft", "not reachable: 5.37 for reversible separation and part of compression [N]", "not reachable", "never made or measured", "D", "bench note", "bench note", "gas flow and weighing", "bench", 6, 30, "A", "synthesis and rig time", "laboratory; chemistry review", "639", "639", 0, 1, 1, "A", "bound is for 15 MPa CO2 on purchased power and heat to 120 C; other uses not costed; the test claims no cost result and keeps its scientific value"),
 t("C4", "Carbonic anhydrase or microbes on alkaline tailings", "catalytic; hybrids concept 30", "extra uptake over the same bed untreated", "not reachable: 8.8 best", "not computed", "two field tests reported and discounted [N]", "S", "twice the control", "no gain", "treated and untreated trays", "bench", 6, 30, "A", "as S3", "tailings; laboratory", "8.8", "288", .1, 1, .5, "N", "catalytic note checked; 8.8 needs a $3 fee, available only near 0.5 Mt/y"),
]
FLOOR_K, FLOOR_M = 10, 2
def score(r, p=1, reach=1, cost=1, power=1, gate=True):
    c = max(FLOOR_K, r["cost_kusd"]) * 1e3 * cost; m = max(FLOOR_M, r["months"])
    return min(1, r["p"] * p) * (r["gate"] if gate else 1) * (r["reach_mt_y"] * reach) ** power * 1e6 / (c * m)
def order(**k): return [r["id"] for r in sorted(T, key=lambda r: -score(r, **k))]

def ranking():
    o = order(); print("RANK  id  score (t/y per $-month)")
    for i, x in enumerate(o, 1):
        r = next(r for r in T if r["id"] == x); r["score"] = f"{score(r):.3g}"; r["rank"] = i
        print(f"{i:4d}  {x}  {score(r):9.3g}  p {r['p']} gate {r['gate']} reach {r['reach_mt_y']} cost {r['cost_kusd']}k months {r['months']}")
    print("square root of reach:", order(power=.5)[:8]); print("no gates:            ", order(gate=False)[:8])
    rnd = random.Random(1); top = {r["id"]: 0 for r in T}; N = 20000
    f = lambda k: k ** rnd.uniform(-1, 1)
    for _ in range(N):
        s = sorted(((score(r, f(2), f(3), f(2)), r["id"]) for r in T), reverse=True)
        for _, i in s[:5]: top[i] += 1
    print("share of draws in the top five (p x/2, reach x/3, cost x/2):", {k: round(v / N, 2) for k, v in sorted(top.items(), key=lambda x: -x[1])[:9]})
    with open(os.path.join(HERE, "tests.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, ["rank"] + KEYS + ["score"], lineterminator="\n"); w.writeheader()
        w.writerows(sorted(T, key=lambda r: r["rank"]))

def show(k, v, u=""): print(f"  {k}: {v if isinstance(v, str) else format(v, '.4g')} {u}")
def m1():
    print("M1 microbes: published change in calcium carbonate equivalent 0.57 +/- 0.17 (23 points, 8 fields) and 0.15 +/- 0.10 % (24 points, 6 fields) [S]")
    soil = 1.33 * .305 * 1e4; k = soil * .01 * .12 * 44.01 / 12.011        # t CO2/ha per 1 % CCE
    show("t CO2/ha per 1% carbonate equivalent", k); d = .57 - .15; show("contrast", d * k, "t CO2/ha")
    for rho in (0, .3, .6):
        a = .17 * math.sqrt(1 + (23 / 8 - 1) * rho); b = .10 * math.sqrt(1 + (24 / 6 - 1) * rho); se = math.hypot(a, b)
        show(f"within-field correlation {rho}: t; SE; one-sided 90% lower bound (12 df, t=1.356)", f"{d/se:.2f}; {se*k:.1f}; {(d-1.356*se)*k:.1f} t/ha")
        if rho == .3: sdf = math.sqrt((a * a * 8 + b * b * 6) / 2)
    show("two-sided 5% critical t with 12 df", 2.179)
    show("field-to-field SD at correlation 0.3", sdf * k, "t/ha")
    for g in (4.8, 2.0): show(f"fields per arm to detect {g} t/ha (80% power, 5%)", math.ceil(2 * (1.96 + .84) ** 2 * (sdf * k / g) ** 2))
    show("uptake for $10 and $20, best inputs of the microbial note: ((13.4/x)+1.8 or 2.5)*1.1/0.95", f"{13.4/(10*.95/1.1-1.8):.1f}; {13.4/(20*.95/1.1-2.5):.1f}", "t/ha/y")
def tcdf(x, df=12, n=2000):                                          # Student t, Simpson integration
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    f = lambda u: c * (1 + u * u / df) ** (-(df + 1) / 2); h = x / n
    return .5 + h / 3 * sum((1 if k in (0, n) else 4 if k % 2 else 2) * f(k * h) for k in range(n + 1))
def m1_rule():
    se = 4.5; h = 1.356 * se             # field-level standard error at within-field correlation 0.3 [D on A]
    print("M1 decision rule: stop U90<4.8 (wins a tie); else go L90>=2.0; else hold (baseline-carbonate stop not included)")
    for true in (0, 2, 4.8, 7.5):        # shifted t with 12 df, standard error held fixed [A]
        stop = tcdf((4.8 - h - true) / se); go = 1 - tcdf((max(2.0, 4.8 - 2 * h) + h - true) / se)
        show(f"true gain {true}: go, stop, hold; old rule (stop if L90<=0) stops", f"{go:.2f}, {stop:.2f}, {1-go-stop:.2f}; {tcdf((h-true)/se):.2f}")
    # quoted in README.md: ../microbial/reanalysis/README.md, power figures (go %, stop %) at true gain 0, 2, 4.8, 7.5
    show("reanalysis-note figures used (go, stop; hold is the rest)", "4/40, 10/25, 25/10, 46/3 %; the shifted-t check above is within 1 point")
    show("if the field-level estimate equals the published 7.5: L90, U90", f"{7.49-h:.1f}, {7.49+h:.1f}", "t/ha (hold)")
def l2():
    print("L2 old yard: hole-to-hole CV 0.8 [A, from Consett], 8 holes")
    r = 1.895 * .8 / math.sqrt(8); show("one-sided 95% half-width as a share of the mean (t=1.895, 7 df)", r)
    show("largest observed pile average that still excludes 23%", 23 / (1 + r), "%")
    show("smallest observed average that proves more than 23%", 23 / (1 - r), "%")
    cap = .75 * 13.5 * .8 * 44; show("capacity", cap, "g CO2/kg dry"); show("1% conversion", cap * .01 / 44 * 12, "g C/kg")
    show("carbon in a 50 mg sample at 1% conversion", cap * .01 / 44 * 12 * 50, "ug C")
    show("budget $k: rig 4.8, assays 7.9, travel, safety, contingency 5.5, labor 6", 2 * 1.8 + 1.2 + 110 * .03 + 40 * .06 + 10 * .11 + 110 * .01 + 5.5 + 6)
def s1():
    print("S1 slag in seawater: 0.85 mol CO2 per eq [N]")
    e = lambda kg: kg / 44.01 / .85
    show("eq/kg for haul $1.31/t to cost $5; $20; and at 0.4 t/t", f"{e(1.31/5*1000):.1f}; {e(1.31/20*1000):.2f}; {e(400):.1f}")
    for x in (e(1.31 / 20 * 1000), e(1.31 / 5 * 1000), e(400)): show("alkalinity rise at 45 mg/kg", x * 45, "ueq/kg")
    show("95% half-width with 4 bottles and bottle CV 20% [A] (t=3.182)", 3.182 * .2 / 2, "of the mean")
    show("observed mean needed to prove more than 7.0 eq/kg (one-sided, t=2.353)", 7.0 / (1 - 2.353 * .1), "eq/kg")
    show("observed mean that proves less than 1.75", 1.75 / (1 + 2.353 * .1), "eq/kg")
    show("budget $k: 168 titrations 5.0, metals 2.8, solids 2.0, bottles 2.2, labor 6.0", 18.0)
def e1():
    print("E1 effluent: low-case fixed cost $0.29M/y [N, A]")
    fee = lambda q: 1.13 * (7.5 if q < 20 else 7 if q < 30 else 6.33 if q < 50 else 4)     # Puro steps [N]
    q = 5
    while 290 / q + fee(q) > 20: q += 1
    show("kt/y for $20 with Puro's fee", q)
    for x in (q, 61, 180): show(f"{x} kt CO2/y as sulfate", x * 26.8 * 48.03 / 1000, "kt/y")
def l1():
    print("L1 lime: rule of three"); show("30 plants, none with idle lime: 95% upper bound on the share", 1 - .05 ** (1 / 30))
# Update after ../replication/reconcile_lime (thin lime 14.5 / 12.7 humid, 19.9 / 17.5 arid at best). tests.csv rows are left
# as they were (../roadmap reads them); this writes after_reconciliation.csv. Tier 1: a pass can still leave $10 or less.
MICRO = "rebuilt best case about 17 (13.8-30), effect and silicate source unproven (../replication/microbial)"
BELOW = {"L1": "thin lime 12.7-14.5 humid, 17.5-19.9 arid; slurry pools about 13-35; tilled old yards 21.5 humid, 25.6 dry; waste-lime stack with every lever 19.6 unlined, 32 lined; 53.8 with supported levers only (../replication/reconcile_lowest)",
         "C2": "waste-lime stack with every lever 19.6 unlined, 32 lined; 53.8 with supported levers only (../replication/reconcile_lowest)",
         "C4": "tailings rebuilt: enzyme or microbes 33 at best, paper only; 8.8 withdrawn (../replication/tailings)",
         "D1": "tailings rebuilt: thinner lifts 33 (26-66) best, 350 central; 8.7 withdrawn (../replication/tailings)",
         "D2": "as D1: 33 best, 350 central",
         "O1": "ocean rebuilt: iron best defensible 16, central 161, class B for the counted share; 2.35 is a paper case (../replication/ocean)",
         "O2": "ocean rebuilt: phosphate best 34, central 107; a pass at 333 still leaves about 18; 4.71 is a paper case (../replication/ocean)",
         "L3": "slurry pools rebuilt at about 13 or more (../pools); thin lime stays above 10", "H1": "rebuilt: best 13-17, central about 232 (../replication/leachate); a column needs 20 mmol/L and at least 40 meq/L hydroxide",
         "W1": "rebuilt: best 25-43 (12 with every share at its limit), central about 470-810 (../replication/riverfines)", "M1": MICRO + "; about 12 at the 2.0 go mark; still worth running at zero cost, it can close the case", "M2": MICRO, "M3": MICRO, "L2": "thin lime stays above $10", "L4": "thin lime stays above $10", "S2": "24-40", "S3": "24-40", "A1": "ash rebuilt: best about 36 (28-67), central about 370, hypothetical (../replication/ash)", "D3": "tailings rebuilt: tilling 44 best, 420 central (../replication/tailings)",
         "C1": "17 with free sorbent", "C3": "bound of 5.37 before equipment; modeled plants 639 and up", "S1": "retired: shore slag about 33 at best (slag reconciliation), cooling water 39 best, 168 central", "B1": "run: set aside"}
NEW = {"E1": dict(p=.1, reach_mt_y=.3),    # [A] 10 per tonne needs a site about twice the largest documented stream (../replication/effluent)
       "L1": dict(p=.05)}                   # [A] small: nothing on lime now reaches $10 (pools and the 7.3 stack withdrawn)
LEAVES = {"E1": "best about 10 at 100,000 t/y, 5 only at about 281,000 with a registry fee; no documented stream above 50,000; the one works found 27-87",
          "E2": "as E1: best about 10 at 100,000 t/y, 5 only at about 281,000",
}
def after():
    rows = [dict(r, **NEW.get(r["id"], {})) for r in T]
    rows.sort(key=lambda r: (r["id"] in BELOW, -score(r)))
    print("AFTER RECONCILIATION top five:", [r["id"] for r in rows[:5]], [f"{score(r):.3g}" for r in rows[:5]])
    with open(os.path.join(HERE, "after_reconciliation.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow("rank_after id tier p_after reach_after score_after rank_in_tests_csv pass_leaves_usd_per_net_t".split())
        for n, r in enumerate(rows, 1):
            i = r["id"]; w.writerow([n, i, 2 if i in BELOW else 1, r["p"], r["reach_mt_y"], f"{score(r):.3g}", next(t["rank"] for t in T if t["id"] == i), BELOW.get(i) or LEAVES.get(i, "see tests.csv")])
if __name__ == "__main__":
    ranking(); after(); m1(); m1_rule(); l1(); e1(); s1(); l2()
