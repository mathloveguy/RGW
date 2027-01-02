#!/usr/bin/env python3
"""Lime fired with its CO2 stored, then spread at sea: stable-state 20 % footing (S20).
Standard library only, deterministic, no network. 2025 USD per net tonne of CO2 from air, class A."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); N = 200000; SEED = 20261231
def out(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
def sf(x, n=3):
    if isinstance(x, str): return x
    if x is None or math.isinf(x): return "no net removal"
    return float("%.*g" % (n, x)) if abs(x) < 1000 else int(float("%.*g" % (n, x)))
EUR = 1.13                                   # USD per EUR, 2025 [A]
ALK = 2 * 1000 / 56.08                       # kmol alkalinity per t CaO
CO2 = ALK * .04401                           # t CO2 per t CaO at 1 mol per mol alkalinity
PROC = 44.01 / 56.08                         # t CO2 from the stone per t CaO
SHIP_H = 11250 / 24 + 1.41 * 450             # $ per ship hour: hire and fuel [S Kowalczyk 2024]
FUEL_C = 1.41 * 3.15                         # t CO2 per ship hour [D on S]
CRF = .0897                                  # 7.5 %, 25 years
ANN = .085                                   # assumed annuity behind the lime study's yearly plant cost [A]
CPU = 16 * EUR / ANN * (500 / 240) ** -.4    # CO2 purification, scaled from 240,000 to 500,000 t a year [D on S]
OXY = (8 + 19.5) * EUR / ANN * (1000 / 240) ** -.4   # air separation and purification for a gas-fired kiln [D on S]
KLO, KHI = 13.7 * EUR / ANN, 31 / .0505      # electric kiln, $ per yearly t: two studies [D on S, A]
# low, central, high; tag; note
COMMON = {
 "precip": ((0., .03, .30), "S range, A point", "share of the added alkalinity that ends as carbonate; none at +250, runaway at +500 micromol per kg (Moras, laboratory)"),
 "sink":   ((0., .03, .10), "A", "lime that sinks undissolved"),
 "credit": ((.70, .90, .98), "A", "share of the modelled uptake a verifier credits; uptake cannot be measured at sea"),
 "delay":  ((.5, 1.5, 4.), "S range, A point", "mean years until the CO2 is taken up; most sites level off in 3-4 years (He and Tyka)"),
 "rate":   ((30., 60., 180.), "S ends, A point", "t of hydrated lime spread per ship hour: 30 (Kowalczyk), 180 for new ships (Caserini)"),
 "output": ((.72, .90, .97), "A", "share of design output"),
 "capf":   ((.8, 1.1, 1.8), "N, A", "plant cost against plan"),
 "om":     ((.025, .035, .05), "A", "upkeep, share of plant cost a year"),
 "mrv":    ((6., 12., 30.), "N, A", "measuring, registry and verifier, $ per t CO2"),
 "shipf":  ((.8, 1., 1.6), "A", "ship cost against the source's day rate"),
}
SITE = {
 "IS": dict(name="Iceland: electric kiln, basalt store, lime carried to waters west of Ireland", place="Straumsvik or Helguvik, Iceland", sit="iceland", C0=919., q=.5,
   eff=((.50, .60, .75), "S range, A point", "Teske, Irish coast: 0.40-0.65 across methods, about 0.6 at the looser ones; He and Tyka 0.65-0.80 at most sites"), stone=((15., 22.6, 32.), "S point, A range", "EUR 20 a tonne (Mitraki, Table 4); imported"),
   kwh=((1.15, 1.30, 1.50), "S 1.151 kiln, A rest", "MWh per t lime with gas handling and slaking"), pel=((34., 40., 60.), "S 31.1 before transmission, A transmission", "Landsvirkjun 2025"), fuel=((0., 0., 0.), "-", "none"), fc=0.,
   cap=((KLO + 100, 300 + 100, KHI + 100), "D on S, A", "electric kiln $182-614, central 300; water dissolving, slaker and quay 100"), capt=((.88, .93, .97), "S", "90 % and 95 % in two studies"),
   sto=((10., 18., 40.), "N, A", "iceland_s20; its EUR 20 chain cost is from a search summary"), staff=((8., 14., 24.), "A", "per t lime"), grid=((.01, .02, .04), "N", "t per MWh"), trans=.05, far=2400.),
 "QC": dict(name="Quebec: electric kiln at a tidewater quarry, CO2 shipped to a store not yet found", place="Port-Daniel, Quebec", sit="quebec", C0=1010., q=.5,
   eff=((.50, .70, .80), "S range, A point", "0.65-0.80 at most sites (He and Tyka); low end A"), stone=((6., 10., 16.), "A", "own quarry"),
   kwh=((1.35, 1.445, 1.65), "S 1.395, A rest", "with CO2 purification and liquefaction (Mitraki)"), pel=((38., 41., 52.), "S, D", "Rate L, 5.446 Canadian cents at full load"), fuel=((0., 0., 0.), "-", "none"), fc=0.,
   cap=((KLO + CPU + 60, 300 + CPU + 60, KHI + CPU + 60), "D on S, A", "electric kiln, CO2 purification, slaker and quay 60"), capt=((.88, .93, .97), "S", "as Iceland"),
   sto=((25., 60., 150.), "N, A", "cold_wind_t3; no permitted store found"), staff=((8., 14., 24.), "A", "per t lime"), grid=((.002, .01, .03), "A", "hydropower"), trans=.03, far=600.),
 "K60": dict(name="Korea: idle cement kilns refitted for oxygen firing, store at $60 (none exists)", place="Samcheok, Korea", sit="korea", C0=969., q=1.,
   eff=((.50, .70, .80), "S range, A point", "no model found for the East Sea"), stone=((5., 8., 13.), "A", "own quarry"),
   kwh=((.45, .53, .65), "S, D", "oxygen 0.06-0.07, purification 0.30-0.44 (Mitraki), works 0.07 [A]"), pel=((110., 128., 140.), "N", "korea_t3"), fuel=((17., 20.3, 27.), "A", "4.5 GJ of coal at $4.5"), fc=4.5 * .095,
   cap=((OXY * .7 + 50, OXY + 50, OXY * 1.6 + 50), "D on S, A", "air separation and purification, kiln sealing 50"), capt=((.85, .90, .95), "S", "about 90 %"),
   sto=((30., 60., 100.), "N", "korea_s20 hub"), staff=((10., 18., 28.), "A", "per t lime, with works upkeep"), grid=((.25, .42, .46), "A", "t per MWh"), trans=.03, far=200.),
}
SITE["ISL"] = dict(SITE["IS"], name="Iceland: same, lime released at Iceland", eff=((.24, .36, .70), "S range, A point", "Teske: 0.20-0.45 across methods (one extreme 0.03); high end 0.7 A"), far=0.)
SITE["K110"] = dict(SITE["K60"], name="Korea: same, store at $110", sto=((65., 110., 190.), "N", "korea_t3's price; high end about shipping abroad"))
SITE["NO"] = dict(SITE["QC"], name="Norway, for reconciling only: gas-fired oxygen kiln, store at $80", place="West coast of Norway", sit="norway", C0=799., eff=((.50, .70, .80), "S range, A point", "0.65-0.80; a coastal model gives 0.31-0.59 for Norway and Sweden"), stone=((8., 12., 20.), "A", ""),
   kwh=((.45, .53, .65), "S, D", "as Korea"), pel=((45., 60., 80.), "A", ""), fuel=((23., 30.4, 42.), "S", "3.8 GJ at $8 (Mitraki; Kowalczyk)"), fc=3.8 * .0561,
   cap=((KLO * .8 + OXY * 1.32, 200 + OXY * 1.32, 400 + OXY * 1.32), "D on S, A", "gas kiln 200, air separation and purification"), sto=((50., 80., 120.), "N, A", "after the earlier rough figure"), capt=((.88, .93, .97), "S", ""), grid=((.01, .02, .04), "N", ""))
KEYS = ["eff", "precip", "sink", "credit", "delay", "rate", "output", "capf", "om", "mrv", "shipf", "stone", "kwh", "pel", "fuel", "cap", "capt", "sto", "staff", "grid"]
LINES = ["stone", "power and fuel", "plant", "upkeep", "staff", "CO2 store", "ship", "measuring"]
def calc(s, v, close=1.):
    """costs per t CaO by line, credited and physical net t per t CaO; close = share of 25 years run"""
    hyd = 74.09 / 56.08; made = PROC + s["fc"]; hours = hyd / v["rate"] + hyd * s["far"] / 25 / 63750
    gross = CO2 * v["eff"] * (1 - .41 * v["precip"]) * (1 - v["sink"])
    # lime that ends as carbonate still holds half a mole of CO2 per mole of alkalinity: loss 1 - 0.5/0.85 = 0.41 of its uptake
    leak = made * (1 - v["capt"]) + v["kwh"] * v["grid"] + s["trans"] + hours * FUEL_C
    wait = math.exp(-.075 * v["delay"]); phys = gross - leak; cred = gross * v["credit"] * wait - leak
    K = v["cap"] * v["capf"] * 1.085 / v["output"]
    c = [1.86 * v["stone"], v["kwh"] * v["pel"] + v["fuel"], K * CRF / close, K * v["om"], v["staff"] / v["output"], made * v["capt"] * v["sto"], hours * SHIP_H * v["shipf"], v["mrv"] * gross]
    return c, cred, phys, made * v["capt"]
def central(s): return {k: (s[k] if k in s else COMMON[k])[0][1] for k in KEYS}
def works(s, **kw):                          # (b): central values, everything credited, design output and plan cost
    v = central(s); v.update(credit=1., output=.95, capf=1.); v.update(kw); return calc(s, v)
def draws(s, n=N, on=None, seed=SEED, fix=None, disc=False):
    r = random.Random(seed); b = central(s); b.update(credit=1., output=.95, capf=1.); tot = [0.] * 8; W = P = S = H = 0.; neg = 0
    for _ in range(n):
        v = {}
        for k in KEYS:
            a, m, z = (s[k] if k in s else COMMON[k])[0]; x = r.triangular(a, z, m) if z > a else a
            v[k] = x if on is None or k in on else b[k]
        y = r.expovariate(.02); cl = min(y, 25.) / 25
        if disc: cl = (1 - math.exp(-math.log(1.075) * min(y, 25.))) / (1 - math.exp(-math.log(1.075) * 25))
        if on is not None and "closure" not in on: cl = 1.
        if fix: v.update(fix)
        c, cr, ph, st = calc(s, v); k_ = c[2]; o = v["output"]; c = [x * cl * o for x in c]; c[2] = k_ * o; cl *= o; H += cl     # plant is paid for whether or not it runs on
        for i in range(8): tot[i] += c[i]
        W += cl * cr; P += cl * ph; S += cl * st; neg += cr <= 0
    return sum(tot) / W, [x / W for x in tot], W / n, W / H, S / W, neg / n
NEVER = {"IS": 1 - .35 * .6 * .85, "ISL": 1 - .35 * .6 * .85, "QC": 1 - .35 * .6 * .85 * .5, "K60": 1 - .35 * .6 * .85 * .5, "K110": 1 - .35 * .6 * .85 * .5, "NO": 1 - .35 * .6 * .9}
ROAD = 150e6; SITES = 5
ratios, led, res, lines = [], [], [], []; R = {}
for k, s in SITE.items():
    C0 = s["C0"]; c, n, ph, st = works(s); b = sum(c) / n; ex, el, w, p, sw, neg = draws(s)   # w: credited t per t of design lime a year; p: per t of lime made
    nowait = sum(c) / works(s, delay=0.)[1]
    f = calc(s, dict(central(s), eff=.85, precip=0., sink=0., credit=1., delay=0., rate=180., output=1., capf=1., om=.02, mrv=2., shipf=.8, stone=6., kwh=.9 if s["fc"] == 0 else .4, pel=(s["pel"])[0][0], fuel=s["fuel"][0][0], cap=s["cap"][0][0], capt=.97, sto=s["sto"][0][0], staff=s["staff"][0][0]))
    fl = sum(f[0]) / f[1]; t = s["q"] * 1e6 * ph * .95; tc = s["q"] * 1e6 * w; q = NEVER[k]; d = ex + ROAD / (1 - q) / (SITES * 25 * tc)
    fp = draws(s, 50000, fix={"capf": 1.9, "output": .65})[0]
    R[k] = (b, ex, d, fl, t, tc, sw, fp); tg = .2 * C0
    lines += [(k, LINES[i], sf(c[i]), sf(c[i] / n), sf(el[i])) for i in range(8)] + [(k, "TOTAL", sf(sum(c)), sf(b), sf(ex))]
    res.append((k, s["name"], C0, sf(tg), sf(fl), sf(b), sf(nowait), sf(ex), sf(d), sf(fp), sf(100 * b / C0), sf(100 * ex / C0), sf(100 * d / C0), sf(st / n), sf(sw), sf(ph), sf(n), sf(p), sf(t), sf(tc), sf(100 * neg)))
    lim = {"I": "uptake at sea, cost of spreading, no operating permit", "Q": "no CO2 store, uptake at sea, no operating permit", "K": "no CO2 store, grid power, no operating permit", "N": "storage price, no operating permit"}[k[0]]
    fr = lambda x: "%.3f" % (x / C0); nm = s["name"] + " [research only today]"
    if k != "NO":
        ratios.append((s["sit"], s["place"], "A", int(C0), sf(tg), nm, "5 sites of 0.5-1 Mt of lime a year with 10 years of record", sf(fl), sf(b), sf(ex), sf(d), sf(q), sf(fp), fr(fl), fr(b), fr(ex), fr(d), "yes" if ex <= tg else "no", "yes" if d <= tg else "no", sf(tc), lim))
        for var, x in (("current cost (T3)", C0), ("floor (T3)", fl), ("if it works (T3)", b), ("steady expected (S20)", ex), ("expected (E20)", d)):
            led.append(("limesea (S20): " + nm, var, "AI calculation", 2025, "", "", sf(x), sf(fl), "A", "" if x == C0 else sf(tc / 1e6), "machine in the same place, as designed" if x == C0 else "stone, power, fuel, plant at 7.5 %, upkeep, staff, CO2 store, ship, measuring, waiting, emissions", "" if x == C0 else ("PAPER CASE: " if x <= 100 else "") + "no operating permit, kiln quote or measured uptake; taxes, land", "" if x == C0 else lim, "sources.csv", "N" if x == C0 else "S,D,A,N"))
out("results.csv", "case design C0 target20 floor b_if_works b_wait_not_charged c_steady_expected d_with_road first_plant_expected b_pct c_pct d_pct kiln_CO2_stored_per_net_t_b kiln_CO2_stored_per_credited_t_c net_t_per_t_lime_undiscounted_b net_t_per_t_lime_b credited_t_per_t_lime_c net_t_per_y_b credited_t_per_y_c pct_draws_without_net_removal".split(), res)
out("lines.csv", "case line usd_per_t_lime_b usd_per_net_t_b usd_per_credited_t_c".split(), lines)
out("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","), ratios)
out("ledger.csv", "route variant evidence_class basis_year gross_cost_usd_per_t net_factor net_cost_usd_per_net_t lowest_credible_usd_per_net_t durability_class scale_mt_per_yr_at_that_cost items_included items_missing binding_constraint source_keys tag".split(), led)
# gap (b) to (c)
GR = [("uptake per mole", ["eff"]), ("carbonate precipitated or lime sunk", ["precip", "sink"]), ("uptake not credited", ["credit"]), ("slower uptake", ["delay"]), ("ship and spreading rate", ["rate", "shipf"]), ("output below design", ["output"]), ("plant cost and upkeep", ["cap", "capf", "om"]), ("power, fuel and stone", ["kwh", "pel", "fuel", "stone", "grid"]), ("CO2 store and capture", ["sto", "capt"]), ("staff and measuring", ["staff", "mrv"]), ("closure by order, 2 % a year", ["closure"])]
gap = []
for k in ("IS", "QC", "K60"):
    on = []; prev = R[k][0]; gap.append((k, "if it works", sf(prev), ""))
    for nme, ks in GR: on += ks; x = draws(SITE[k], 40000, on)[0]; gap.append((k, "+ " + nme, sf(x), sf(x - prev, 2))); prev = x
out("gap.csv", "case risk_added_40000_draws usd_per_net_t added".split(), gap)
# sensitivity of (c)
sen = []
def add(k, lab, x): sen.append((k, lab, sf(x), sf(100 * x / SITE[k]["C0"]), "yes" if x <= .2 * SITE[k]["C0"] else "no"))
for k in ("IS", "QC", "K60"):
    s = SITE[k]; E = lambda **f: draws(s, 50000, fix=f)[0]; add(k, "as ranked", R[k][1]); add(k, "everything credited", E(credit=1.)); add(k, "no precipitation or sinking", E(precip=0., sink=0.)); add(k, "both of these", E(credit=1., precip=0., sink=0.))
    add(k, "waiting not charged", E(delay=0.)); add(k, "uptake 0.80", E(eff=.8)); add(k, "ship costs nothing and burns nothing (shore outfall, upper bound)", E(rate=1e9)); add(k, "storage free", E(sto=0.)); add(k, "stone at $5", E(stone=5.)); add(k, "power at $20", E(pel=20.)); add(k, "electric kiln or refit at the low end, built to plan", E(cap=s["cap"][0][0], capf=1.))
    add(k, "uptake 0.80, all credited, nothing precipitated, waiting not charged", E(eff=.8, credit=1., precip=0., sink=0., delay=0.))
    add(k, "the same with free storage", E(eff=.8, credit=1., precip=0., sink=0., delay=0., sto=0.)); add(k, "the same with free storage and free ship", E(eff=.8, credit=1., precip=0., sink=0., delay=0., sto=0., rate=1e9))
add("IS", "no Irish leg: released at Iceland", R["ISL"][1])
# added by the independent check: the spreading-rate change undone, and closure weighted by discounted years
for k in ("IS", "QC", "K60"):
    old = COMMON["rate"]; COMMON["rate"] = ((30., 60., 100.),) + old[1:]; add(k, "check: fastest spreading 100 t an hour, as first run (200000 draws)", draws(SITE[k])[0]); COMMON["rate"] = old
    add(k, "check: share of life before closure discounted at 7.5 % (200000 draws)", draws(SITE[k], disc=True)[0])
out("sensitivity.csv", "case change c_usd_per_net_t pct_of_C0 at_or_below_20pct".split(), sen)
# storage price that would meet the target
need = []
for k in ("IS", "QC", "K60"):
    s = SITE[k]; tg = .2 * s["C0"]
    for lab, g in (("(b) if it works", lambda p: sum(works(s, sto=p)[0]) / works(s, sto=p)[1]), ("(c) steady-state expected", lambda p: draws(s, 30000, fix={"sto": p})[0])):
        z, h = g(0.), g(100.); need.append((k, lab, sf(z), sf((h - z) / 100), sf((tg - z) / ((h - z) / 100)) if tg > z else "none: misses with free storage"))
out("need.csv", "case figure cost_with_free_storage added_per_dollar_of_storage storage_price_that_meets_20pct".split(), need)
# budget stated first against result
B = {"IS": (25, 45, 40, 15, 19, 15, 15), "QC": (15, 55, 40, 17, 35, 15, 15), "K60": (13, 45, 25, 20, 45, 15, 15)}; bu = []
for k, bb in B.items():
    c, n = works(SITE[k])[:2]; c = [x / n for x in c]; e = draws(SITE[k], 50000)[1]; m = lambda c: [c[0], c[1], c[2] + c[3], c[4], c[5], c[6], c[7]]
    for a, x, y, z in zip(("stone", "power and fuel", "plant with upkeep", "staff", "CO2 store", "ship", "measuring"), bb, m(c), m(e)): bu.append((k, a, x, sf(y), sf(z)))
out("budget.csv", "case line budget_first if_works steady_expected".split(), bu)
# reconciling with Norway
NO = SITE["NO"]; rc = [("rough figure of another session: if it works / expected", "250 / 330"), ("this script with Norway's inputs, (b)", sf(R["NO"][0])), ("(b) with waiting not charged", sf(sum(works(NO)[0]) / works(NO, delay=0.)[1])), ("(b) at uptake 0.75, no waiting, no losses, as the published study", sf(sum(works(NO, eff=.75, delay=0., precip=0., sink=0.)[0]) / works(NO, eff=.75, delay=0., precip=0., sink=0.)[1])), ("the same with storage at $10", sf(sum(works(NO, eff=.75, delay=0., precip=0., sink=0., sto=10.)[0]) / works(NO, eff=.75, delay=0., precip=0., sink=0., sto=10.)[1])), ("published study, clean ships / fossil ships, best estimate", "161 / 195"), ("this script, (c)", sf(R["NO"][1]))]
out("reconcile.csv", ["step", "usd_per_net_t"], rc)
inp = [("all", k, *COMMON[k][0], COMMON[k][1], COMMON[k][2]) for k in COMMON]
for k, s in SITE.items(): inp += [(k, a, *(sf(x) for x in s[a][0]), s[a][1], s[a][2]) for a in ("eff", "stone", "kwh", "pel", "fuel", "cap", "capt", "sto", "staff", "grid")] + [(k, "chance never stable", "", sf(NEVER[k]), "", "A", "permit route 0.35 x uptake accepted 0.6 x kiln 0.85-0.9 x store 0.5 where none exists"), (k, "distance carried, km out and back", "", s["far"], "", "A", "")]
inp += [("all", "ship hour, $", "", sf(SHIP_H), "", "D on S", "hire $11,250 a day, fuel 1.41 t an hour at $450"), ("all", "road to the stable state, $M", "", 150, "", "A", "trials, pilots and first record, over five sites")]
out("inputs.csv", "case input low central high tag note".split(), inp)
mol = .25e-3; ck = [("t CO2 per t lime at 1 mol per mol", sf(CO2)), ("t CO2 from stone per t lime", sf(PROC)), ("t seawater to dilute one t of lime to +250 micromol per kg", sf(ALK * 1000 / mol / 1000)), ("wake cross-section needed at 60 t an hour and 25 km an hour, m2", sf(60 / 25e3 * 2 * 1e6 / 74.09 / mol / 1000 * 1000 / 1025 * 1000 / 1000)), ("ship $ per t lime at 60 t an hour", sf(74.09 / 56.08 / 60 * SHIP_H)), ("ship t CO2 per t lime at 60 t an hour", sf(74.09 / 56.08 / 60 * FUEL_C)), ("CO2 purification, $ per yearly t lime", sf(CPU)), ("air separation and purification, same", sf(OXY)), ("electric kiln low and high, same", "%s to %s" % (sf(KLO), sf(KHI))), ("Rate L in US dollars per MWh at 0.72", sf(54.46 * .72)), ("power, TWh a year for 0.5 Mt lime, Iceland", .65)]
out("checks.csv", ["quantity", "value"], ck)
