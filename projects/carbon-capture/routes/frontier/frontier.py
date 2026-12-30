#!/usr/bin/env python3
"""Least-cost supply of durable CO2 removal, and what each relaxed rule would admit.

Reads routes.csv (built by hand from the notes) and ../levers/waterfall.csv.
Writes supply.csv, rules.csv and ledger.csv. Standard library, no network.
No new cost model: rule cases re-add or drop lines that the notes already print.
Run: python3 -B frontier.py
"""
import csv, math, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
ROUTES = HERE.parent
rows = list(csv.DictReader(open(HERE / "routes.csv", newline="")))
THRESH = [5, 10, 20, 50, 100, 200, 500]
SCALES = [1, 10, 100, 1000, 10000]
BASES = ["documented-worst", "central", "best-defensible"]
COL = dict(zip(BASES, ["worst", "central", "best"]))
SETS = {"A": {"A"}, "A+B": {"A", "B"}}


def num(x):
    """A finite cost, or None for 'none', 'over ...' and blanks (all mean: not available)."""
    try:
        return float(x)
    except ValueError:
        return None


def cost(r, basis):
    v = r[COL[basis]]
    if v == "gm":                      # only a range is given: geometric midpoint of its two ends
        ends = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", r["central_src"])[0]]
        return math.sqrt(ends[0] * ends[1])
    return num(v)


def scale(r, basis):
    return num(r["scale_best_mt" if basis == "best-defensible" else "scale_central_mt"])


def offers(basis, classes, labels):
    """(cost, scale, group, id) for each countable route."""
    out = []
    for r in rows:
        if r["counted"] != "yes" or r["durability"] not in classes:
            continue
        if labels == "no assumed scales" and r["scale_evidence"] == "assumed":
            continue
        if labels == "documented scales only" and not r["scale_evidence"].startswith("documented"):
            continue
        c, s = cost(r, basis), scale(r, basis)
        if c is not None and s:
            out.append((c, s, r["resource_group"], r["id"]))
    return sorted(out)


def available(off, price):
    """Largest single route per resource group, so one resource is never counted twice."""
    g = {}
    for c, s, grp, i in off:
        if c <= price and s > g.get(grp, (0, ""))[0]:
            g[grp] = (s, i)
    return sum(v[0] for v in g.values()), " ".join(sorted(v[1] for v in g.values()))


# ------------------------------------------------ check that quoted ledger rows hold the quoted numbers
bad = checked = 0
for r in rows:
    for k in ("worst", "central", "best"):
        v = num(r[k])
        m = re.match(r"([\w/]+)#(\d+)", r[k + "_src"])
        if v is None or not m or "plus about 8" in r[k + "_src"]:   # A28 best is a sum, not a quoted value
            continue
        led = list(csv.DictReader(open(ROUTES / m[1] / "ledger.csv", newline="")))[int(m[2]) - 1]
        text = led["net_cost_usd_per_net_t"] + " " + led["lowest_credible_usd_per_net_t"]
        vals = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]
        checked += 1
        if not any(abs(x - v) <= 0.06 * max(1, v) for x in vals):
            bad += 1
            print("CHECK", r["id"], k, v, r[k + "_src"], text)
print(f"{checked} costs compared with the quoted ledger rows, {bad} differ by more than 6 %")

# ------------------------------------------------ part 1
sup = []
for labels in ("all labels", "no assumed scales", "documented scales only"):
    for cl, cs in SETS.items():
        for b in BASES:
            off = offers(b, cs, labels)
            for p in THRESH:
                q, ids = available(off, p)
                sup.append(["supply at or below price", labels, cl, b, p, round(q, 3), ids])
            for q0 in SCALES:
                hit = next((c for c, *_ in off if available(off, c)[0] >= q0), None)
                q, ids = available(off, hit) if hit else (available(off, 1e9)[0], "")
                sup.append(["least cost for scale", labels, cl, b, q0, round(hit, 1) if hit else "not shown", ids or f"notes support {q:.0f} Mt/y at most"])
with open(HERE / "supply.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["question", "scale_labels_counted", "durability", "cost_basis", "price_usd_or_scale_mt", "answer_mt_or_usd", "routes_counted"])
    w.writerows(sup)
for labels in ("all labels", "no assumed scales", "documented scales only"):
    for cl in SETS:
        print(f"\n{labels}, class {cl}")
        for b in BASES:
            s = [x for x in sup if x[1:4] == [labels, cl, b]]
            print(f"  {b:17s} Mt/y at", " ".join(f"${x[4]}:{x[5]:g}" for x in s if x[0][0] == "s"),
                  "| $ for Mt", " ".join(f"{x[4]}:{x[5]}" for x in s if x[0][0] == "l"))

# ------------------------------------------------ part 2, arithmetic on printed lines
EMIT = 0.40 * 1.13        # evidence/verification: EUR 0.1-0.4/t whole MRV, largest EU installations; mrv rate
print("\nRULE (d): monitoring priced at zero, and at the large-emitter figure $%.2f" % EMIT)
D = {  # name: (as judged, without monitoring, multiplier on an added $/t, Mt/y)
 # placing 1.89, staff 0.14, site costs 1.05, capital 0.07, closure 0.18 at 10 % overhead: inplace.lift favorable, 25,000 ha,
 # one pass a year, cores and registry fee removed (site costs are not monitoring and stay)
 "A01 thin lime, 25,000 ha": (5.1, (1.89 + .14 + 1.05 + .07 + .18) * 1.1, 1, 1.4),
 # challenge/lines.csv evidence cases, haul charged: cost, then cost less the MRV line with overhead
 "A05 slag outfall, favorable (100 % of fine slag)": (31.5, 31.54 - 4.17 * 1.1 / .902, 1.1 / .902, .89),
 "A06 slag shore, favorable (50 %)": (11.8, 11.77 - 3.21 * 1.1 / .95, 1.1 / .95, 1),
 "A06 slag shore, central (15 %)": (34.4, 34.39 - 3.21 * 1.1 / .95, 1.1 / .95, 1),
 # minerals/deposition: 4.0 before monitoring at 5 % brucite, 5.7 at Mount Keith
 "A10 thinner lifts, hypothetical 5 % brucite mine": (8.7, 4.0, 1, .071),
 "A10 thinner lifts, Mount Keith": (11.6, 5.7, 1, .055),
 # waters low case: 11.5 % of $1.0M plus $50k labor, 10 % overhead, 48 kt/y, net 0.95
 "A18 effluent, 48 kt/y": (11, (1e6 * .115 + 5e4) * 1.1 / 48e3 / .95, 1.1 / .95, .048),
 # the same fixed costs at the one real site, evidence/effluents
 "A18 effluent, Rosignano, 26 kt/y": (17, (1e6 * .115 + 5e4) * 1.1 / 26e3 / .95, 1.1 / .95, .026),
 "A08 leachate, best corner": (7.9, 4.9 + .5, 1, None),
 # coverage: seed $5/ha [U], 1.5 t/ha
 "A26 seeded microbes, top of column test": (8, 5 / 1.5, 1, None),
}
dd = {}
for k, (a, z, m, q) in D.items():
    dd[k] = (z, z + EMIT * m)
    print(f"  {k:50s} {a:5.1f} -> {z:5.2f} at zero, {z + EMIT * m:5.2f} at large-emitter price; Mt/y {q}")

print("\nRULES (e) and (i): engineered stacks with the lines roadmap adds, best values")
W = {(r["family"], r["case_or_step"]): r for r in csv.DictReader(open(ROUTES / "levers" / "waterfall.csv", newline="")) if r["kind"] == "total"}
T = {(r["kind"], r["stack"]): float(r["best"]) for r in csv.DictReader(open(ROUTES / "roadmap" / "targets.csv", newline=""))
     if r["target_usd"] == "100" and r["kind"] in ("total", "capture_only")}
E = {}
for (kind, fam), a in sorted(T.items()):
    if kind != "total":
        continue
    t5, t7, t12 = (float(W[fam, "best"][f"net_usd_per_t_{q}pct"]) for q in ("5", "7.5", "12.5"))
    idc = (t12 - t5) * (1.0556 ** 1.5 - 1)            # roadmap.py: interest during a three-year build, at 7.5 %
    at = lambda q: a - (7.5 - q) / 2.5 * (t7 - t5) - idc * (1 - q / 7.5)
    E[fam[:3]] = (a, at(5), at(3), T["capture_only", fam])
    print(f"  {fam[:55]:55s} 7.5 %: {a:6.1f}  5 %: {at(5):6.1f}  3 %: {at(3):6.1f}  capture step only: {E[fam[:3]][3]:6.1f}")
# transcribed, not derived here: inplace.py run in a scratch copy with only its capital charge changed
print("  A01 thin lime, 25,000 ha: 5.12 at 7.5 %, 5.10 at 5 %, 5.08 at 3 % (inplace.py with CRF changed in a scratch copy)")
print(f"\nRULE (h) gross: A01 {5.12 * 70.79 / 70.96:.2f} (without process emissions; {5.12 * .9719:.2f} if baseline uptake is counted too); A06 {11.8 * .95:.1f}; waste-lime machine {51.3 * .921:.1f}")
print(f"RULE (c) credit needed for $5: basalt central {186.5 - 5:.0f}, best single trial {78.3 - 5:.0f}; at 0.3 t CO2/t that is ${.3 * 181.5:.0f} and ${.3 * 73.3:.0f} per t of rock")
sludge = 54 * 32000 / 10000
print(f"RULE (c) softening sludge: avoided disposal ${sludge:.0f}/t CO2 against cost 79")
reg = [2.1e3 / 30, 1.2e3 / 30]
print(f"RULE (b) regrowth within $5 after left-out costs: {reg[1]:.0f}-{reg[0]:.0f} Mt/y, 30-year average")

RH = ["rule", "relaxation", "routes_at_or_below_5", "usd_per_t", "scale_mt_per_yr", "scale_or_cost_evidence", "cost_basis", "still_durable_removal_from_ambient_air", "more_than_one_relaxation_needed", "what_is_given_up", "source"]
fd = lambda k: f"{dd[k][0]:.1f} at zero; {dd[k][1]:.1f} at $0.45"
RU = [
["a", "accept class B (100-1,000 years)", "none", "lowest: 11.5 waste-wood burial; 25 phosphate; 78 iron", "0", "engineering estimate; models", "best-defensible", "from air yes; stored for centuries, not millennia", "yes: only stacked sets approach it (iron 3.5-5.7 with a fee; phosphate 4.7)", "permanence beyond 1,000 years", "routes.csv B01-B05; iron README; biochar (class B, 100 central, 23 best)"],
["b", "accept class C (under 100 years)", "natural forest regrowth", "5 or less in a model; 10.7-11.8 at the one costed project", f"{reg[1]:.0f}-{reg[0]:.0f} (30-year average of 1.2-2.1 Gt; 2.6 Gt before left-out costs)", "published model, after buffer, leakage and transaction cost", "model supply curve", "from air yes; not durable", "no for the model result", "storage lasts decades; renewal makes a $5 tonne $5.01-170 or worthless; replacing it with a $100 permanent tonne in year 30 makes it 16-53", "bio README; bio/supply.csv; bio/permanence.csv"],
["c", "let a paid co-benefit carry cost: acid no longer bought", "alkaline effluent", "below zero if the spared acid is worth about 132: 17-69 less 132", "0.019-0.026 at one named site (Rosignano, Italy)", "tonnage inferred from permit acid use; the 132 is the waters note's acid value, not a price at this site", "best and central", "yes if the change would not happen anyway", "no, but a change that pays for itself is hard to call additional", "additionality; the net factor falls to 0.41 if the acid is a by-product needing limestone", "evidence/effluents; waters README candidate 1 and later findings"],
["c", "same: avoided disposal", "lime-softening sludge to a river", f"below zero: 79 less about {sludge:.0f}", "0.010", "one city, search excerpt; AI calculation", "single value", "doubtful: hard rivers are near calcite saturation", "no", "a waste-disposal saving is counted as climate cost", "challenge#11 and challenge README 10-12"],
["c", "same: farm value of silicate or lime", "none shown", f"needs a credit of about {.3*73.3:.0f}-{.3*181.5:.0f} per tonne of basalt", "0", "no note documents the farm value", "best and central", "yes", "not known", "farm benefit is not a climate cost", "routes.csv A25; minerals README"],
["c", "same: crop or timber revenue", "soil carbon; harvested forest", "-45 to 5", "about 530 (forest with wood sales, 30-year average)", "published models", "model", "from air yes; not durable", "yes: also class C", "wood or crops pay; practices that pay happen anyway", "claims README item 5; bio/supply.csv last column"],
["d", "price monitoring at zero or at the large-emitter figure", "thin-spread carbide lime, 25,000 ha (no site; humid-climate paper case: in an arid climate about 6 even with free monitoring)", fd("A01 thin lime, 25,000 ha"), "1.4", "assumed area; unused lime unknown (0 to over 20 Mt/y)", "favorable stack", "claimed, not shown", "no, but every other input must be favorable", "the evidence that removal took place; open ground lacks the meter that makes emitter reporting cheap", "inplace.py"],
["d", "same", "none for slag: tidal shore or cooling water on the evidence cases", f"shore {dd['A06 slag shore, favorable (50 %)'][0]:.0f} favorable, {dd['A06 slag shore, central (15 %)'][0]:.0f} central; outfall {dd['A05 slag outfall, favorable (100 % of fine slag)'][0]:.0f} favorable", "0", "reaction shares are judgments", "haul charged", "claimed, not shown", "yes: also a free haul and an unsupported reaction share", "same", "challenge/lines.csv"],
["d", "same", "thinner tailings lifts at a 5 % brucite mine; alkaline effluent at 48 kt/y (the real site fails at about 7); seeded microbes", " / ".join(fd(k) for k in ("A10 thinner lifts, hypothetical 5 % brucite mine", "A18 effluent, 48 kt/y", "A26 seeded microbes, top of column test")), "0.07; 0.05; not stated", "hypothetical sites", "favorable stack", "claimed, not shown", "no, but no site is known", "same", "minerals/deposition README; waters.py; evidence/effluents; coverage README"],
["e", "capital charge 5 % or 3 %", "none", "5.10 / 5.08 thin lime (humid-climate paper case); %.0f / %.0f humidity swing; %.0f / %.0f amine" % (E["(c)"][1], E["(c)"][2], E["(b)"][1], E["(b)"][2]), "0", "AI calculation", "best-defensible", "yes", "yes", "cheap public money; little capital sits in the cheapest routes", "roadmap/targets.csv and roadmap.py (interest line); levers/waterfall.csv; inplace.py"],
["f", "count biogenic CO2 from a point source", "none", "18.3-20.4 floor with a durable registry; 65 typical", "0 (about 100 at any price)", "composite floor; published cost studies", "best and central", "stored durably, but caught at a stack; valid only if farm emissions are charged to the fuel", "yes: also rule i", "the air-capture claim", "biogenic README and later findings"],
["g", "count avoided emissions", "waste lime replacing limestone in cement", "0 or less (company reports a saving)", "5.7-8.5 (illustrative)", "unused slag unknown: 0 to over 20 Mt/y", "company claim, not rechecked", "no: avoided emission, not removal", "no", "atmospheric CO2 does not fall; the tonne is not a removal", "evidence/wastelime fact 1; evidence/carbide_sites price section"],
["g", "same", "logging damage avoided", "3.1-5.3 (Cambodia)", "not stated at 5; 441 judged at 10", "judged share", "published payments adjusted", "no, and not durable", "yes: also class C", "same", "coverage README"],
["h", "gross instead of net tonnes", "none (thin lime passes only if baseline uptake is also counted)", f"{5.12*70.79/70.96:.2f} thin lime (humid-climate paper case) without process emissions; {5.12*.9719:.2f} with baseline counted too", "0", "favorable stack", "best-defensible", "overstated", "yes", "emissions of the process itself", "inplace.py"],
["i", "stop at the capture step", "none", "; ".join(f"{k} {v[3]:.0f}" for k, v in E.items()), "0", "AI calculation", "best-defensible", "no: nothing is stored", "yes: only with rule f, since fermentation CO2 is already separate (13.9 once dried and compressed)", "storage, transport and proof", "roadmap/targets.csv (capture_only); biogenic README; AIR.md (capture-gate energy alone 5.4-5.9 with free hardware)"],
]
with open(HERE / "rules.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(RH); w.writerows(RU)

LH = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
with open(HERE / "ledger.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(LH)
    for r in rows:
        c = cost(r, "central")
        w.writerow(["frontier " + r["id"], r["route"], "synthesis of notes; scale " + r["scale_evidence"], "mixed, as in the notes", "", "", round(c, 1) if c else "", r["best"], r["durability"],
                    r["scale_central_mt"], "as in the source row", r["missing_or_caveat"], r["cost_setting_line"], r["central_src"], "D on A" ])

# ------------------------------------------------ restated frontier after the line-by-line reconciliations
# Machine, thin-lime and shore-slag rows are replaced from the five quote.csv files. Everything else is as in routes.csv.
REC = ROUTES / "replication"
q = lambda n: list(csv.DictReader(open(REC / f"reconcile_{n}" / "quote.csv", newline="")))
CASE = dict(zip(BASES, ["documented", "central", "best"]))
mach = lambda n, col: {r["case"]: float(r[col]) for r in q(n) if r["item"] == "RECONCILED all-in, class A"}
low = lambda name: {r["case"]: float(r["ruled_all_in"]) for r in q("lowest") if r["machine"] == name and r["ruled_all_in"]}
lime = {{"favorable": "best"}.get(r["case"], r["case"]): r for r in q("lime") if r["climate"] == "humid" and r["area_ha"] == "25000"}
slag = {r["case"]: num(r["usd_per_net_t"]) for r in q("slag")}     # undiscounted; None means no net removal shown
chk = lambda n, f="check.csv": list(csv.reader(open(REC / n / f, newline="")))
eff = {r[0]: num(r[1]) for r in chk("effluent")}
lea = {(r[0], r[1]): num(r[2]) for r in chk("leachate")}
riv = {r[0]: num(r[1]) for r in chk("riverfines")}
rock = {r[0]: r[1] for r in chk("croprock", "checked.csv")}
tail = {r[0]: (num(r[1]), float(r[3].split("net ")[1].split(" t/y")[0]) / 1e6) for r in chk("tailings") if r[0] in ("a_central", "a_best", "b_central", "b_best")}
ash = {r[0]: {"central": num(r[1]), "best": num(r[2])} for r in chk("ash") if r[0].startswith("reconciled_")}
rows_of = lambda n: {r["variant"]: r for r in csv.DictReader(open(REC / n / "ledger.csv", newline=""))}
yard, loop = rows_of("limeyards"), rows_of("looping")
YARD = {"documented": "check worst", "central": "check central", "best": "check best humid"}   # dry best is 25.6
NEW = [  # id, route, group, scale label, cost by case, scale by case, source
 ("A27a", "hydroxide contactor with calcium loop", "engineered capture", "extrapolated", mach("machine", "usd_2025_per_net_t"), None, "replication/reconcile_machine/quote.csv"),
 ("A27b", "solid amine", "engineered capture", "extrapolated", mach("amine", "value_2025_usd_per_net_t_unless_noted"), None, "replication/reconcile_amine/quote.csv"),
 ("A09", "humidity-swing resin into slag", "steel slag", "assumed", low("humidity-swing resin"), .15, "replication/reconcile_lowest/quote.csv"),
 ("A04", "hydroxide film on waste lime", "carbide lime", "assumed", low("hydroxide film, waste lime"), .15, "replication/reconcile_lowest/quote.csv"),
 ("A01", "thin fresh lime, humid, 25,000 ha", "carbide lime", "assumed", {k: float(lime[k]["usd_per_net_t"]) for k in CASE.values()},
  {k: float(lime[k]["net_t_ha_y"]) * 25000 / 1e6 for k in CASE.values()}, "replication/reconcile_lime/quote.csv"),
 ("A06", "steel slag on a tidal shore", "steel slag", "assumed", {"documented": slag["documented"], "central": slag["CENTRAL"], "best": slag["FAVORABLE"]}, 1.0, "replication/reconcile_slag/quote.csv"),
 # the note gives no documented-worst figure for this works (290 for any 20,000 t/y site if consent is refused)
 ("A18", "alkaline wastewater, the one real works (Rosignano)", "alkaline effluent", "inferred (named site)", {"documented": None, "central": eff["check_rosignano_cost_central"], "best": eff["check_rosignano_cost_best"]},
  {"documented": eff["check_rosignano_net_central"] / 1e6, "central": eff["check_rosignano_net_central"] / 1e6, "best": eff["check_rosignano_net_best"] / 1e6}, "replication/effluent/check.csv"),
 ("A08", "recirculated leachate", "steel slag", "assumed", {"documented": lea["net", "worst"], "central": lea["net", "central"], "best": lea["net", "favorable, programme 0.4 Mt/y"]},
  {"documented": .1, "central": .1, "best": .4}, "replication/leachate/check.csv"),
 ("A20", "quarry fines in rivers", "rivers and limestone", "assumed", {"documented": None, "central": None, "best": riv["cost: favorable, fines already fine enough (no mill)"]}, .05, "replication/riverfines/check.csv"),
 # tailings and ash: real places, but the gain is unmeasured (and the mine idle), so the scale is assumed and is not documented supply
 ("A10", "nickel tailings in thinner lifts (needs an operating mine)", "brucite tailings", "assumed", {"documented": None, "central": tail["a_central"][0], "best": tail["a_best"][0]},
  {"documented": 0.0, "central": tail["a_central"][1], "best": tail["a_best"][1]}, "replication/tailings/check.csv"),
 ("A11", "nickel tailings tilled (needs an operating mine)", "brucite tailings", "assumed", {"documented": None, "central": tail["b_central"][0], "best": tail["b_best"][0]},
  {"documented": 0.0, "central": tail["b_central"][1], "best": tail["b_best"][1]}, "replication/tailings/check.csv"),
 ("A13", "Estonian oil-shale ash worked in place (gain unmeasured)", "high-lime ash", "assumed", {"documented": None, **ash["reconciled_usd_per_net_t"]},
  {"documented": 0.0, **{k: v / 1e6 for k, v in ash["reconciled_net_t_yr"].items()}}, "replication/ash/check.csv"),
 ("A02", "old carbide-lime yards tilled in place, humid best", "carbide lime", "assumed", {k: float(yard[v]["net_cost_usd_per_net_t"]) for k, v in YARD.items()},
  {k: float(yard[v]["scale_mt_per_yr_at_that_cost"]) for k, v in YARD.items()}, "replication/limeyards/ledger.csv"),
 ("A05", "ground slag in a cooling-water outfall, one outfall", "steel slag", "assumed", {"documented": None, "central": slag["cooling water, CENTRAL"], "best": slag["cooling water, FAVORABLE"]},
  {"documented": 0.0, "central": .029, "best": .083}, "replication/reconcile_slag/quote.csv"),
 *(("A28", n, "engineered capture", "extrapolated", {k: num(loop[f"{v}_{k}"]["net_cost_usd_per_net_t"]) for k in CASE.values()}, None, "replication/looping/ledger.csv")
   for n, v in (("calcium hydroxide looping, gas kiln", "caoh2_oxyfuel"), ("magnesia looping, gas kiln", "mgo_oxyfuel"), ("calcium hydroxide looping, electric kiln", "caoh2_electric"))),
]
# Class B, from the checked rebuilds. The burial model is for 1 Mt a year; no source supports more, so nothing is claimed above that.
bio = {(r["variant"], r["case"]): [float(x) for x in r["reconciled_usd"].split("-")] for r in csv.DictReader(open(REC / "biomass" / "comparison.csv", newline=""))}
sea = {r["variant"]: num(r["net_cost_usd_per_net_t"]) for r in csv.DictReader(open(REC / "ocean" / "ledger.csv", newline=""))}
WOOD, BM, OC = "buried wood or residue", "replication/biomass/comparison.csv", "replication/ocean/ledger.csv"


def class_b(end):
    """end 0 takes the low end of each reconciled range, -1 the high end."""
    g = lambda v, c: bio[v, c][end] if (v, c) in bio else None
    o = lambda n: {"documented": None, "central": sea[f"checked: {n} central"], "best": sea[f"checked: {n} best"]}
    return [
        ("B02", "buried wood residue, bought", "biomass residue", "extrapolated", {"documented": g(WOOD, "documented"), "central": g(WOOD, "central"), "best": g("buried residue, bought", "best")}, 1.0, BM),
        ("B01", "buried wood, free slash (1 Mt a year of it is hypothetical)", "biomass residue", "assumed", {"documented": None, "central": None, "best": g("buried waste wood, free at landing", "best")}, 1.0, BM),
        ("B06", "buried straw in a dry lined cell", "biomass residue", "assumed", {"documented": None, "central": g("buried crop straw, dry lined cell", "central"), "best": None}, 1.0, BM),
        ("B03", "field biochar (listed, not counted)", "biomass residue", "not counted", {k: g("field biochar", k) for k in CASE.values()}, 1.0, BM),
        ("B04", "ocean iron, 100-year count (only research allowed)", "ocean nutrients", "no established", o("iron 100-year"), 0.0, OC),
        ("B05", "ocean phosphate (only research allowed)", "ocean nutrients", "no established", o("phosphate"), 0.0, OC),
        ("B07", "ocean urea (only research allowed)", "ocean nutrients", "no established", o("urea"), 0.0, OC),
    ]


# These cannot set a restated cell: partial or uncorrected costs, or a removal nobody has shown.
PARTIAL = {"A03": "now checked (routes/pools): 13-35 humid favorable without a liner, 124-439 central; shares thin lime's resource and sets no cell", "A16": "no monitoring, crushing or transport",
           "A17": "spreading only", "A22": "no monitoring",
           "A26": "no independent test shows the effect; no central cost (replication/microbial)", "N05": "same; best paper case about 17, 13.8-30 (replication/microbial)"}
rc, rb = (float(x) for x in rock["checked_undiscounted"].split("/"))
CROP = {"documented-worst": None, "central": rc, "best-defensible": rb}   # replication/croprock: no net removal shown in the documented case


def restated(basis, classes, assumed, crop, end=0):
    out, new = [], NEW + (class_b(end) if "B" in classes else [])
    for i, name, grp, lab, c, s, src in new:
        if lab in ("not counted", "no established"):
            continue
        if (assumed or lab != "assumed") and c[CASE[basis]] is not None:
            out.append((c[CASE[basis]], 1000 if s is None else s if isinstance(s, float) else s[CASE[basis]], grp, i, name, src))
    for r in rows:
        if r["counted"] != "yes" or r["durability"] not in classes or r["id"] in PARTIAL or r["id"] in {"A27", *(n[0] for n in new)}:
            continue
        if (r["scale_evidence"] == "assumed" and not assumed) or (r["id"] == "A25" and not crop):
            continue
        c, s = CROP[basis] if r["id"] == "A25" else cost(r, basis), scale(r, basis)
        if c is not None and s:
            out.append((c, s, r["resource_group"], r["id"], r["route"], "routes.csv " + r["id"]))
    return sorted(out)


def cell(basis, classes, assumed, crop, mt, end=0):
    off = restated(basis, classes, assumed, crop, end)
    for c, s, g, i, name, src in off:
        if available([o[:4] for o in off], c)[0] >= mt:
            return round(c, 1), name, src
    return "not shown", "", ""


BURIAL = "burial model at 1 Mt/y with monitoring; central is 181 if branches decay as in landfill tests; no source supports class B above 1 Mt/y, so larger scales fall back on class A"
FR = [["rule_set", "scale_mt_per_yr", "cost_basis", "usd_2025_per_net_t", "route_that_sets_it", "source", "label"]]
for name, cs, assumed, crop, mts, label in (
    ("class A, assumed scales allowed", {"A"}, True, False, [1], "paper case, no site; documented cell is a machine model"),
    ("class A, assumed scales excluded", {"A"}, False, False, [1, 10, 100, 1000], "model, extrapolated scale; no such plant"),
    ("class A, assumed scales excluded, cropland rock let in", {"A"}, False, True, [1, 10, 100, 1000], "sensitivity, not quoted: no field trial shows the weathering needed"),
    ("classes A and B, assumed scales allowed", {"A", "B"}, True, False, [1], "paper case or model; " + BURIAL),
    ("classes A and B, assumed scales excluded", {"A", "B"}, False, False, [1, 10, 100, 1000], BURIAL),
):
    for mt in mts:
        for b in BASES:
            lo, hi = (cell(b, cs, assumed, crop, mt, e) for e in (0, -1))
            assert lo[1] == hi[1]                       # the same route must set both ends of a range
            FR.append([name, mt, b, lo[0] if lo == hi else f"{lo[0]:.0f}-{hi[0]:.0f}", *lo[1:], label])
# Tailings and ash no longer count as documented supply; what is left are contracts at prices far above 20.
for b in BASES:
    off = [o for o in offers(b, {"A", "B"}, "documented scales only") if o[3] not in ("A10", "A11", "A13")]
    FR.append(["documented supply only", 1, b, "none", "", "", "named sites and contracts"])
    FR.append(["documented supply only, Mt/y at or below $20", "", b, round(available(off, 20)[0], 3), available(off, 20)[1], "routes.csv; replication/tailings; replication/ash", "answer is Mt/y, not dollars; was 0.092 on best values (tailings and ash) before their rebuilds"])
for k in ("A18", "A10", "A11", "A13"):
    _, name, _, _, cst, sc, src = next(n for n in NEW if n[0] == k)
    why = "tonnage inferred from an old permit, possibly far less" if k == "A18" else "real place, but hypothetical: gain unmeasured" + ("" if k == "A13" else ", mine idle")
    for b in BASES[1:]:
        FR.append(["lowest figures at a real site, not supply", round(sc[CASE[b]], 3), b, round(cst[CASE[b]], 1), name, src, why])
for i, name, grp, lab, cst, sc, src in NEW:
    for b in BASES:
        v = cst[CASE[b]]
        FR.append(["rebuilt row: " + name, "" if sc is None else sc if isinstance(sc, float) else round(sc[CASE[b]], 3), b, "no removal shown, or no figure given" if v is None else round(v, 1), name, src, lab + " scale"])
for (i, name, grp, lab, lo, sc, src), (*_, hi, _, _) in zip(class_b(0), class_b(-1)):
    for b in BASES:
        l, h = lo[CASE[b]], hi[CASE[b]]
        v = "no removal shown, or no figure given" if l is None else round(l, 1) if l == h else f"{l:.0f}-{h:.0f}"
        FR.append(["rebuilt class B row: " + name, sc or "", b, v, name, src, lab + (" scale" if "count" not in lab else "")])
for k, why in PARTIAL.items():
    FR.append(["left out: partial, uncorrected or unshown", "", "", "", next(r["route"] for r in rows if r["id"] == k), "routes.csv " + k, why])
with open(HERE / "frontier_reconciled.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(FR)
print("\nRESTATED FRONTIER (2025 dollars)")
for r in FR[1:]:
    print("  ", *r[:5], sep=" | ")
