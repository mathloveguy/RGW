#!/usr/bin/env python3
"""Test B1 desk screen: soda lakes and brines returned to the sea.
Writes lakes.csv, screen.csv, ledger.csv, sources.csv next to this file. Stdlib only, no network.
Tags: S opened source, D derived here, A assumed, U recalled or search summary only."""
import csv, math, pathlib

HERE = pathlib.Path(__file__).resolve().parent
M_CO2, ETA, E_SEA = 44.01, 0.847, 0.80          # ETA, E_SEA as ../../hybrids and ../../waters/carbonate
R_EQ = 0.65                                     # [A] DIC/alk of air-equilibrated brine (waters range 0.57-0.72)
PIPE = 0.055 * 2.1                              # $/m3 per 100 km or per 100 m lift (hybrids.py) 
NET, OVER = 0.97, 0.10                          # hybrids "best" case
COLLECT, WATER, OUTFALL, TREAT = 0.03, 0.02, 0.02, 0.50   # $/m3 (hybrids.py best and best_As)
MRV_LEDGER, MRV_PUB = 2.0, (3.2, 5.1)           # $/t; published values at 1 Mt/y from ../../mrv
DETOUR = 1.3                                    # [A] pipeline length / straight line
CRIT_AS = 36.0                                  # ug/L, EPA saltwater chronic criterion [S]


def per_m3(alk, r=R_EQ):
    """kg CO2 taken up from air per m3 of brine of alkalinity alk (eq/L)."""
    return (ETA - r) * alk * M_CO2 * E_SEA


def cost(alk, km, lift=0.0, treat=False, mrv=MRV_LEDGER, r=R_EQ):
    """$/net t with the hybrids note's lines; km = pipeline length."""
    t = per_m3(alk, r) / 1000
    vol = COLLECT + WATER + OUTFALL + (TREAT if treat else 0) + PIPE * (km + lift) / 100
    return (vol / t + mrv) * (1 + OVER) / NET


def breakeven_alk(target, km, mrv=MRV_LEDGER):
    """eq/L needed to reach target $/net t with no lift and no treatment."""
    room = target * NET / (1 + OVER) - mrv
    if room <= 0:
        return None
    vol = COLLECT + WATER + OUTFALL + PIPE * km / 100
    return vol / room / (per_m3(1.0) / 1000)


# check against ../../hybrids/lines.csv (strength 2.1 eq/L, 27 kg/m3 before E_SEA, 30 km, 10 m lift)
_a = 2.1
_r = ETA - 26.9 / (_a * M_CO2)                  # the DIC/alk implied by the hybrids 1905 Owens brine
assert abs(cost(_a, 30, 10, r=_r) - 8.26) < 0.4
assert abs(cost(_a, 30, 10, True, r=_r) - 34.05) < 1.2

# name, country, elevation m, straight km to sea, volume km3, alk eq/L, alk basis, carbonate/bicarbonate,
# pH, salinity g/L, arsenic mg/L, fluoride mg/L, other, water balance, use, status, sources, tag
L = []


def lake(*v):
    keys = ("name country elev_m km_sea_straight volume_km3 alk_eq_L alk_basis carb_bicarb pH salinity_g_L "
            "arsenic_mg_L fluoride_mg_L other water_balance use status source locator tag").split()
    assert len(v) == len(keys), v[0]
    L.append(dict(zip(keys, v)))


G = "distance D (great circle, map coordinates to Natural Earth 50 m coastline, checker); elevation U unless stated"
lake("Magadi brines", "Kenya", 580, 440, None, 4.3, "analysis", "CO3 101000 / HCO3 1060-1860 mg/kg", "10.1-11.1", 300, None, 1640, "B 216-344 mg/kg; As not analysed",
     "new solids about 0.5 Mt/y; gross spring input 1.5 Mt Na2CO3/y, mostly recycled", "soda ash mine", "industrial concession; flamingo habitat U", "eugster1970", "Table 1; elevation; accumulation rates", "S; " + G)
lake("Natron surface brine", "Tanzania", 600, 437, None, 2.45, "analysis", "CO3 58100 / HCO3 11500 mg/kg", "9.9-10", 154, None, 966, "B 59 mg/kg; As not analysed; Fritz 1987 in azaria Table 1: 2.15 eq/L",
     "springs and Ewaso Ngiro river", "none industrial", "Ramsar no. 1080 since 4 July 2001; only regular Lesser Flamingo breeding site in East Africa", "eugster1970", "Table 1, Natron A; status from Wikipedia (secondary)", "S; " + G)
lake("Turkana", "Kenya/Ethiopia", 360, 819, 204, 0.020, "azaria Table 1 (Yuretich and Cerling 1983)", "HCO3 1231 / CO3 85 mg/L", "9.2", 2.5, 0.76, 10, "As value from one study, doubtful",
     "Omo supplies 80-90% of inflow", "fishery, drinking for stock", "national parks, World Heritage U", "search_turkana", "search summaries; AfDB report 403", "U")
lake("Bogoria / Nakuru", "Kenya", 990, 563, None, 1.04, "Bogoria: azaria Table 1 (Jirsa 2013); Nakuru 0.88", "HCO3 35860 / CO3 13445 mg/L", "10-10.1", 80, None, 190, "high As and Mo reported, no number (Jirsa 2013 abstract)",
     "closed basin", "tourism", "Ramsar, World Heritage U", "grewe;search_bogoria", "Grewe sect. 3.1 (F)", "S for F; rest U")
lake("Shala", "Ethiopia", 1550, 627, 36.7, 0.243, "azaria Table 1 (Gizaw 1996)", "HCO3 13115 / CO3 857 mg/L", "9.3", 24.3, 0.077, 121, "As and F are averages over MER lakes (max As 0.405)",
     "closed basin", "none industrial", "national park U", "godebo;klemp", "Godebo pp.174-176; Klemp text", "S; " + G)
lake("Abijata", "Ethiopia", 1580, 611, None, 0.357, "azaria Table 1 (Gizaw 1996); older bound 0.99", "HCO3 19276 / CO3 1226 mg/L", "9.6", 35.5, 0.077, 121, "lake-average As and F",
     "shrinking", "soda ash ponds U", "national park U", "godebo", "pp.174-176", "S; " + G)
lake("Chitu", "Ethiopia", 1600, 627, None, 0.40, "azaria Table 1 (Ogato 2014); older bound 1.21", "HCO3 24486 / CO3 1520 mg/L", "10.1", 60.2, 0.077, 121, "lake-average As and F",
     "small crater lake", "salt for stock U", "not found", "godebo", "p.174", "S; " + G)
lake("Abhe", "Djibouti/Ethiopia", 240, 91, None, 0.58, "upper bound: all Na as alkalinity", "not found", "10", 92.6, None, None, "Na 13.3 g/kg; water also Cl and SO4 rich",
     "fed by the Awash river, shrinking", "pastoral, tourism U", "not protected as far as found U", "abhe;arxiv", "chimney paper sect. 2 (Na, pH); TDS from search", "S Na and pH; U TDS")
lake("Wadi Natrun lakes", "Egypt", -23, 76, None, 0.32, "highest of El-Hamra range 2021-22 (annual mean 0.18)", "CO3 up to 4.14 / HCO3 up to 11.0 g/L", "9.1-9.3", 193, None, None, "chloride-sulfate brine; reported Ca and Mg are implausibly high; 1979 study of six stronger brines (over 300 g/L, pH 11) not opened",
     "groundwater seepage, small", "salt and soda extraction U", "protected area U", "hamra2024", "Table 1", "S; " + G)
lake("Lake Van", "Turkey", 1648, 327, 607, 0.147, "Degens 1978 in van_ions Table 1 (carbonate species only)", "CO3 3331 / HCO3 2191 mg/L", "9.8", 22, None, None, "As study exists, could not open (403)",
     "rain 1.73, runoff 2.55, evaporation 4.23 km3/y (1956-2007)", "fishery U", "protected environment area U", "van_ions;van_budget", "van_ions Table 1; van_budget conclusions", "S; " + G)
lake("Lonar", "India", 480, 377, None, 0.075, "3590-3760 ppm as CaCO3", "not found", "9.5-10.5", None, None, 2, "tiny crater lake",
     "monsoon", "none", "sanctuary, Ramsar U", "search_lonar", "review table in search summary", "U")
lake("Werowrap", "Australia", 150, 54, 0.0003, 1.06, "upper bound TDS/53", "sodium chloride-carbonate", "9.8", 56, None, None, "21.6 ha, 1.4 m deep",
     "closed crater lake", "none", "reserve U", "search_werowrap", "search summary", "U")
lake("Mono", "USA", 1945, 220, 3.2, 0.33, "alkalinity 24% of TDS as HCO3, at 85 g/L", "carbonate-rich", "9.8", 85, 14.5, 55, "B about 400 mg/L; As, F scaled from 17 and 65 at 100 g/L TDS",
     "evaporation about 1 m/y", "none", "court-ordered level protection", "monoeir;mono2023", "EIR 3B pp.3B-8 to 3B-11; monitoring report p.2", "S and D")
lake("Abert", "USA", 1298, 334, 0.64, 0.41, "CO3 9290 + HCO3 5850 mg/L (1961)", "9290 / 5850 mg/L", "9.7", 55, None, 7.8, "B 80 mg/L",
     "closed, river fed, dries in droughts", "brine shrimp", "important bird site U", "abert", "LakeLine 34-3 and 31-4 tables", "S")
lake("Owens (1905 lake)", "USA", 1085, 268, None, 2.1, "hybrids note", "carbonate-rich", None, 214, 97, None, "lake since drained",
     "diverted", "dust control", "regulated lakebed U", "hybrids", "../../hybrids (USGS Bull. 580-L)", "S via sibling")
lake("Searles brine", "USA", 495, 217, None, 0.9, "hybrids note (10 kg/m3)", "mixed", None, 310, 290, None, "B very high",
     "playa", "brine mining", "mining leases U", "hybrids;search_searles", "../../hybrids; 3.9 mM As from search summary", "U for As")
lake("Texcoco groundwater brine", "Mexico", 2230, 250, None, 1.0, "about 7% Na2CO3 (gives 1.3); taken 1.0", "not found", ">10", 85, None, None, "urban fill",
     "drained lake", "former soda works", "nature reserve U", "search_texcoco", "search summary", "U")
lake("Chad natron depressions (Kanem)", "Chad", 290, 1000, None, 1.0, "assumed", "Na carbonate brines and crusts", None, None, None, None, "seasonal",
     "capillary evaporation of groundwater", "local natron harvest", "livelihood use", "search_chad", "search summary", "A/U")
lake("Qiangtang carbonate lakes", "China (Tibet)", 4400, 700, None, 1.0, "assumed", "carbonate type", None, None, 0.027, None, "As is an average over Tibetan lake samples",
     "closed basins", "some lithium extraction U", "nature reserves U", "search_tibet", "search summary", "U")

lake("Dziani Dzaha", "Mayotte (France)", 0, 0.2, 0.0007, 0.265, "115 x seawater (Table 4) x 2.3 meq/L (A)", "not found", "9.0-9.4", 65, None, None, "seawater-derived crater lake; volume = 0.236 km2 x 3 m mean depth (U)",
     "closed, rain and evaporation", "research", "authors call for protection", "sarazin2020", "Table 4 and text; distance from search summaries 0.1-0.23 km", "S strength; U distance")
lake("Murumuri", "Uganda", 900, 1150, None, 3.0, "azaria Table 1 (Arad and Morton 1969)", "HCO3 13900 / CO3 83100 mg/L", None, 363, None, None, "strong but far inland; small crater lake; Katwe 1.5, Nyamunuka 1.9 eq/L",
     "closed crater lake", "salt, not checked", "not checked", "azaria", "Table 1; distance and elevation A", "S strength; A distance")

for d in L:
    km = d["km_sea_straight"] * DETOUR
    a = d["alk_eq_L"]
    As = d["arsenic_mg_L"]
    d["pipeline_km"] = round(km)
    d["uptake_kg_per_m3"] = round(per_m3(a), 2)
    d["cost_no_treatment"] = round(cost(a, km))
    d["cost_if_treated"] = round(cost(a, km, treat=True))
    d["cost_lift_500m"] = round(cost(a, km, lift=500))
    d["As_after_dilution_ug_L"] = "" if As is None else round(As * 1000 / (2295 * a), 1)
    d["alk_needed_for_10"] = round(breakeven_alk(10, km), 1)
    d["low_As_documented"] = "unknown" if As is None else ("yes" if As <= 0.1 else "no")

# sustainable yield: alkalinity supplied per year (mol eq/y) and the CO2 it can carry
g_eq = (ETA - R_EQ) * M_CO2 * E_SEA             # g CO2 per equivalent
na2 = 2 / 105.99                                # eq per g Na2CO3
Y = [("Magadi, new input 0.5 Mt solids/y (S, counted as Na2CO3)", 0.5e12 * na2),
     ("Magadi, new input after the soda company's 25% (S, 1970)", 0.75 * 0.5e12 * na2),
     ("Magadi, gross spring input 1.5 Mt Na2CO3/y (S, mostly recycled)", 1.5e12 * na2),
     ("Van, 2.55 km3/y runoff (S) at 3 meq/L (A), low", 2.55e12 * 0.003),
     ("Van, same runoff at 10.7 meq/L, the Bendimahi stream mean (S), high", 2.55e12 * 0.0107),
     ("Turkana, 19 km3/y inflow (A) at 1.5-2 meq/L (A), high", 19e12 * 0.002),
     ("Abhe, 1 km3/y terminal inflow (A) at 3 meq/L (A)", 1e12 * 0.003)]
yields = [(n, eq, eq * g_eq / 1e12) for n, eq in Y]
stocks = [(n, v * 1e12 * a * g_eq / 1e12) for n, v, a in
          (("Turkana", 204, 0.020), ("Van", 607, 0.147), ("Shala", 36.7, 0.243), ("Mono", 3.2, 0.33), ("Werowrap (bound)", 0.0003, 1.06), ("Dziani Dzaha", 0.0007, 0.265))]
magadi_stock_mt = 3e15 * na2 * g_eq / 1e12      # 3e9 t Na2CO3 -> Mt CO2


def write(name, rows, cols):
    with open(HERE / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


write("lakes.csv", L, list(L[0]))
write("screen.csv", [dict(item=n, equivalents_per_year=f"{e:.3g}", sustainable_Mt_CO2_per_year=round(m, 3)) for n, e, m in yields],
      ["item", "equivalents_per_year", "sustainable_Mt_CO2_per_year"])

mag_km = 440 * DETOUR
mag = cost(4.3, mag_km)
mag_raw = cost(4.3, mag_km, r=0.504)
abhe = cost(0.58, 91 * DETOUR)
cols = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,"
        "durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
inc = "collection; conveyance; water; outfall; MRV at $2/t; overhead"
miss = "lift over rift shoulders; arsenic treatment; small-flow pipe penalty; land, compensation, permits"
rows = []
for variant, c, scale, bind, src in (
        ("Magadi brine, 572 km pipe, air-equilibrated credit", mag, "0.065 sustainable", "distance; inflow; fluoride 1.6 g/L; As unknown", "eugster1970"),
        ("Magadi brine, 572 km pipe, credit as analysed (DIC/alk 0.50)", mag_raw, "0.11 sustainable", "needs the lake not to absorb this CO2 itself", "eugster1970"),
        ("Lake Abhe at the upper-bound strength, 118 km", abhe, "about 0.02 (A)", "strength, As and inflow unmeasured", "abhe")):
    rows.append(dict(zip(cols, ["soda brine to sea", variant, "AI calculation", 2025, f"{c*NET:.0f}", NET, f"{c:.0f}", "", "A", scale, inc, miss, bind, src, "D on S, A, U"])))
write("ledger.csv", rows, cols)

S = """eugster1970,http://www.minsocam.org/MSA/OpenAccess_Publications/MSA_SP_3/MSA_SP3_215-236.pdf,"Eugster 1970, MSA Special Paper 3: Table 1 Magadi and Natron brines, springs; trona accumulation rates",opened
godebo,https://www.socminpet.it/files/download/vol-35/godebo.pdf,"Plinius 35: Ethiopian rift lake salinity, pH, arsenic, fluoride",opened
grewe,https://publishup.uni-potsdam.de/files/9834/grewe_diss.pdf,"Kenyan rift lakes, fluoride in saline lakes (section 3.1)",opened
klemp,https://pangea.stanford.edu/ftp/sklemp/ETHIOPIA/Klemp.JAfES.revised.pdf,"Lake Shala volume 36.7 km3; data table did not extract",opened
abhe,https://hal-insu.archives-ouvertes.fr/insu-01077019/file/30172.pdf,"Lake Abhe chimneys: lake pH 10, Na 13.3 ppt, site coordinates",opened
arxiv,https://arxiv.org/pdf/2406.16451,"Djibouti geothermal waters; no Lake Abhe lake-water analysis found",opened
monoeir,https://www.monobasinresearch.org/images/mbeir/dchapter3/3b.pdf,"Mono Basin EIR 1993 ch. 3B: As 17 mg/L and F 65 mg/L at 100 g/L TDS; alkalinity 24% of TDS",opened
mono2023,https://www.waterboards.ca.gov/waterrights/water_issues/programs/mono_lake/docs/2026/john-melack-report.pdf,"2023 monitoring: salinity 69-91 g/kg, evaporation about 1 m/y",opened
abert,https://www.nalms.org/wp-content/uploads/2018/09/31-4-9.pdf,"Lake Abert ion table and morphometry (also LakeLine 34-3-8)",opened
natrun,http://real.mtak.hu/88836/1/2128-6939-1-PB.pdf,"Wadi El Natrun water table; units implausible, not used",opened
epa,https://www.epa.gov/wqc/national-recommended-water-quality-criteria-aquatic-life-criteria-table,"Arsenic saltwater chronic criterion 36 ug/L",opened
hybrids,../../hybrids/hybrids.py,"cost lines, Owens and Searles strengths",opened
boros2018,https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0202205,"Eurasian soda lake review; class means only (soda type mean salinity 5 g/L)",opened
toner2019,https://faculty.washington.edu/dcatling/Toner2019_Phosphate_rich_lakes_OoL_with_Supplement.pdf,"opened; no usable alkalinity table extracted",opened
search_turkana,https://www.afdb.org/fileadmin/uploads/afdb/Documents/Compliance-Review/REPORT_NOV_2010_S_AVERY_TURKANA_Small_file.pdf,"report returned 403; values from search summary",could_not_open
azaria,https://phd.mater.uni-mate.hu/621/1/Azaria_Dissertation_doi.pdf,"checker: Table 1, compiled ions and alkalinity of East African lakes (secondary)",opened
hamra2024,https://doi.org/10.1007/s10661-024-12573-7,"checker, via PubMed full text PMC11001755: Table 1 El-Hamra lakes, Wadi Natrun; 23 m below sea level",opened
van_ions,https://dergipark.org.tr/en/download/article-file/419684,"checker: Table 1 Lake Van ions after Degens 1978; level 1648 m; 607 km3",opened
van_budget,https://dergipark.org.tr/en/download/article-file/518393,"checker: water budget 1956-2007, rain 1.73, runoff 2.55, evaporation 4.23 km3/y",opened
bendimahi,https://dergipark.org.tr/tr/download/article-file/5004000,"checker: Bendimahi stream HCO3 651.6 mg/L mean, 414.8-841.8",opened
sarazin2020,https://comptes-rendus.academie-sciences.fr/geoscience/item/10.5802/crgeos.43.pdf,"checker: Dziani Dzaha, Table 4 alkalinity 115 +/- 8 times seawater; area 0.236 km2",opened
deocampo2021,https://par.nsf.gov/servlets/purl/10539382,"checker: Magadi core sediments, As to 200 mg/kg; no brine arsenic",opened
wiki_coords,https://en.wikipedia.org/wiki/Soda_lake,"checker: coordinates of listed lakes via the site's API; Natron, Magadi and Van pages",opened
coastline,https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_coastline.geojson,"checker: Natural Earth 50 m coastline for distances",opened
tata,https://www.tatachemicals.com/kenya/facilities/lake-magadi-facility,"checker: soda ash from trona at Lake Magadi, wagons to Mombasa; no lease or capacity stated",opened
birdlife,https://datazone.birdlife.org/site/factsheet/lake-natron-and-engaruka-basin-iba-tanzania/details,"checker: HTTP 429",could_not_open
ramsar1080,https://rsis.ramsar.org/ris/1080,"checker: service unavailable; information sheet PDF timed out",could_not_open
imhoff1979,https://doi.org/10.1080/01490457909377733,"checker: Wadi Natrun, six lakes; 403; abstract from search summary only",could_not_open
van,https://link.springer.com/article/10.1007/s10498-008-9049-9,"Lake Van chemistry; repository copy 403, MDPI Life arsenic paper 403; search summaries only",could_not_open
search_bogoria,https://anorg-chemie.univie.ac.at/publications/publications-detail/pure/262b2d10-13d4-465b-b693-316137244f08/show/publ/Pure/,"Jirsa 2013 abstract via search summary",could_not_open
search_natrun,https://link.springer.com/article/10.1007/s11270-023-06637-6,"El Bieda salinity from search summary",could_not_open
search_lonar,https://cwejournal.org/vol16no1/a-review-on-chemical-and-ecological-status-of-lonar-lake,"search summary",could_not_open
search_werowrap,https://www.publish.csiro.au/mf/MF9730021,"search summary",could_not_open
search_texcoco,https://usuarios.geofisica.unam.mx/ihr/files/articles/118.pdf,"search summary",could_not_open
search_chad,https://horizon.documentation.ird.fr/exl-doc/pleins_textes/cahiers/geologie/17123.pdf,"search summary",could_not_open
search_tibet,https://doaj.org/article/7361484d3767492280858cdb4c25a9a5,"search summary",could_not_open
search_searles,https://pmc.ncbi.nlm.nih.gov/articles/PMC1610296,"bot check; value from search summary",could_not_open
bianchini,https://doi.org/10.3390/min10050453,"Ethiopian rift F and As; repository copy 403",could_not_open
tanz2025,https://www.sciencedirect.com/science/article/pii/S0009254125005492,"Tanzanian alkaline lakes; 403",could_not_open"""
with open(HERE / "sources.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("key url what_was_read date_opened status".split())
    for r in csv.reader(S.splitlines()):
        w.writerow([r[0], r[1], r[2], "2026-12-31", r[3]])

print(f"uptake per eq/L: {per_m3(1):.2f} kg CO2/m3 (air-equilibrated); Magadi as analysed {per_m3(4.3, .504):.1f} kg/m3")
print(f"{'lake':32s}{'alk':>6s}{'pipe km':>8s}{'kg/m3':>7s}{'$':>6s}{'treated':>8s}{'lift500':>8s}{'need10':>7s} lowAs  As_dil")
for d in sorted(L, key=lambda d: d["cost_no_treatment"]):
    print(f"{d['name'][:31]:32s}{d['alk_eq_L']:6.2f}{d['pipeline_km']:8d}{d['uptake_kg_per_m3']:7.1f}{d['cost_no_treatment']:6d}{d['cost_if_treated']:8d}{d['cost_lift_500m']:8d}{d['alk_needed_for_10']:7.1f} {d['low_As_documented']:7s} {d['As_after_dilution_ug_L']}")
for n, e, m in yields:
    print(f"yield {n}: {m:.3f} Mt/y, flow-equivalent")
for n, m in stocks:
    print(f"stock {n}: {m:.3g} Mt CO2 total")
print(f"Magadi trona stock 3e9 t: {magadi_stock_mt:.0f} Mt CO2")
print(f"Magadi {mag:.1f} (as analysed {mag_raw:.1f}); Abhe bound {abhe:.1f}")
print(f"Magadi with published MRV: {cost(4.3, mag_km, mrv=MRV_PUB[0]):.0f}-{cost(4.3, mag_km, mrv=MRV_PUB[1]):.0f}; with 500 m lift {cost(4.3, mag_km, 500):.0f}")
for km in (0, 10, 30, 100, 118, 572):
    print(f"breakeven alkalinity at {km} km pipe: $5 {breakeven_alk(5, km):.2f} eq/L, $10 {breakeven_alk(10, km):.2f}, $10 at MRV 3.2 {breakeven_alk(10, km, 3.2):.2f}")
for c in (10, 30):
    print(f"max pipe km for $10 at {c} eq/L...", end="")
    print(round((((10 * NET / 1.1 - 2) * per_m3(c / 10) / 1000 - 0.07) / PIPE) * 100), f"km at {c/10} eq/L")
for n, a, As in (("Shala", .243, .077), ("Mono", .33, 14.5), ("Owens", 2.1, 97)):
    print(f"{n}: dilution {2295*a:.0f}-fold, As added {As*1000/(2295*a):.1f} ug/L (criterion {CRIT_AS:.0f}); As load {As/(per_m3(a)/1000):.0f} g per t CO2")

print("--- independent check ---")
for rr in (0.65, 0.504):
    for tgt in (5, 10):
        room = tgt * NET / (1 + OVER) - MRV_LEDGER
        need = [(COLLECT + WATER + OUTFALL + PIPE * km / 100) / room / (per_m3(1, rr) / 1000) for km in (0, 10, 30)]
        print(f"r {rr}: eq/L for ${tgt} at 0/10/30 km: " + " / ".join(f"{x:.2f}" for x in need))
print(f"2.1 eq/L, 30 km, MRV 3.2-5.1: r 0.65 ${cost(2.1, 30, mrv=3.2):.1f}-{cost(2.1, 30, mrv=5.1):.1f}; r 0.48 ${cost(2.1, 30, 10, mrv=3.2, r=_r):.1f}-{cost(2.1, 30, 10, mrv=5.1, r=_r):.1f}")
mt = 1e12 / g_eq                                # equivalents per Mt CO2
print(f"mining Magadi for 1 Mt CO2/y: {mt/na2/1e12:.1f} Mt Na2CO3/y, {mt/4.3/1000/3.156e7:.2f} m3/s of brine, stock lasts {magadi_stock_mt:.0f} y")
q = mt / 4.3 / 1000
for capex in (1.0, 2.0):                        # $M per km for a ~1 m pipe [A]
    pv = capex * 1e6 * mag_km * 0.075 / q
    print(f"pipe at ${capex:.0f}M/km [A], 7.5%/y, 1 Mt/y: ${pv:.2f}/m3 against {PIPE*mag_km/100:.2f} used -> ${((0.07+pv)/(per_m3(4.3)/1000)+2)*1.1/.97:.0f}/t")
v = 133 * 3.156e7 / 1e9
print(f"Van: 133 m3/s = {v:.2f} km3/y = {v*0.147*g_eq:.2f} Mt CO2/y; first-year fall {v/3574*1000:.2f} m (3574 km2, U); half the volume in {607/2/v:.0f} y; sustainable draw {2.55*.003/.147*1e9/3.156e7:.1f}-{2.55*.0107/.147*1e9/3.156e7:.1f} m3/s")
