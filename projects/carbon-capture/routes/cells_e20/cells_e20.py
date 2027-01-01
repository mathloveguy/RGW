#!/usr/bin/env python3
"""cells_e20: method cells with a floor of $30 or less, priced in expectation under E20.
AI desk model. Standard library only, deterministic. Writes inputs.csv, results.csv,
sensitivity.csv and ledger.csv beside itself."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
N, SEED, R = 200_000, 20261231, 0.075
REG = 1.08                      # N: registry fee per net t used by the study
def ann(years): return sum((1 + R) ** -t for t in range(1, years + 1))
CRF20 = 1 / ann(20)

# Each input: (low, mode, high, favorable end, tag and reason). Each chance: (probability of the good outcome, tag).
# "refuse" chances act before building (only study money lost); "fail" chances act after spending.
def I(lo, mode, hi, fav, why): return (lo, mode, hi, fav, why)

# ---------- U09 savanna fire: PV over 30 years per hectare; only removal, not avoided CH4 and N2O
HA = 1_000_000
def u09(x):
    ops = x["ops"] + x["pay"]
    cost = HA * (x["setup"] + ops * ann(30)) + x["mrv"] * ann(30)
    dom = x["abate"] * x["ratio"]                               # t CO2/ha/y into dead wood and litter, until full
    t = HA * x["kept"] * (1 - x["drift"]) * (dom * ann(24) + x["live"] * ann(30))
    return cost * x["oh"] + REG * t, t
U09 = dict(
 ops=I(.2,.42,1.5,.2,"S: a charity states about A$0.20/ha a year over 7.5 Mha; U: Heckbert 2012 A$0.47/ha; D on S: ALFA grants A$43M over 9 y on 8.6 Mha are A$0.56/ha, and A$56.9M sales over 8 y on 8.6 Mha is A$0.83/ha of income"),
 pay=I(0,.2,.6,0,"A: landholder and ranger payment beyond running cost"),
 setup=I(.3,1,3,.3,"A: consent, mapping, baselines, first equipment, USD/ha once"),
 mrv=I(150e3,300e3,1e6,150e3,"A: dead-wood and tree plots, remote sensing, audit, USD/y for 1 Mha"),
 abate=I(.03,.061,.078,.078,"high end capped (check): above it the modeled sink exceeds the whole dead-matter gap between early- and late-burned plots, 1.79 t C/ha; D on S: ALFA 527,147 credits in 2023 over 8.6 Mha; used only to scale the dead-matter sink"),
 ratio=I(.7,1.4,3.5,3.5,"high: S Cook 2016 abstract, modeled; mode (check): D on S, Ng 2026 response ratios times control stocks give 0.56 t C/ha between all-early and all-late burning, 1.4 times the abatement over 24 y; low A, half of that"),
 drift=I(.1,.3,.4,.1,"D on S (check): in 2015-2024 late fires fell 71% in 41 projects, and about 22% on land outside them, so about 30% of the change came anyway; range A"),
 live=I(0,.1,.24,.24,"D on S/U: 12.9 t dry tree mass/ha a century (search summary) is 0.24 t CO2/ha/y; 5.5 t C in a second citation"),
 kept=I(.5,.9,1,1,"A: share still standing at year 30 after bad fire years, cyclones or a lapsed programme"),
 oh=I(1.05,1.15,1.3,1.05,"A: overhead and insurance"))
U09_C = dict(refuse=[(.8,"A: traditional owners and regulator agree; a method credits the sink")],
             fail=[(.6,"A: the area would not be burned early anyway (avoidance credits may already pay for it)"),
                   (.75,"A: the sink is real on the ground (modeled only; one cited estimate has savannas losing carbon)")])

# ---------- V11 grazing herds on cold grassland: PV over 30 years, per km2 (1 herd unit = 5 bison + 7.5 horses)
KM = 80
def v11(x):
    cost = KM * (x["intro"] * ann(10) / 10 + x["run"] * (ann(30) - ann(10))) + x["mrv"] * ann(30)
    t = KM * 100 * (x["gain"] * x["kept"] - x["ch4"]) * ann(30)
    return cost * x["oh"] + REG * max(t, 0), t
V11 = dict(
 intro=I(160e3,480e3,960e3,160e3,"S: US$383,000 per herd unit and km2 for 10 years (2018), times 1.25; low end is the paper's one third cost later"),
 run=I(1000,4000,12000,1000,"A: upkeep, winter fodder and fence per km2 a year after year 10"),
 mrv=I(100e3,250e3,750e3,100e3,"A: soil cores in frozen ground and audit; the paper puts research and management at 750,000 a year"),
 gain=I(.2,.5,1.5,1.5,"A: soil carbon gain t CO2/ha/y; no stock change has been measured"),
 ch4=I(.08,.11,.14,.08,"D on S: 0.37 t CH4/km2/y times 29.8 is 0.11 t CO2e/ha/y"),
 kept=I(.6,.9,1,1,"A: share still held at year 30"),
 oh=I(1.05,1.15,1.3,1.05,"A"))
V11_C = dict(refuse=[(.5,"A: land, import and crediting approval in Russia, or an equal site elsewhere")],
             fail=[(.7,"A: herds reach the target density"), (.5,"A: any soil gain at all")])

# ---------- U28 stale barn air over waste lime, one pig house, yearly
def u28(x):
    t = x["co2"] * x["netf"]
    area = x["co2"] * 1000 / x["rate"]
    lime = x["co2"] / (0.594 * x["conv"])
    cost = (area * x["bed"] * (CRF20 + .04) + lime * x["lime"] + x["co2"] * (x["handle"] + x["kwh"] * .08) + x["fixed"]) * x["oh"]
    return cost + REG * t, t
U28 = dict(
 co2=I(200,350,700,700,"A: CO2 taken from one house of 1,000 to 2,000 finishing pigs, t/y"),
 rate=I(10,25,80,80,"A: uptake per m2 of raked bed at 1,500-3,000 ppm, kg/y"),
 bed=I(10,35,90,10,"A: lined, roofed, ducted bed, USD/m2"),
 conv=I(.4,.7,.85,.85,"A: share of the lime that turns to carbonate"),
 lime=I(5,20,60,5,"A: waste lime hydroxide delivered, USD/t"),
 handle=I(5,12,30,5,"A: loading, raking, emptying, USD/t CO2"),
 kwh=I(20,80,300,20,"A: extra fan power, kWh/t"),
 fixed=I(3000,10000,30000,3000,"A: sampling, weighbridge, audit share, USD/y per site"),
 netf=I(.8,.9,.95,.95,"A: net of haul and power"),
 oh=I(1.05,1.15,1.3,1.05,"A"))
U28_C = dict(refuse=[(.15,"A on N: idle reactive lime can be had near the house; three searches found none"), (.7,"A: farm and waste permit agree")],
             fail=[(.6,"A: beds keep taking up CO2 without crusting over or harming the house air")])

# ---------- B04 clay on plankton blooms, per net tonne at about 1 Mt/y
def per_t(cost, share): return cost / share, 1.0
def b04(x):
    return (x["clay"] / x["ratio"] + x["mrv"]) / x["share"] + 1.8, 1.0
B04 = dict(
 clay=I(30,80,200,30,"A: clay mined, milled, shipped and spread, USD/t"),
 ratio=I(.02,.1,.3,.3,"A/U: t CO2 sunk per t clay; laboratory only"),
 mrv=I(8,25,80,8,"N for the low end (ocean iron 7.9); A"),
 share=I(.1,.3,.55,.55,"N: share still out of the air after 100 years, ocean iron note"))
B04_C = dict(refuse=[(.3,"A: marine permit for a commercial release")], fail=[(.25,"A: added sinking happens at sea")])

def z01(x):
    area_lines = (x["mrv"] + x["deliver"] + x["iron"]) * x["dilute"]
    return area_lines + x["over"] + 1.8, 1.0
Z01 = dict(
 mrv=I(7.9,15,40,7.9,"N: ocean iron best 7.9; A: a drifting plume is harder to follow"),
 deliver=I(3.7,8,20,3.7,"A on N: stacks or ship-borne generators; no fact makes them cheaper than the iron ship line, 3.7"),
 iron=I(3.3,5,10,3.3,"N: iron 1.1 at the best; A: at least three times that, as part of a drifting plume lands where iron is not short"),
 dilute=I(1,5,12,1,"D on N: ocean iron central 161 against best 16 (export per area below the best experiment)"),
 over=I(1.9,5,15,1.9,"N low end; A"))
Z01_C = dict(refuse=[(.2,"A: ocean release allowed (the London Protocol bars commercial fertilisation, unverified)")],
             fail=[(.3,"N: 1 of 13 experiments showed induced deep export")])

def o03(x): return x["pump"] + x["mrv"] + x["over"] + REG, 1.0
O03 = dict(
 pump=I(11,60,170,11,"N: 20-170 on assumed pumping (second list erratum); 10.9 best"),
 mrv=I(8,30,100,8,"N low end; A"),
 over=I(2,8,25,2,"A: platforms, moorings, losses"))
O03_C = dict(refuse=[(.5,"A: marine permit")], fail=[(.2,"A: net uptake from air appears; never shown, and upwelled carbon can offset it")])

def o05(x): return (x["capture"] + x["ship"] + 2 + REG) / x["netf"], 1.0
O05 = dict(
 capture=I(165,330,900,165,"N: machines note, mature paper 165-184 best, 249-371 central; first plant about 920"),
 ship=I(5,20,60,5,"A: compression and pipe or ship to deep water"),
 netf=I(.8,.9,.95,.95,"A"))
O05_C = dict(refuse=[(.05,"A: disposal in the water column is restricted; a geological site would be used instead")], fail=[(.9,"A: plant works")])

def air(x): return (x["capital"] + x["sorbent"] + x["power"] + x["fans"] + x["store"] + REG) / x["netf"], 1.0
M07 = dict(
 capital=I(6.9,150,500,6.9,"N low end (study central passive contactor); A: cryogenic contactor, exchangers, vacuum"),
 sorbent=I(2,30,150,2,"A: zeolite or framework sorbent replacement with ice and water"),
 power=I(6,15,40,6,"A: vacuum and blower-free power at 0.03-0.08 per kWh"),
 fans=I(2.6,3.4,10,2.6,"N/D: fan power"),
 store=I(17.3,40,99,17.3,"N: compress and inject 17.3 at best, 31 expected at 1 Mt and 99 at 0.1 Mt"),
 netf=I(.75,.88,.95,.95,"A"))
M07_C = dict(refuse=[(.6,"A: terminal owner and injection permit agree")], fail=[(.4,"A: sorbent works at terminal scale; no field unit")])
M12 = dict(
 capital=I(6.9,300,1500,6.9,"N low end; A: light collector and contactor area"),
 sorbent=I(2,60,400,2,"A: photo-switch replacement under sunlight"),
 power=I(1,8,30,1,"A: pumping and collection"),
 fans=I(2.6,3.4,10,2.6,"N/D"),
 store=I(17.3,40,99,17.3,"N"),
 netf=I(.75,.88,.95,.95,"A"))
M12_C = dict(refuse=[(.8,"A")], fail=[(.2,"A: a laboratory effect becomes a durable field device")])

# ---------- biomass burial family: per bone-dry tonne
def l11(x):
    t = .47 * x["cy"] * 44 / 12 * x["netf"] * x["stay"]
    return (x["residue"] + x["htc"] + x["bury"]) * x["oh"] + (x["mrv"] + REG) * t, t
L11 = dict(
 residue=I(5,15,35,5,"A: wet waste gathered and hauled, USD/dry t"),
 htc=I(40,110,200,40,"S in a search summary: about EUR 157 per t of pelleted hydrochar, modeled; converted per dry t in, A"),
 bury=I(2,8,20,2,"A"),
 cy=I(.55,.7,.8,.8,"A: share of feed carbon kept in the char"),
 netf=I(.75,.85,.92,.92,"A: heat and power"),
 stay=I(.5,.8,.95,.95,"A: still buried after 100 years, methane counted"),
 mrv=I(6,11,22,6,"N: expected in-place checking"),
 oh=I(1.08,1.12,1.2,1.08,"A"))
L11_C = dict(refuse=[(.8,"A: permit for plant and pit")], fail=[(.85,"A: the residue would otherwise have rotted or burned"), (.9,"A: plant works")])
def l07(x):
    t = 1.46 * x["stay"] * (1 - x["displaced"])
    return (x["biomass"] + x["salt"] + x["cell"] + x["haul"]) * x["oh"] + (x["mrv"] + REG) * t, t
L07 = dict(
 biomass=I(20,60,120,20,"D on S: authors take USD 30 per t CO2 grown, about 44 per dry t; residue price A"),
 salt=I(3,8,25,3,"S: salt under USD 3 per t biomass; A: mixing and drying"),
 cell=I(5,15,40,5,"A: lined, capped dry cell"),
 haul=I(4,10,20,4,"A"),
 stay=I(.5,.9,1,1,"A: still stored after 100 years, methane counted"),
 displaced=I(0,.05,.3,0,"A: other use of the biomass lost"),
 mrv=I(6,11,22,6,"N"),
 oh=I(1.08,1.12,1.2,1.08,"A"))
L07_C = dict(refuse=[(.75,"A: landfill permit")], fail=[(.7,"A: the salted mass stays too dry for decay; untested")])

def l25(x):
    dry = x["yc"] / .40                                          # salty biomass about 40 % carbon
    t = x["yc"] * 44 / 12 * x["netf"] * x["stay"]
    return (x["farm"] + dry * x["bury"]) * x["oh"] + (x["mrv"] + REG) * t, t
L25 = dict(
 yc=I(1.5,5.4,10.1,10.1,"S: 5.4-10.1 t C/ha on seawater in trials (OSTI abstract); low end A"),
 farm=I(800,2000,4000,800,"A: irrigated desert farm with seawater, per ha-year, all in"),
 bury=I(8,20,45,8,"A: harvest haul and dry burial per dry t"),
 netf=I(.5,.75,.9,.9,"A: pumping power and farm inputs"),
 stay=I(.5,.8,.95,.95,"A"),
 mrv=I(6,11,22,6,"N"),
 oh=I(1.08,1.15,1.25,1.08,"A"))
L25_C = dict(refuse=[(.7,"A: coast, water and burial permits")], fail=[(.5,"A: trial yields hold on a large farm without salting the ground water")])

# key, name, fn, inputs, chances, study USD, class, removal statement, site, tonnes a year at success
CELLS = [
 ("U09","earlier, cooler savanna fires",u09,U09,U09_C,500e3,"C","removal (dead wood and trees); avoided fire gases excluded","real programme (ALFA, Arnhem Land); new 1 Mha is a paper deployment"),
 ("V11","grazing herds on cold grassland",v11,V11,V11_C,500e3,"C","removal (soil only); avoided permafrost thaw excluded","Pleistocene Park, Russia, 80 km2 design"),
 ("U28","barn air over waste lime",u28,U28,U28_C,5e3,"A","removal (breathed-out CO2 came from crops)","PAPER CASE"),
 ("B04","clay on plankton blooms",b04,B04,B04_C,1e6,"B","removal only if sinking is added","PAPER CASE"),
 ("Z01","iron-salt aerosol",z01,Z01,Z01_C,1e6,"B","removal only if sinking is added","PAPER CASE"),
 ("O03","artificial downwelling",o03,O03,O03_C,1e6,"C","removal only if air refills the water","PAPER CASE"),
 ("O05","air capture into deep ocean",o05,O05,O05_C,2e6,"B","removal","PAPER CASE"),
 ("M07","sorbent on LNG cold",air,M07,M07_C,1e6,"A","removal","PAPER CASE"),
 ("M12","light-swing sorbent",air,M12,M12_C,1e6,"A","removal","PAPER CASE"),
 ("L11","hydrochar buried",l11,L11,L11_C,500e3,"B","removal","PAPER CASE"),
 ("L07","salt-dried biomass buried",l07,L07,L07_C,500e3,"B (authors claim more)","removal","PAPER CASE"),
 ("L25","seawater halophytes buried",l25,L25,L25_C,500e3,"unproven","removal","PAPER CASE (yield trial in Mexico)"),
]
# tonnes a year (PV-equivalent yearly for class C) for one deployment, used to scale study money
TYPICAL = {"B04":1e5,"Z01":1e5,"O03":1e5,"O05":1e5,"M07":1e5,"M12":1e4,"L11":5e4,"L07":5e4,"L25":2e4}

def scaled(key, fn, x):
    c, t = fn(x)
    if key in TYPICAL:                       # per-unit models: scale to a deployment
        q = TYPICAL[key] / t
        return c * q, t * q
    return c, t

def point(key, fn, inp, which):
    x = {k: (v[3] if which == "floor" else v[1]) for k, v in inp.items()}
    c, t = scaled(key, fn, x)
    return c / t if t > 0 else math.inf

def simulate(key, fn, inp, ch, study, over=None, shift=None, dist=None):
    rng = random.Random(SEED)
    over, shift = over or {}, shift or {}
    inp = {**inp, **(dist or {})}
    stages = [("refuse", i, p) for i, (p, _) in enumerate(ch["refuse"])] + [("fail", i, p) for i, (p, _) in enumerate(ch["fail"])]
    yearly = key in TYPICAL or key == "U28"
    study_cost = study / ann(20) if yearly else study          # PV models take study money once
    C = T = 0.0; per = []; Tok = 0.0; nok = 0
    for _ in range(N):
        x = {k: rng.triangular(v[0], v[2], v[1]) * shift.get(k, 1.0) for k, v in inp.items()}
        good = {(s, i): rng.random() < over.get((s, i), p) for s, i, p in stages}
        if not all(g for (s, i), g in good.items() if s == "refuse"):
            c, t = study_cost, 0.0
        else:
            c, t = scaled(key, fn, x)
            c += study_cost
            if not all(g for (s, i), g in good.items() if s == "fail"):
                t = 0.0
            else:
                Tok += t; nok += 1
        C += c; T += t
        per.append(c / t if t > 0 else math.inf)
    per.sort()
    return dict(expected=C / T if T > 0 else math.inf, median=per[N // 2], p10=per[N // 10], p90=per[9 * N // 10],
                none=sum(1 for v in per if v == math.inf) / N, s20=sum(1 for v in per if v <= 20) / N,
                s50=sum(1 for v in per if v <= 50) / N, s100=sum(1 for v in per if v <= 100) / N,
                tonnes=T / N, tonnes_ok=Tok / max(nok, 1))

def f(v):
    if v == math.inf: return "no removal"
    if v == 0: return "0"
    d = 2 - int(math.floor(math.log10(abs(v))))
    r = round(v, d)
    return str(int(r)) if r >= 100 or r == int(r) else str(r)

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)

def main():
    inputs, results, ledger, sens = [], [], [], []
    for key, name, fn, inp, ch, study, cls, kind, site in CELLS:
        for k, v in inp.items():
            inputs.append([key, k, v[0], v[1], v[2], v[3], v[4]])
        for s in ("refuse", "fail"):
            for p, why in ch[s]:
                inputs.append([key, "chance: " + ("passes before building" if s == "refuse" else "succeeds after spending"), "", p, "", "", why])
        fl, ce = point(key, fn, inp, "floor"), point(key, fn, inp, "central")
        m = simulate(key, fn, inp, ch, study)
        ok = simulate(key, fn, inp, {s: [(1.0, w) for _, w in ch[s]] for s in ch}, study)
        tpy = m["tonnes"] / (ann(30) if key in ("U09", "V11") else 1)
        results.append([key, name, f(fl), f(ce), f(ok["expected"]), f(m["expected"]), f(m["median"]), f(m["p10"]), f(m["p90"]),
                        f(m["none"]), f(m["s20"]), f(m["s50"]), f(m["s100"]), f(tpy), cls, kind, site])
        ledger.append(["cells_e20/" + key, "expected (E20) " + name, "AI desk model", 2025, "", "", f(m["expected"]), f(m["p10"]),
                       cls, f(tpy / 1e6), "capital, operation, materials, storage or upkeep, checking, registry, refusals and failures",
                       ("PAPER CASE: " if site.startswith("PAPER") or key == "U09" else "") + "no measured removal at any site; chances judged; " + site,
                       "see README", "sources.csv", "A"])
    # two cells already priced by checked sibling notes
    for key, name, fl, ce, ex, cls, site in (("L08", "land biomass sunk in airless basins", "34", "115", "256", "unproven (256 read as B; 344 as A)", "anoxic_e20: research permit only"),
                                             ("N24", "heated serpentine left in air", "96", "1480", "1650-2030", "A", "serpentine_e20: announced project, Quebec")):
        results.append([key, name, fl, ce, "", ex, "", "", "", "", "0", "0", "", "", cls, "removal (N: sibling note, not recomputed)", site])
    # what carries U09
    base = [("as modeled", {}, {}), ("certainly additional", {("fail", 0): 1.0}, {}), ("additional with chance 0.3", {("fail", 0): .3}, {}),
            ("sink real with chance 0.5", {("fail", 1): .5}, {}), ("dead-matter sink half as large", {}, {"ratio": .5}),
            ("burning paid for ever, sink counted to year 30", {}, {"ops": 1 / R / ann(30), "pay": 1 / R / ann(30)}),
            ("dead-matter sink as the published model has it", {}, {}, dict(ratio=I(1,3.5,3.5,3.5,""))),
            ("no change on land outside projects", {}, {}, dict(drift=I(0,0,0,0,""))),
            ("no tree growth", {}, {"live": 0.0}),
            ("test 1: sink measured and found real", {("fail", 1): 1.0}, {}), ("test 2: area shown unenrollable without this money", {("fail", 0): 1.0}, {}),
            ("both tests pass", {("fail", 0): 1.0, ("fail", 1): 1.0}, {}), ("running cost and payment three times", {}, {"ops": 3.0, "pay": 3.0}),
            ("all four adverse", {("fail", 0): .3, ("fail", 1): .5}, {"ratio": .5, "ops": 3.0, "pay": 3.0})]
    u = CELLS[0]
    for label, over, shift, *rest in base:
        m = simulate(u[0], u[2], u[3], u[4], u[5], over, shift, rest[0] if rest else None)
        sens.append(["U09", label, f(m["expected"]), f(m["none"]), f(m["s20"])])
    # avoided emissions, reported apart, never counted as removal
    a = (U09["ops"][1] + U09["pay"][1]) * U09["oh"][1] / U09["abate"][1]
    sens.append(["U09", "avoidance only: running cost per t of avoided methane and N2O (not removal)", f(a), "", ""])
    v = KM * (V11["intro"][1] * ann(10) / 10 + V11["run"][1] * (ann(30) - ann(10))) * V11["oh"][1] / (KM * 100 * 11 * ann(30))
    sens.append(["V11", "avoidance only: cost per t of permafrost carbon claimed as kept frozen, 11 t CO2/ha/y (not removal)", f(v), "", ""])
    write("inputs.csv", ["cell", "input", "low", "mode", "high", "favorable_end", "tag_and_reason"], inputs)
    write("results.csv", ["cell", "name", "floor", "central", "expected_if_allowed_and_works", "expected_E20", "median", "p10", "p90",
                          "share_no_removal", "share_le_20", "share_le_50", "share_le_100", "expected_net_t_per_yr", "class", "removal_or_avoidance", "site"], results)
    write("sensitivity.csv", ["cell", "case", "expected_or_cost", "share_no_removal", "share_le_20"], sens)
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
                         "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
                         "binding_constraint", "source_keys", "tag"], ledger)
    for r in results: print(r[:14])
    for r in sens: print(r)

if __name__ == "__main__":
    main()
