#!/usr/bin/env python3
"""Cost per net tonne of CO2 for ocean phosphorus and nitrogen fertilization and artificial upwelling.

Stdlib only, no network, deterministic. Writes factors.csv, ledger.csv, results.csv,
sensitivity.csv, sources.csv beside this file and prints every README number.
Basis: one fertilized km2 per application; 2025 USD. Factor logic adapted from ../iron.py.
Tags: [S] opened source, [D] derived, [A] assumed, [U] unverified.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
C, N, P, CO2 = 12.011, 14.007, 30.974, 44.0 / 12.0
P_IN_P2O5 = 2 * P / (2 * P + 5 * 15.999)
INF = math.inf

def out(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def show(t): print("\n== " + t)
def usd(x): return "no net removal" if x == INF else (f"{x:,.2f}" if x < 20 else f"{x:,.0f}")

# ------------------------------------------------ 1. nutrient prices
# World Bank Pink Sheet, nominal and real-2010 $/t [S]
NOM = {"TSP": 577.61, "DAP": 685.22, "urea": 422.65, "rock": 152.5}          # 2025
REAL = {"TSP": {2014: 352.88, 2015: 385.81, 2016: 308.70, 2017: 291.09, 2018: 340.40, 2019: 296.08, 2020: 270.72,
                2021: 491.94, 2022: 609.66, 2023: 420.87, 2024: 412.30, 2025: 497.51},
        "urea": {2014: 284.93, 2015: 283.98, 2016: 206.45, 2017: 219.83, 2018: 244.89, 2019: 246.56, 2020: 234.01,
                 2021: 441.68, 2022: 596.01, 2023: 313.76, 2024: 293.89, 2025: 364.04}}
DEF = {k: NOM[k] / REAL[k][2025] for k in REAL}                              # 2010 to 2025 dollars [D]
TSP_P = 0.46 * P_IN_P2O5; DAP_P = 0.46 * P_IN_P2O5; ROCK_P = 0.30 * P_IN_P2O5  # grades [A], trade standard
price = {}
price["TSP 2025"] = NOM["TSP"] / TSP_P
price["TSP cheapest year 2014-25"] = min(REAL["TSP"].values()) * DEF["TSP"] / TSP_P
price["TSP mean 2014-25"] = sum(REAL["TSP"].values()) / 12 * DEF["TSP"] / TSP_P
urea_n = NOM["urea"] / 0.46
urea_n_min = min(REAL["urea"].values()) * DEF["urea"] / 0.46
price["DAP 2025 less N value"] = (NOM["DAP"] - 0.18 * urea_n) / DAP_P
price["Phosphoric acid, India, Q1 2025"] = 1055 * P_IN_P2O5 ** -1
price["Phosphate rock 2025 (hardly dissolves)"] = NOM["rock"] / ROCK_P
show("Price of phosphorus, $/t P")
kg106 = P / (106 * C * CO2) * 1000
for k, v in price.items():
    print(f"{k:42s} {v:6.0f}  -> ${v*kg106/1000:5.2f}/t CO2 at C:P 106, ${v*kg106/1000*106/300:5.2f} at 300, 100% efficiency")
print(f"P per t CO2 at C:P 106: {kg106:.2f} kg;  urea N ${urea_n:.0f}/t N (2025), ${urea_n_min:.0f} (cheapest year)")

# ------------------------------------------------ 2. phosphate with nitrogen fixers
SSP_CO2 = 0.216 / 0.088                                   # t CO2e per t P [S via Harrison 2017]
FEEP = 20_000 * P / 119.98 / 25                            # kg P/km2, FeeP field dose [D from S]
FE_COST = {"lo": 1750, "hi": 3000}                         # $/t Fe, from ../iron.py
def fe_usd_per_tco2(ratio, p): return 55.845 / C / ratio * p / CO2

F = [ # name, key, best, defensible, central, worst, source, tag
 ("C:P of exported matter, mol/mol", "cp", 195, 177, 137, 106, "martiny2013 gyres 195, warm upwelling 137; quay2021 subtropical export 177; Redfield 106", "S"),
 ("Air CO2 uptake per unit of carbon the added P could fix once", "eff", .78, 59/96, 49/96, 41.8/96, "matear2004: run G maximum; run D, C (to 2200), C (to 2080) cumulative over 96 Gt C", "S/D"),
 ("Share of added P for which nitrogen fixers supply the nitrogen", "nfix", 1.0, 1.0, 0.5, 0.33, "nutgenie preprint: total uptake +41% for +125% P and Fe = 0.33; central and best assumed", "D/A"),
 ("N2O, share of CO2 uptake", "n2o", .02, .05, .14, .20, "best and defensible from ../iron.py (share of exported carbon, favorable); matear2004: 0.08-0.12 of about 0.6 Gt C/yr", "S/D"),
 ("P price, $/t P", "pp", price["TSP cheapest year 2014-25"], price["TSP mean 2014-25"], price["TSP 2025"], price["TSP 2025"], "worldbank; triple superphosphate", "S/D"),
 ("Ocean freight, $/t TSP", "fr", 20, 35, 50, 100, "assumed; Argus 2021 excerpt $49-61 [U]", "A"),
 ("P dose, kg/km2", "dose", 1239, FEEP, FEEP, FEEP / 2, "vahine 0.8 umol/L over 50 m; feep2007 20 t salt on 25 km2; half of that", "D/A"),
 ("Ship and spreading, $/km2", "ops", 54.6, 103.6, 103.6, 203.0, "../iron.py (Bach 2023 x 1.40)", "S/A"),
 ("Iron co-addition, $/t CO2 taken up", "fe", 0.0, fe_usd_per_tco2(5620, 1750), fe_usd_per_tco2(5620, 3000), 5 * fe_usd_per_tco2(5620, 3000), "../iron.py C:Fe 5,620; worst x5 because modeled export is 5 x uptake (245/49)", "D/A"),
 ("MRV, $/km2", "mrv", 2.12, 16.5, 16.5, 113.4, "../iron.py", "D/A"),
 ("Registry fee, $/t", "reg", .23, 3.0, 3.0, 8.0, "../../mrv", "S"),
 ("Overhead on ship and MRV", "ovh", .10, .25, .25, .40, "assumed; not applied to phosphate, which favors the route", "A"),
]
NAMES = ["best", "defensible", "central", "worst"]
case = {n: {f[1]: f[2 + i] for f in F} for i, n in enumerate(NAMES)}

def phos(cp, eff, nfix, n2o, pp, fr, dose, ops, fe, mrv, reg, ovh, fuel=0.01):
    gross = dose / 1000 / P * cp * C * CO2 * eff * nfix    # t CO2/km2 from the air
    net = gross * (1 - n2o) - dose / 1000 * SSP_CO2 - fuel * CO2
    lines = {"phosphate": dose / 1000 * pp, "freight": dose / 1000 / TSP_P * fr, "ship": ops * (1 + ovh),
             "iron": fe * gross, "MRV": mrv * (1 + ovh), "registry": reg * max(net, 0)}
    c = sum(lines.values())
    return dict(gross=gross, net=net, cost=c, usd=c / net if net > 0 else INF,
                lines={k: v / net for k, v in lines.items()} if net > 0 else {}, factor=net / gross)

res = []; R = {}
def rec(tag, label, r):
    R[tag] = r; res.append([label, round(r["gross"], 2), round(r["net"], 2), round(r["factor"], 2), round(r["cost"], 1), usd(r["usd"])] +
                           [round(r["lines"].get(k, 0), 2) for k in ("phosphate", "freight", "ship", "iron", "MRV", "registry")])
    print(f"{label:58s} net {r['net']:7.2f} t/km2  ${usd(r['usd'])}/t   " + " ".join(f"{k} {v:.2f}" for k, v in r["lines"].items()))
show("Phosphate with nitrogen fixers")
for n in NAMES: rec(n, n, phos(**case[n]))
B, DF, M = case["best"], case["defensible"], case["central"]
rec("best2025", "stacked best at the 2025 price", phos(**{**B, "pp": price["TSP 2025"]}))
rec("rock", "stacked best if rock dissolved (it does not)", phos(**{**B, "pp": price["Phosphate rock 2025 (hardly dissolves)"]}))
rec("cp300", "stacked best with C:P 300", phos(**{**B, "cp": 300}))
rec("cp600", "stacked best with C:P 600 (P-starved culture)", phos(**{**B, "cp": 600}))
rec("nofe", "central, no iron added, whole-ocean response 0.06", phos(**{**M, "nfix": (16.3 / 15.1 - 1) / 1.25, "fe": 0}))
deep1 = phos(**{**M, "eff": 10 ** -0.96}); rec("deep", "central, single pass below 1,000 m only", deep1)

# C:P check (second session). 355 = North Atlantic gyre value of Teng 2014, seen only in search excerpts [U].
show("Regional export C:P 355, and what added phosphate does to particle C:P")
T = {**B, "cp": 355}
rec("t355", "stacked best with C:P 355 [U], unchanged by the added P", phos(**T))
rec("t355cum", "same, cumulative uptake 0.615 instead of peak 0.78", phos(**{**T, "eff": 59 / 96}))
rec("t355dose", "same as C:P 355 stacked best, FeeP dose", phos(**{**T, "dose": FEEP}))
rec("t355_2025", "same as C:P 355 stacked best, 2025 price", phos(**{**T, "pp": price["TSP 2025"]}))
rec("t355def", "best defensible with C:P 355 [U]", phos(**{**DF, "cp": 355}))
# Kwon et al. 2022, station ALOHA, molar P:C in per mil = a * PO4 (umol/kg) + b [S]
KW = {"sinking": (17.2, 3.9), "suspended": (12.2, 5.8)}
cp_at = lambda k, po4: 1000 / (KW[k][0] * po4 + KW[k][1])
for po4 in (0, 0.05, 0.2, 0.5):
    print(f"  PO4 {po4:.2f}: C:P sinking {cp_at('sinking', po4):.0f}, suspended {cp_at('suspended', po4):.0f}")
for po4 in (0.05, 0.2):
    rec(f"kw{po4}", f"stacked best with C:P {cp_at('sinking', po4):.0f} (sinking fit, PO4 {po4})", phos(**{**B, "cp": cp_at("sinking", po4)}))
rec("fe10", "central with 10 x iron (diazotroph demand) [A]", phos(**{**M, "fe": 10 * M["fe"]}))

show("Carbon needed per added phosphorus for the phosphate alone to cost $5/t")
for k in ("TSP 2025", "TSP mean 2014-25", "TSP cheapest year 2014-25"):
    print(f"{k:28s} {price[k]/5/1e6*P/(C*CO2)*1e6:.0f} mol C net from the air per mol P")
for n in NAMES:
    r = R[n]; print(f"  delivered in {n:10s} {r['net']/CO2/C/(case[n]['dose']/1000/P):.0f}")
def cp_needed(**kw):                                      # C:P at which the total reaches $5/t
    lo, hi = 50.0, 5000.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if phos(**{**kw, "cp": mid})["usd"] > 5 else (lo, mid)
    return hi
print(f"C:P needed for $5 all-in: other factors best {cp_needed(**B):.0f}; best at 2025 price {cp_needed(**{**B, 'pp': price['TSP 2025']}):.0f}; "
      f"best defensible {cp_needed(**DF):.0f}")
print(f"central with 2025 phosphoric acid price: ${phos(**{**M, 'pp': price['Phosphoric acid, India, Q1 2025']})['usd']:.0f}/t")
print(f"model response to +125% inputs: P {16.3/15.1-1:.0%}, P+Fe {21.3/15.1-1:.0%}; per unit {(16.3/15.1-1)/1.25:.2f}, {(21.3/15.1-1)/1.25:.2f}")
print(f"FeeP dose {FEEP:.0f} kg P/km2; P for 1 Gt CO2/yr net, central {FEEP/R['central']['net']:.1f} Mt P, against 28.8 Mt P mined a year")
print(f"uptake efficiencies, cumulative {49/96:.2f}, {59/96:.2f}; export/uptake {245/49:.1f}")

show("One factor at a time from the central case")
sens = []
for f in F:
    lo, hi = phos(**{**M, f[1]: f[2]})["usd"], phos(**{**M, f[1]: f[5]})["usd"]
    sens.append([f[0], lo, R["central"]["usd"], hi, R["central"]["usd"] / lo])
sens.sort(key=lambda s: -s[4])
for s in sens: print(f"{s[0]:64s} best ${usd(s[1])}  worst ${usd(s[3])}  gain x{s[4]:.2f}")
out("sensitivity.csv", ["factor", "usd_per_t_at_best", "usd_per_t_central", "usd_per_t_at_worst", "gain_central_over_best"],
    [[s[0], usd(s[1]), usd(s[2]), usd(s[3]), round(s[4], 2)] for s in sens])

# ------------------------------------------------ 3. nitrogen as urea
show("Nitrogen (urea) where excess phosphate exists")
def nitro(cn, eff, mfg, n2o, rob, pn, fr, areal, reg):
    per = cn * C / N * CO2                                 # t CO2 fixed per t N
    net = per * (eff * (1 - n2o) * (1 - rob) - mfg)
    nut, fre, other = pn / net, fr / 0.46 / net, areal / net
    return dict(per=per, net=net, usd=nut + fre + other + reg, nut=nut)
# ship and MRV per t N: a dose with the same carbon as the FeeP phosphate dose at Redfield
nd = FEEP / P * 16 * N / 1000                              # t N/km2
ar = {n: (case[n]["ops"] + case[n]["mrv"]) * (1 + case[n]["ovh"]) / nd for n in ("best", "central", "worst")}
Nc = {"best": nitro(195 / 28, .75, 0, 0, 0, urea_n_min, 20, ar["best"], .23),       # 0.75 is all-in, Lawrence 2014
      "central": nitro(106 / 16, 49 / 96, .165, .14, .07, urea_n, 50, ar["central"], 3),
      "worst": nitro(106 / 16, 41.8 / 96, .23, .20, .25, urea_n, 100, ar["worst"], 8)}
for k, r in Nc.items(): print(f"{k:8s} {r['per']:.1f} t CO2 fixed/t N, net {r['net']:.1f}; urea alone ${r['nut']:.0f}/t, total ${r['usd']:.0f}/t")
perfect = 106 / 16 * C / N * CO2
print(f"urea alone at 106:16 and 100% efficiency: ${urea_n/perfect:.1f}/t (2025), ${urea_n_min/perfect:.1f} (cheapest year)")
print(f"$20/t claim at 75% efficiency allows ${20*.75*perfect:.0f}/t N in all = urea at ${20*.75*perfect*.46:.0f}/t; "
      f"cheapest year was ${urea_n_min*.46:.0f} (2025 dollars)")
print(f"phosphorus used by the growth: {kg106:.1f} kg P per t CO2 fixed, worth ${kg106*price['TSP 2025']/1000:.0f}")

# ------------------------------------------------ 4. artificial upwelling
show("Artificial upwelling")
crf = lambda r, n: r / (1 - (1 + r) ** -n)
cap, cap_macro = 0.66, 0.85                                # t CO2/km2/yr at one pipe per km2, model maximum [S]
flow = 0.05 * 3.156e7
print(f"flow {flow/1e6:.2f} million m3/yr per pipe; at most {cap*1e6/flow:.2f} g CO2 per m3 lifted")
print(f"$5/t allows ${5*cap:.2f} a year per pipe = ${5*cap/crf(.075,10):.0f} of capital over 10 years, nothing else counted")
UP = {}
for c0 in (100, 1_000, 10_000, 100_000):
    UP[c0] = c0 * crf(.075, 10) / cap; print(f"pipe ${c0:>7,}: ${UP[c0]:,.0f}/t (10 years, 7.5%, best grid cell, capital only)")

# ------------------------------------------------ 5. files
out("results.csv", ["phosphate_case", "gross_tCO2_per_km2", "net_tCO2_per_km2", "net_factor", "cost_usd_per_km2", "usd_per_net_t",
                    "phosphate_per_t", "freight_per_t", "ship_per_t", "iron_per_t", "mrv_per_t", "registry_per_t"], res)
r3 = lambda x: round(x, 3) if isinstance(x, float) else x
fr = [["phosphate", f[0]] + [r3(x) for x in f[2:6]] + [f[6], f[7]] for f in F]
fr += [["nitrogen", "Net t CO2 per t N", r3(Nc["best"]["net"]), "", r3(Nc["central"]["net"]), r3(Nc["worst"]["net"]), "harrison2017 (0.75 all-in, manufacture 10-23%); matear2004; ../iron.py robbing 7%, 25%", "S/D"],
       ["nitrogen", "N price, $/t N (urea)", r3(urea_n_min), "", r3(urea_n), r3(urea_n), "worldbank", "S/D"],
       ["upwelling", "Removal, t CO2/km2/yr at one pipe per km2", cap, "", "", "below 0", "koweek2022", "S"]]
out("factors.csv", ["variant", "factor", "best", "defensible", "central", "worst", "sources", "tag"], fr)
H = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
     "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
     "binding_constraint", "source_keys", "tag"]
inc = "phosphate; freight; ship; iron; MRV; registry; overhead on ship and MRV; N2O; fertilizer emissions; fuel"
mis = "permits; liability; oxygen loss and fisheries; phosphate price response; overhead on phosphate"
SRC = "matear2004;martiny2013;quay2021;teng2014;kwon2022;worldbank;feep2007;nutgenie;harrison2017"
def L(v, ev, r, low, bind):
    return ["ocean macronutrient fertilization", v, ev, 2025, round(r["cost"] / r["gross"], 2), round(r["factor"], 2), usd(r["usd"]).replace(",", ""),
            low, "B (model)", "", inc, mis, bind, SRC, "D"]
low = f"{R['defensible']['usd']:.0f}"
rows = [
 L("phosphate with nitrogen fixers, central", "AI calculation on published models", R["central"], low, "phosphate price; carbon per P"),
 L("phosphate, best defensible", "AI calculation; assumes nitrogen fixers respond fully", R["defensible"], low, "phosphate price; nitrogen-fixer response unproven"),
 L("phosphate, stacked best case (every factor at best)", "AI calculation; stacked assumptions, not an expected cost", R["best"], "", "phosphate alone exceeds $5"),
 L("phosphate, stacked best with C:P 355 (one regional model estimate, search excerpt), assumed unchanged by added P", "AI calculation; stacked assumptions, not a result", R["t355"], "", "C:P falling when phosphate is added"),
 L("phosphate, calculated worst", "AI calculation on published models", R["worst"], "", "offsets and low carbon per P"),
 ["ocean macronutrient fertilization", "phosphate, documented worst: field trials", "field experiment", 2002, "", "", "no net removal shown", "", "", "", "", "",
  "chlorophyll fell (CYCLOPS); primary production barely changed (FeeP)", "thingstad2005;feep2007", "S"],
 ["ocean macronutrient fertilization", "urea on excess phosphate, best / central / worst", "AI calculation", 2025, "", "",
  "-".join(f"{Nc[k]['usd']:.0f}" for k in ("best", "central")) + (f"; worst {Nc['worst']['usd']:.0f}" if Nc["worst"]["net"] > 0 else "; worst no net removal"),
  f"{Nc['best']['usd']:.0f}", "B (model)", "", "urea; freight; ship; MRV; registry; N2O; manufacture", "robbed phosphate; permits; liability", "nitrogen price",
  "harrison2017;matear2004;worldbank", "D"],
 ["ocean macronutrient fertilization", "Jones 2014 ocean nourishment", "published claim, second-hand", 2014, "", "", "20", "", "B (100 years, claimed)", "", "", "", "nitrogen price", "harrison2017;jones2014", "S"],
 ["artificial upwelling", "one pipe per km2, best grid cell, capital only, $1,000-100,000 pipe", "AI calculation on a published model", 2025, "", "",
  f"{UP[1000]:.0f}-{UP[100000]:.0f}", "", "", "under 50 worldwide", "pipe capital", "mooring; upkeep; MRV; export losses; air-sea losses", "removal per pipe", "koweek2022", "D on A"],
]
out("ledger.csv", H, rows)
d = "2026-12-31"; ok, no = "opened", "could_not_open"
out("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [
 ["matear2004", "https://www.vliz.be/imisdocs/publications/ocrd/360515.pdf", "Abstract, sections 4-6, Table 1, Fig. 7 text", d, ok],
 ["harrison2017", "https://www.vliz.be/imisdocs/publications/ocrd/359854.pdf", "Full text (CC BY); supplement not opened. Quotes Lawrence 2014, Jones 2014, Ledgard 2011. Author consulted for the Ocean Nourishment Foundation", d, ok],
 ["thingstad2005", "https://doi.org/10.1126/science.1112632", "Abstract only (PubMed 16099984 and White Rose repository)", d, ok],
 ["feep2007", "https://www.meetings.copernicus.org/www.cosis.net/abstracts/EGU2007/01440/EGU2007-J-01440.pdf", "Conference abstract, full", d, ok],
 ["feep2005", "https://meetings.copernicus.org/www.cosis.net/abstracts/EGU05/06654/EGU05-J-06654.pdf", "Conference abstract, full", d, ok],
 ["berthelot2015", "https://opac.geologie.ac.at/ais312/dokumente/copernicus.org/bg-12-4099-2015.pdf", "Open-access article: abstract and results passages", d, ok],
 ["vahine", "https://bg.copernicus.org/articles/13/5103/2016/bg-13-5103-2016.html", "Abstract-level statements, extracted by a page-reading tool", d, ok],
 ["nutgenie", "https://assets-eu.researchsquare.com/files/rs-9496384/v1/85996f6c1e8363aa9020229e.pdf", "Supplement of an unreviewed preprint: text and Sup. table 1; main text not opened", d, ok],
 ["martiny2013", "https://www.nature.com/articles/ngeo1757", "Abstract only", d, ok],
 ["quay2021", "https://par.nsf.gov/servlets/purl/10299967", "Author manuscript: abstract (maxima 177), body (exported C/P about 90 to 220)", d, ok],
 ["galbraith2015", "https://doi.org/10.1073/pnas.1423917112", "Abstract only (PubMed 26056296)", d, ok],
 ["nuester2012", "https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2012.00150/full", "Abstract", d, ok],
 ["worldbank", "https://thedocs.worldbank.org/en/doc/18675f1d1639c7a34d463f59263ba0a2-0050012025/related/CMO-Historical-Data-Annual.xlsx", "Annual nominal and real prices 2014-2025; also the January and December 2026 Pink Sheets", d, ok],
 ["argus2025", "https://www.argusmedia.com/news-and-insights/latest-market-news/2671705-cil-jpmc-settle-indian-phosacid-98-t-p2o5-higher", "Phosphoric acid, India: $1,055/t P2O5 in Q1 2025", d, ok],
 ["koweek2022", "https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.841894/pdf", "Abstract, introduction, methods, parts of results and discussion", d, ok],
 ["oschlies2010au", "https://www.geomar.de/fileadmin/news_import/pm_2010_10_zauberlehrling_e.pdf", "Institute press release; the paper itself was not opened", d, ok],
 ["white2008", "https://www.sciencedaily.com/releases/2008/09/080902143232.htm", "News release on the Hawaii wave-pump trial; the 2010 paper would not download", d, ok],
 ["karl2008", "https://int-res.com/abstracts/meps/v364/p257-268", "Abstract", d, ok],
 ["lp4_2013", "https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/LC_LP/LP.4(8).pdf", "Annex 4 definition and prohibition", d, ok],
 ["imo_2026", "https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx", "Page text", d, ok],
 ["jones2014", "https://dx.doi.org/10.1108/ijccsm-11-2012-0063", "Not opened; $20 figure read in harrison2017", d, no],
 ["lawrence2014", "https://doi.org/10.1504/ijgw.2014.058754", "Not opened; 75% figure read in harrison2017", d, no],
 ["nasem2022", "https://www.nationalacademies.org/read/26278/chapter/5", "403", d, no],
 ["teng2014", "https://escholarship.org/content/qt3gx415pv/qt3gx415pv.pdf", "escholarship PDF 403 (not retried). Publisher preview read: no numbers. Range 63-355 and North Atlantic maximum 355 seen only in web-search excerpts [U]", d, no],
 ["krom2005", "https://cris.haifa.ac.il/en/publications/summary-and-overview-of-the-cyclops-p-addition-lagrangian-experim/", "403", d, no],
 ["letscher2015", "https://www.osti.gov/pages/biblio/1402350", "Abstract-level page summary: degradable DOM C:P about 317", d, ok],
 ["kwon2022", "https://www.vliz.be/imisdocs/publications/ocrd/386551.pdf", "Kwon et al., Sci. Adv. 8, eadd2475: Fig. 1 caption fits of P:C on PO4 at ALOHA; BATS inverse relation", d, ok],
 ["sullivan2024", "https://par.nsf.gov/servlets/purl/10525749", "Inverse model: subtropical export and production C:P discussion", d, ok],
 ["kwon2022gbc", "https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2021GB007154", "403; later three-dimensional export C:P estimate not read", d, no],
 ["zhou2005", "https://link.springer.com/article/10.1007/s10584-005-5933-0", "Page returned no article text; search excerpt only", d, no],
 ["mongabay2025", "https://news.mongabay.com/2025/06/marine-artificial-upwelling-problematic-climate-solution-slow-to-advance/", "403; pipe price from a search excerpt", d, no],
])
