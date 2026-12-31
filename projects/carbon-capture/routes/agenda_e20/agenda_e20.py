#!/usr/bin/env python3
"""Where cost can still be taken out: levers, ranked actions and reachable costs.

Reads the sibling notes' CSV files (never writes them), subtracts, and ranks.
The slash-pile levers have no table in any note, so they are re-run here with the
model in ../expected/expected.py. Forest levers are re-run with the measured loss
rate, using the model functions in ../standing_e20/standing.py (its top part only,
so nothing is written there). Standard library only, under two minutes.
Tags: read = a cell in a sibling CSV; derived = arithmetic on such cells or a re-run;
assumed = typed here or in the sibling note as a judgment.
"""
import sys; sys.dont_write_bytecode = True
import contextlib, csv, io, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.path.dirname(HERE)

def rows(path):
    with open(os.path.join(ROUTES, path), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def cell(path, col, **match):
    """The single cell of a sibling CSV whose row equals, or else starts with, the given values."""
    hit = [r for r in rows(path) if all((r[k] or "").strip() == v for k, v in match.items())] or \
           [r for r in rows(path) if all((r[k] or "").strip().startswith(v) for k, v in match.items())]
    assert hit and len({r[col] for r in hit}) == 1, (path, col, match, len(hit))
    return float(hit[0][col])

def write(name, head, body):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(body)

def r3(x):
    return float(f"{x:.3g}")

# ---------------------------------------------------------------- cells
LOOP, AMINE = "replication/reconcile_machine/quote.csv", "replication/reconcile_amine/quote.csv"
FILM, ROCK = "replication/reconcile_lowest/quote.csv", "replication/croprock/checked.csv"
EXP, COND = "expected/results.csv", "expected/conditional.csv"
STAND, MACH = "standing_e20/results.csv", "machines_e20/results.csv"
OC = "replication/reconcile_slag/quote.csv"
AV = "value_2025_usd_per_net_t_unless_noted"
loop = lambda item, case: cell(LOOP, "usd_2025_per_net_t", item=item, case=case)
amine = lambda item, case: cell(AMINE, AV, item=item, case=case)
film = lambda case: cell(FILM, "ruled_all_in", machine="hydroxide film, waste lime", case=case)
rock = lambda q: float(next(r for r in rows(ROCK) if r["quantity"] == q)["value"].split("/")[0])
expd = lambda key, col="expected_usd_per_net_t": float(next(r for r in rows(EXP) if r["key"] == key)[col])
cond = lambda key: float(next(r for r in rows(COND) if r["key"] == key)["expected_after"])
hub = lambda a, col: cell("hub_e20/actions.csv", col, action=a)
opt = lambda k, col="expected_usd_per_net_t": float(next(r for r in rows("hub_e20/options.csv") if r["key"] == k)[col])
size = lambda col: float(rows("hub_e20/thresholds.csv")[0][col])
mach = lambda case, col="expected": cell(MACH, col, case=case)
stand = lambda s: cell(STAND, "expected_usd_per_net_t", block="headline", case=s)
site = lambda s, col="expected_usd_per_t": cell("forest_design/sites.csv", col, site=s)
gap = lambda step: float(next(r for r in rows("slurry_e20/gap.csv") if r["deployment"].startswith("Kansas") and r["step"].startswith(step))["usd_per_net_t"])
ROS = dict(kind="expected", deployment="Rosignano", weights="second session, central", acid_credit="strict")
ros = cell("consent_e20/expected.csv", "expected_usd_per_net_t", **ROS)
ros_t = cell("consent_e20/expected.csv", "expected_net_t_per_yr", **ROS)

def slash_runs():
    """Expected cost of burying slash piles with one unknown held fixed (200,000 draws)."""
    p = os.path.join(ROUTES, "expected", "expected.py")
    ns = {"__name__": "sibling", "__file__": p}
    with open(p, encoding="utf-8") as f, contextlib.redirect_stdout(io.StringIO()):
        exec(compile(f.read(), p, "exec"), ns)
    r = next(x for x in ns["ROUTES_"] if x.key == "slash")
    def run(**fix):                     # order of unknowns: handling, kept, methane, level, burned
        tabs = r.tables()
        for i, name in enumerate(("handling", "kept", "methane", "level", "burned")):
            if name in fix: tabs[i] = [float(fix[name])] * ns["M"]
        c, q, _ = r.run(ns["N"], tabs, r.designs[0])
        return ns["ratio"](c, q)
    out = {"base": run(), "burned": run(burned=1), "handling": run(handling=23),
           "both": run(burned=1, handling=23), "kept": run(kept=.8)}
    assert abs(out["base"] - expd("slash")) < .5, out
    return {k: r3(v) for k, v in out.items()}

def forest_runs():
    """Forest levers on the measured loss rate (standing_e20), one change at a time from forest_design's settled case."""
    p = os.path.join(ROUTES, "standing_e20", "standing.py")
    src = open(p, encoding="utf-8").read().split("# ================================================================ survival table")[0]
    ns = {"__name__": "sibling", "__file__": p}
    exec(compile(src, p, "exec"), ns)
    def run(case=None, half=False, up=None):
        cost, tons = [], []
        for d in ns["draws"](case or ns["SETTLED"], ns["N"]):
            if half: d["h"] *= .5
            if up is not None: d["up"] = up
            c, t = ns["run"](d); cost.append(c); tons.append(t)
        return r3(ns["stats"](cost, tons, ns["N"])["e"])
    head = run(ns["CASES"]["Acre, all degraded pasture"])
    assert abs(head - cell(STAND, "expected_usd_per_net_t", block="headline", case="Acre, all")) < .5, head
    S = ns["SETTLED"]
    return {"settled": run(), "site choice": run(dict(S, ag=(1.4, 3.0, 2.5))), "natural regeneration": run(dict(S, est=(170, 800, 350))),
            "auction or tender": run(dict(S, prem=(0, .3, .1))), "satellite maps": run(dict(S, mrv=(1, 8, 3))),
            "loss halved, but upkeep raised to $40": run(half=True, up=40)}

def main():
    S = slash_runs()
    F = {1: "Machines, underground storage", 2: "Machines or contactors, mineral or bicarbonate storage",
         3: "Waste alkalinity", 4: "Rock weathering and soil microbes", 5: "Plant-captured CO2, underground (not air capture)",
         6: "Biomass made durable (class B or unproven)", 7: "Short-lived storage (class C)"}
    loop_c, loop_b = loop("RECONCILED all-in", "central"), loop("RECONCILED all-in", "best")
    am_c, am_b = amine("RECONCILED all-in", "central"), amine("RECONCILED all-in", "best")
    first, mature = mach("first plant today, hydroxide"), mach("nth plant PAPER CASE, hydroxide")
    y2035 = cell("machines_e20/future_2035.csv", "expected", scenario="middle", variant="published learning rates on cost only")
    bench = mature                      # cheapest expected class A machine that needs no scarce waste: mature plant on paper
    ML = lambda i, col: cell("machines_e20/levers.csv", col, case="first plant today", input=i)

    # ------------------------------------------------------------ levers
    L = []
    def lev(fam, what, before, after, basis, tag, who, cost, years, tonnes, source):
        L.append([F[fam], what, r3(before), r3(after), r3(before - after), basis, tag, who, cost, years, tonnes, source])
    none_ = "none yet"
    line = lambda fn, a: (fn("line: " + a, "central"), fn("line: " + a, "best"))
    lev(1, "Hydroxide and kiln: first large plant to mature plant", first, mature, "paper mature plant, never built", "derived", "company", "75 M$ or more", "5", none_, MACH + " expected; cost and time: roadmap/steps.csv R4")
    lev(1, "Hydroxide first plant: capital at its low (10th percentile) value", first, ML("K", "expected_if_p10"), "one input of the expected-cost model", "derived", "company, supplier", "with the plant", "with the plant", none_, "machines_e20/levers.csv K")
    lev(1, "Hydroxide first plant: in use .80 of the time, not .66", first, ML("u", "expected_if_p90"), "one input of the expected-cost model", "derived", "company", "with the plant", "with the plant", none_, "machines_e20/levers.csv u")
    lev(1, "Hydroxide: cost learning by 2035", first, y2035, "published learning rates; 1.5 Mt/y built", "derived", "industry, buyers", "not priced", "8", none_, "machines_e20/future_2035.csv middle, cost only")
    for nm, a, who, c, y in (("wind-driven contactor", "contactor capital", "researcher, then company", "4 M$", "2.5"),
                             ("lower tax and insurance", "tax and insurance", "government", "not priced", "not priced"),
                             ("larger compressor", "compression", "company", "with the plant", "with the plant"),
                             ("best rock", "storage", "company", "with the plant", "with the plant"),
                             ("cheaper gas", "gas", "market", "none", "none")):
        lev(1, "Hydroxide and kiln: " + nm, *line(loop, a), "central to best line", "derived", who, c, y, none_, LOOP + " line: " + a)
    lev(1, "Solid amine: sorbent at $15 per kg", am_c, amine("sensitivity, all-in: sorbent at $15/kg", "central"), "price not yet quoted for bulk", "derived", "researcher, supplier", "0.2 M$", "1.25", none_, AMINE + " sensitivity; cost: roadmap/steps.csv R2")
    lev(1, "Solid amine: sorbent lasting 5 years, all else at best", am_b, amine("sensitivity, all-in: 5-year sorbent", "best"), "about 53,000 cycles, never shown", "derived", "researcher, supplier", "0.2 M$", "1.25", none_, AMINE + " sensitivity")
    lev(1, "Solid amine: lower labor, upkeep, tax", *line(amine, "labor, upkeep"), "central to best line", "derived", "company", "75 M$ or more", "5", none_, AMINE)
    lev(1, "Solid amine: 5% instead of 7.5% capital charge", am_c, amine("sensitivity, all-in: 5% capital", "central"), "finance, not engineering", "derived", "lender, government", "not priced", "not priced", none_, AMINE)
    lev(2, "Film machine: lime lagoon and hung sheets both work", expd("film"), cond("film"), "both untested", "derived", "researcher", "0.035 M$", "0.33", "128,000, paper", COND + " film")
    lev(2, "Film machine at best inputs: lime lagoon", film("best"), film("stack: one lever: lagoon"), "untested", "derived", "researcher", "in the row above", "", "150,000, paper", FILM)
    lev(2, "Film machine at best inputs: cheap contactor", film("best"), film("stack: one lever: contactor"), "parts prices, never built", "derived", "researcher", "in the row above", "", "150,000, paper", FILM)
    lev(2, "Film machine at best inputs: no lined pad", film("best"), film("best: no lined pad"), "needs a regulator", "derived", "regulator", "not priced", "not priced", "150,000, paper", FILM)
    ros_after = cell("consent_e20/thresholds.csv", "settled_2_10_88", item="Rosignano, sites that proceed")
    lev(3, "Rosignano: any lasting consent (mean over sites that proceed)", ros, ros_after, "consent judged 12% likely", "derived", "regulator, works", "0.5-5 M$", "3", str(int(ros_t)) + " expected", "consent_e20/expected.csv; consent_e20/thresholds.csv Rosignano, sites that proceed")
    lev(3, "A works of 200,000 t a year instead of Rosignano", ros, cell("consent_e20/expected.csv", "expected_usd_per_net_t", kind="expected", deployment="paper 200,000", weights="second session, central", acid_credit="strict"), "no such works found", "derived", "nobody: a site must exist", "searched", "", "6,290 expected, paper", "consent_e20/expected.csv; alkali_bound/README.md")
    lev(3, "Thin waste lime: outdoor boxes show high uptake", expd("lime_wet"), cond("lime_wet"), "laboratory only so far", "derived", "researcher", "0.035 M$", "0.67", "198,000 expected, paper", COND + " lime_wet")
    lev(4, "Cropland rock: free fines, no grinding", rock("checked_undiscounted"), rock("central_if_rock_free_no_grinding"), "price assumption", "derived", "quarry, programme", "1-3 M$", "3-4", none_, ROCK)
    lev(4, "Cropland rock: weathering at a constant rate", rock("checked_undiscounted"), rock("central_if_share_first_order"), "extended from one good trial", "derived", "nature; a trial can show it", "1-3 M$", "3-4", none_, ROCK)
    lev(4, "Soil microbes: 1.43 t a hectare proven", expd("micro"), 67, "field data do not decide", "derived", "researcher", "0.77 M$", "2", "286,000, paper", "tests_e20/README.md settled column; microbial/fieldcheck/next_test.csv")
    lev(5, "Store about 1 Mt a year at a site, not 0.4", size("cost_at_0.4_Mt"), size("cost_at_1_Mt"), "cost curve times 1.7", "derived", "company", "1 M$ of site studies", "3", "1.33 M (Marquis, Pekin-Peoria), unbuilt", "hub_e20/thresholds.csv row 1; options.csv 3, 4b")
    HUBA = (("Fill ADM", "company", "2"), ("End the Marquis", "regulator, company", "2"), ("Build a new", "company, lender", "3"),
            ("Compress gas", "company", "1"), ("Power at", "utility, company", "1"), ("Verification", "registry", "2"))
    for a, who, y in HUBA:
        d = hub(a, "usd_removed_per_net_t"); full = next(r["action"] for r in rows("hub_e20/actions.csv") if r["action"].startswith(a))
        L.append([F[5], full, "", "", d, "hub model", "derived", who, f"{hub(a, 'one_off_cost_million_usd'):g} M$", y,
                  f"{hub(a, 'saving_million_usd_per_yr') / d:.2f} M", "hub_e20/actions.csv"])
    lev(6, "Slash piles: bury only piles certain to be burned", S["base"], S["burned"], "85% assumed to burn otherwise", "derived", "forest agency", "0.2 M$", "1", "530,000 modeled, no burial site", "expected/expected.py slash, burned = 1")
    lev(6, "Slash piles: handling in one machine pass ($23 a dry tonne)", S["base"], S["handling"], "no time study", "derived", "contractor", "0.03 M$ to time it", "1", "530,000 modeled, no burial site", "expected/expected.py slash, handling = 23")
    lev(6, "Slash piles: 80% still buried after 100 years", S["base"], S["kept"], "range 30-95%", "derived", "nature; design", "not priced", "decades to prove", "530,000 modeled, no burial site", "expected/expected.py slash, kept = 0.8")
    lev(6, "Kansas slurry: 1,000-year storage shown on a sealed cavern", gap("plus class A not"), gap("NOT HEADLINE: plant exists, running stops if class A is rejected, test $5M"), "50% judged", "derived", "operator, researcher", "5 M$", "3", "9,700 expected", "slurry_e20/gap.csv")
    lev(6, "Kansas slurry: 300,000 t a year, same crew (central)", 291, cell("slurry_e20/levers.csv", "after_usd_per_net_t", deployment="Kansas", change="300000"), "assumed possible", "derived", "operator", "not priced", "not priced", "operating site", "slurry_e20/levers.csv")
    FR = forest_runs(); base = FR["settled"]
    for nm, key, tag, who, c, y in (("land with no burn record", "site choice", "derived", "programme", "0.2 M$", "1"),
                                    ("natural regeneration, little fencing", "natural regeneration", "derived", "programme", "0.1 M$", "1"),
                                    ("tender that also scores additionality", "auction or tender", "assumed", "programme, government", "0.5 M$", "2"),
                                    ("satellite maps with field samples", "satellite maps", "assumed", "programme", "0.2 M$", "1"),
                                    ("loss halved for $40 a hectare a year", "loss halved, but upkeep raised to $40", "assumed", "programme", "1.5 M$", "5")):
        lev(7, "Acre forest: " + nm, base, FR[key], "forest model, measured loss rate", tag, who, c, y, "236,000 if 100,000 ha enroll", "re-run of standing_e20/standing.py with forest_design's lever inputs")
    lev(7, "Acre forest: move to the far west", stand("Acre, all"), stand("Acre far west"), "price read; area only derived", "derived", "programme", "with the programme", "", "about 13,000", STAND + " headline rows")
    # ocean: model results, not expected costs
    FO = "Ocean (alkalinity to sea, class A; nutrients, class B for the counted share, mostly C)"
    F[8] = FO
    slag = lambda c: cell(OC, "usd_per_net_t", case=c)
    lev(8, "Shore slag: haul of a few km, small site only", slag("CENTRAL"), slag("central, haul within a few km"), "no site; share that reacts unmeasured", "derived", "works", "not priced", "not priced", "small site", OC)
    lev(8, "Shore slag: crushing at $1 a tonne", slag("CENTRAL"), slag("central, crushing and screening USD 1 per t"), "cost sensitivity", "derived", "supplier", "not priced", "not priced", "1 M assumed", OC)
    lev(8, "Cooling-water slag: taken from the works' own yard", slag("cooling water, laboratory"), slag("cooling water, central, slag from"), "no outfall measurement exists", "derived", "steel works", "not priced", "not priced", "30,000 per outfall", OC)
    lev(8, "Desalination-brine base: documented to central inputs", 2150, 576, "908 at documented membrane price and life", "read", "supplier, plant", "not priced", "not priced", "50,000 per site, central", "redteam3/engineered/README.md")
    lev(8, "Ocean iron best case: one ship watches 500,000 km2, not 200,000", 16, 10.5, "never shown to verify a tonne", "read", "nobody: only research is allowed", "160 M$ test", "5", "not established", "replication/ocean/README.md sensitivity")
    write("levers.csv", ["family", "lever", "before_usd_per_net_t", "after_usd_per_net_t", "usd_removed_per_net_t", "evidence", "number_is", "who_acts",
                         "cost_assumed", "years_assumed", "net_t_per_yr_it_applies_to", "source_file_and_row"], L)

    # ------------------------------------------------------------ actions
    # benefit starts from min(route's own cost, cheapest alternative of the same kind)
    A = []
    def act(what, kind, before, after, mt, p, psrc, cost, years, who, private, src, alt):
        start = min(before, alt); gain = max(0., start - after)
        c, y = max(cost, .05), max(years, .5)
        A.append(dict(action=what, kind=kind, start=start, after=after, gain=gain, mt=mt, p=p, psrc=psrc, cost=cost, years=years,
                      who=who, private=private, src=src, score=p * gain * mt / (c * y), bare=p * gain * mt / (cost * years), plain=p * gain / (c * y)))
    # forest tonnes: forest_design's undiscounted tonnes for 100,000 ha, scaled by the new loss rate (0.24; the README's 0.09 counts discounted tonnes)
    ha_y = lambda block: cell(STAND, "net_t_per_ha_y", block=block, case="Acre, all")
    FMT = site("Acre, all degraded pasture", "mt_per_y") * ha_y("headline") / ha_y("check")
    air, plant, b, c_ = "class A, from air", "plant-captured", "class B", "class C"
    INF = float("inf")
    qz = cell("idle_lime_e20/results.csv", "net_t_per_year", site="Qingzhen yards", case="central") / 1e6
    act("Verify Qingzhen or another heap on the ground, then outdoor uptake boxes", air, bench, 160, qz, .006,
        "idle_lime_e20: about 0.6% for $120-200, one-off; about 4% without permission; checker's chances about 0.2%", .1, 1, "researcher with local access", "fund only", "idle_lime_e20/README.md; results.csv", bench)
    act("Split-field blinded microbe trial", air, expd("micro"), 67, .286, .04, "tests_e20 P2", .77, 2, "university, farmers", "large donor", "tests_e20; microbial/fieldcheck/next_test.csv", bench)
    act("Read bulk discharge registers for a very large alkaline stream", air, ros, 50, cell("consent_e20/thresholds.csv", "settled_2_10_88", item="one works, size for expected USD 50") / 1e6 * .394 * .49 * .12, .01, "tests_e20 D3", .005, .17, "one person", "yes, do", "tests_e20/tests.csv; alkali_bound/README.md", bench)
    act("Bench test of hung sheets and lime lagoon", air, expd("film"), cond("film"), expd("film", "expected_net_Mt_per_y"), .06 * .05, "tests_e20 P6 0.06 x D6 0.05", .035, .33, "laboratory", "yes, fund", "expected/conditional.csv", bench)
    act("Tropical quarry-fines trial with tracers", air, rock("checked_undiscounted"), rock("central_if_rock_free_no_grinding"), .1, .2, "outlook_e20 second model, 0.20", 2, 3.5, "university, quarry", "no", ROCK, bench)
    act("Age air-capture sorbents outdoors", air, am_c, amine("sensitivity, all-in: sorbent at $15/kg", "central"), 1., .15, "outlook_e20 first model, 0.15", .2, 1.25, "university, supplier", "large donor", AMINE, bench)
    act("Consent at Rosignano to stop neutralizing", air, ros, ros_after, .0034, .12, "consent_e20 0.12", 2.5, 3, "works, regulator", "no", "consent_e20/thresholds.csv", bench)
    act("Prove 1,000-year storage in a sealed waste cavern", air, gap("plus class A not"), gap("NOT HEADLINE: plant exists, running stops if class A is rejected, test $5M"), .0097, .5, "slurry_e20 0.50", 5, 3, "operator", "no", "slurry_e20/gap.csv", bench)
    act("Develop sites near 1 Mt a year first", plant, size("cost_at_0.4_Mt"), size("cost_at_1_Mt"), 1.33, .4, "assumed here", 1, 3, "ethanol companies", "no", "hub_e20/thresholds.csv", INF)
    for a, who, y, p, nm in (("Compress gas", "plant owner", 1, .8, "Compress CO2 instead of liquefying at the next small plant"), ("Power at", "utility, plant", 1, .4, "Buy power near $45 per MWh"),
                             ("Verification", "registries", 2, .4, "Lean verification"), ("End the Marquis", "EPA, plant", 2, .4, "Settle and extend the Marquis permit"),
                             ("Build a new", "builders, lenders", 3, .3, "Build at the engineering estimate"), ("Fill ADM", "ADM", 2, .5, "Fill ADM Decatur's spare permitted rate")):
        d = hub(a, "usd_removed_per_net_t")
        act(nm, plant, d, 0, hub(a, "saving_million_usd_per_yr") / d, p, "assumed here", hub(a, "one_off_cost_million_usd"), y, who, "no", "hub_e20/actions.csv", INF)
    act("Bury only slash piles certain to be burned", b, S["base"], S["burned"], expd("slash", "expected_net_Mt_per_y"), .25, "assumed here: 0.5 a burial site x 0.5 proof", .2, 1, "forest agency", "no", "expected/expected.py re-run", INF)
    act("Pilot burial of slash with timed one-pass handling", b, S["base"], S["handling"], expd("slash", "expected_net_Mt_per_y"), .1, "assumed here: 0.5 a burial site x 0.2 one pass is enough", .3, 1, "forest agency, contractor", "no", "expected/expected.py re-run", INF)
    act("Measure survival of paid forest parcels by satellite", c_, base, base, FMT, .1, "standing_e20 0.1", .03, .5, "researcher", "desk part; needs a download not approved", "standing_e20/README.md", INF)
    act("Pick only pasture with no burn record", c_, base, FR["site choice"], FMT, .5, "assumed here", .2, 1, "forest programme", "desk part, do", STAND, INF)
    act("Regenerate naturally with little fencing", c_, base, FR["natural regeneration"], FMT, .5, "assumed here", .1, 1, "forest programme", "no", STAND, INF)
    act("Tender that also scores additionality", c_, base, FR["auction or tender"], FMT, .3, "assumed here", .5, 2, "government, programme", "no", STAND, INF)
    act("Pay more to protect regrowth from fire and grazing", c_, base, FR["loss halved, but upkeep raised to $40"], FMT, .3, "assumed here", 1.5, 5, "forest programme", "no", STAND, INF)
    A.sort(key=lambda a: -a["score"])
    plain = {a["action"]: i + 1 for i, a in enumerate(sorted(A, key=lambda a: -a["plain"]))}
    bare = {a["action"]: i + 1 for i, a in enumerate(sorted(A, key=lambda a: -a["bare"]))}
    flat = {a["action"]: i + 1 for i, a in enumerate(sorted(A, key=lambda a: -a["score"] / (a["p"] if a["psrc"].startswith("assumed") else 1) * (.25 if a["psrc"].startswith("assumed") else 1)))}
    write("actions.csv", ["rank", "action", "kind", "counted_start_usd_per_t", "after_usd_per_t", "usd_removed_per_t", "net_Mt_per_yr", "chance", "chance_from", "cost_million_usd", "years",
                          "score_expected_usd_saved_per_yr_per_usd_and_year", "rank_without_tonnes", "rank_if_my_chances_were_all_25pct", "rank_with_actual_cost_and_time", "who", "private_person", "source"],
          [[i + 1 if a["score"] > 0 else "no gain", a["action"], a["kind"], r3(a["start"]) if a["after"] else "", r3(a["after"]) if a["after"] else "", r3(a["gain"]), r3(a["mt"]), r3(a["p"]), a["psrc"], a["cost"], a["years"],
            r3(a["score"]), plain[a["action"]], flat[a["action"]], bare[a["action"]], a["who"], a["private"], a["src"]] for i, a in enumerate(A)])

    # ------------------------------------------------------------ reachable by 2035 and what stays
    O = {(r["row"], r["year"], r["quantity"].split("$")[-1]): (r["first_round2"], r["second_round2"]) for r in rows("outlook_e20/final_both.csv") if "chance" in r["quantity"]}
    odds = lambda fam, t: "%s%% / %s%%" % O[fam, "2035", t]
    R = [("reachable", "class A from air", "about 50-70 on long shots (67 microbes if proven; 50 a very large works if found); idle waste lime 120-200, one-off", "at or below $100", odds("10", "100"), "no site; machines about %g expected by 2035" % y2035, "machines_e20/future_2035.csv; idle_lime_e20; outlook_e20/final_both.csv row 10"),
         ("reachable", "class A from air", "", "at or below $50", odds("10", "50"), "none", "outlook_e20/final_both.csv row 10"),
         ("reachable", "class A from air", "", "at or below $20", odds("10", "20"), "none", "outlook_e20/final_both.csv row 10"),
         ("reachable", "plant-captured", f"{opt('3'):g} ({opt('7b'):g} with every saving)", "at or below $50", odds("3", "50"), "0.72 Mt at Marquis; 2.2 Mt modeled if every permit is granted", "hub_e20/options.csv 3, 7b; supply in README; outlook row 3"),
         ("reachable", "class B", f"{S['burned']:g} (slash)", "at or below $100", odds("7", "100"), "0.5-0.6 Mt modeled, no burial site", "expected/expected.py re-run; outlook row 7 (all durable biomass)"),
         ("reachable", "class C", f"{stand('Acre, all'):g} (Acre); {stand('Acre far west'):g} far west", "at or below $50", odds("9", "50"), "about 0.24 Mt if 100,000 ha enroll; odds judged before the price rose", "standing_e20/results.csv; outlook row 9")]
    share, wf = [float(x) for x in next(r["value"] for r in rows(ROCK) if r["quantity"] == "checked_net_per_t_rock_30y").split("/")], "forest_design/waterfall.csv"
    alone = lambda k: -cell(wf, "change_usd_per_t", step="removed alone from the expected $63: " + k)
    for what, small, big, src in (("monitoring and registry, stored in place", expd("inp01"), expd("inp1"), EXP + " inp01, inp1"),
                                  ("compress and inject", expd("inj01"), expd("inj1"), EXP + " inj01, inj1"),
                                  ("spreading rock, central / best inputs", 12 / share[0], 9 / share[1], ROCK + " input_spread over net t per t rock"),
                                  ("Acre rent and owner premium, removed alone (old loss rate)", alone("rent and premium"), "", wf),
                                  ("Acre leakage, removed alone (old loss rate)", alone("leakage"), "", wf),
                                  ("Acre land that would regrow anyway, removed alone (old loss rate)", alone("land that would"), "", wf),
                                  ("Acre loss of forest, removed alone (old loss rate)", alone("loss of area"), "", wf)):
        R.append(("stays after listed levers (partly for Acre)", what, r3(small), "at 0.1 Mt/y or central" if big else "Acre", r3(big) if big else "", "second figure: at 1 Mt/y or best" if big else "", src))
    write("reachable.csv", ["kind", "item", "usd_per_net_t", "mark", "chance_first_model_slash_second_or_second_figure", "tonnes_or_note", "source"], R)

    print("slash", S, "| benchmark", bench, "| machine best", loop_b, am_b)
    for i, a in enumerate(A): print(f"{i+1:2d} {a['score']:7.3f} plain {plain[a['action']]:2d} flat {flat[a['action']]:2d} -{a['gain']:.3g} p{a['p']:.3g} {a['mt']:.3g}Mt {a['cost']}M {a['years']}y [{a['kind']}] {a['action']}")
    for r in R: print(r)
    mic, reg = (next(a for a in A if a["action"].startswith(w)) for w in ("Split-field", "Read bulk"))
    print(f"microbe {mic['score']:.3g} vs register {reg['score']:.3g}; at actual cost and time {mic['bare']:.3g} vs {reg['bare']:.3g}; "
          f"register leads if microbe chance < {mic['p'] * reg['score'] / mic['score']:.3g} or microbe Mt < {mic['mt'] * reg['score'] / mic['score']:.3g}")
    disc = {a["action"]: a["score"] * (ha_y("headline") / 10 / FMT if a["kind"] == c_ else 1) for a in A}
    print("order with discounted forest tonnes:", [k[:40] for k in sorted(disc, key=lambda k: -disc[k])[:9]])
    old = loop_c                        # sensitivity: ceiling at the $249 middle-input design instead of the $289 expected mature plant
    alt = sorted((a for a in A if a["kind"] == air), key=lambda a: -a["p"] * max(0., min(a["start"], old) - a["after"]) * a["mt"] / (max(a["cost"], .05) * max(a["years"], .5)))
    print("air order with a $249 ceiling:", [a["action"][:30] for a in alt[:4]])
    print("forest", FR)

if __name__ == "__main__":
    main()
