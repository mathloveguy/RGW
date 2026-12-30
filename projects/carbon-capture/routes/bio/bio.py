#!/usr/bin/env python3
"""Reproduces the numbers in README.md and writes the CSVs. Stdlib only, no network.
Constants are transcribed from the sources keyed in sources.csv. Tags: [S] read in source,
[D] derived here, [A] assumed, [U] unverified."""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
CO2_PER_C = 44 / 12
# US CPI-U annual averages (1982-84 = 100), Minneapolis Fed table [S: cpi]
CPI = {2006: 201.6, 2007: 207.3, 2008: 215.3, 2009: 214.5, 2010: 218.1, 2011: 224.9, 2012: 229.6,
       2013: 233.0, 2014: 236.7, 2015: 237.0, 2016: 240.0, 2017: 245.1, 2020: 258.8, 2025: 321.9}
def to2025(usd, year):
    return usd * CPI[2025] / CPI[year]
CPI_2020_2025 = CPI[2025] / CPI[2020]
EUR_USD = 1.10         # [A]
TARGET = 5.0           # 2025 USD per net tonne

def out(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# 1. Busch 2024: authors' data file 11_MAC_curves_consolidated.xlsx (the numbers behind Fig. 4) [S: busch_data]
# x: 2020 USD per discounted tCO2; y: cumulative discounted GtCO2 over 30 years, additional abatement only
NATREGEN = [(0, 0.0), (5, 3.26), (10, 5.86), (15, 8.72), (20, 12.0)]         # MAC_nr_wohrv_sGr_bu_ad_total
NO_WOOD = [(0, 0.0), (5, 4.90), (10, 11.8), (15, 17.7), (20, 24.3)]          # MAC_mi_wohrv_sGr_bu_ad_total
COMBINED = [(0, 13.0), (5, 16.5), (10, 19.3), (15, 21.9), (20, 24.2)]        # MAC_mi_whrv_sGr_bu_ad_total
# Natural regeneration at 2020$10 in the authors' sensitivity sheets (the sheets show 0 at $5, so $10 is used)
SENS10 = {"base": 5.86, "periodic clearing": 1.37, "Walker screen": 1.66, "extra additionality": 1.99,
          "10% discount": 2.10, "80 years": 7.57, "2.5% discount": 10.9, "Brancalion screen": 15.9}

def interp(curve, x):
    if x <= curve[0][0]:
        return curve[0][1] if x == curve[0][0] else 0.0
    for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return curve[-1][1]

annuity = (1 - 0.95 ** 30) / 0.05   # the paper discounts by (1-d)^(t-1)
supply = []
for usd2025 in (5, 10, 20):
    x = usd2025 / CPI_2020_2025
    g = interp(NATREGEN, x)
    supply.append([usd2025, round(x, 2), round(g, 2), round(g / 30, 3), round(g / annuity, 3),
                   round(interp(NO_WOOD, x), 2), round(interp(COMBINED, x), 1)])
out("supply.csv", ["usd2025_per_t", "usd2020_per_t", "natregen_GtCO2_30yr", "natregen_Gt_per_yr_simple",
                   "natregen_Gt_per_yr_annuity", "best_of_regrowth_or_unharvested_plantation_GtCO2_30yr", "combined_incl_wood_revenue_GtCO2_30yr"], supply)
sens = {k: round(supply[0][2] * v / SENS10["base"], 2) for k, v in SENS10.items()}  # scaled to 2025$5 [D]

# 2. Left-out costs: full = (base + mrv) / ((1-buffer)*(1-leakage))
ADDERS = [  # label, MRV+transaction $/t, buffer share, leakage share
    ("none (published curve)", 0.0, 0.0, 0.0),
    ("low: lowest transaction cost only", to2025(0.09, 2010), 0.0, 0.0),              # Pearson [S], 2010$
    ("buffer 8.7%", to2025(0.09, 2010), 0.087, 0.0),                                  # Badgley [S]
    ("buffer 8.7% + leakage 10%", to2025(0.09, 2010), 0.087, 0.10),                   # leakage [U/A]
    ("buffer 19.2% + leakage 10% + BioCarbon average cost", to2025(1.0, 2011), 0.192, 0.10),  # >$1.00 [S]
    ("highest transaction cost without insurance", to2025(7.71 * (1 - 535749 / 1311256), 2010), 0.0, 0.0),  # [S, D]
    ("highest transaction cost with insurance", to2025(7.71, 2010), 0.0, 0.0),        # Pearson [S]
]
adders = []
for label, m, b, l in ADDERS:
    cstar = TARGET * (1 - b) * (1 - l) - m            # max base cost, 2025$
    gt = interp(NATREGEN, cstar / CPI_2020_2025) if cstar >= 0 else 0.0
    full_of_5 = (TARGET + m) / ((1 - b) * (1 - l))
    adders.append([label, round(m, 2), b, l, round(cstar, 2), round(gt, 2), round(full_of_5, 2)])
out("adders.csv", ["case", "mrv_transaction_usd_per_t", "buffer", "leakage",
                   "max_base_cost_for_5_usd2025", "natregen_GtCO2_30yr_at_full_5",
                   "full_cost_of_a_5_dollar_base_tonne"], adders)

# 3. Making short storage equivalent to >=1000 years
def renewal_factor(T, r, g, horizon=1000):
    """PV of buying a tonne now and replacing it every T years until the horizon,
    with the price rising at g, divided by the first purchase."""
    n = math.ceil(horizon / T)
    return sum(((1 + g) / (1 + r)) ** (k * T) for k in range(n))

perm = []
for T in (30, 40, 100):
    for r in (0.025, 0.05, 0.075):
        for gname, g in (("flat price", 0.0), ("price rises at discount rate", r)):
            f = renewal_factor(T, r, g)
            perm.append(["renewal", f"T={T}y r={r:.1%} {gname}", round(f, 3), round(TARGET * f, 2),
                         round(TARGET / f, 3)])
# Kim, McCarl & Murray 2008 permanence discounts (soil, 4% interest) [S]
for name, d in (("maintenance payments, flat price", 0.363), ("buy-back at year 25-26, flat price", 0.491)):
    f = 1 / (1 - d)
    perm.append(["permanence discount", name, round(f, 3), round(TARGET * f, 2), round(TARGET / f, 3)])
perm.append(["permanence discount", "buy-back, rising price (discount 100%)", "inf", "inf", 0])
# Same paper, forest cases, flat price [S]
for name, d in (("forest kept, upkeep only", 0.002), ("forest cut in year 85, no replanting", 0.098),
                ("forest cut in year 50, no replanting", 0.307), ("forest cut in year 20, no replanting", 0.715)):
    f = 1 / (1 - d)
    perm.append(["permanence discount", name, round(f, 3), round(TARGET * f, 2), round(TARGET / f, 3)])
# Buy the $5 tonne now and a permanent $100 removal [A] when it lapses in year 30
for r in (0.025, 0.05, 0.075):
    c = TARGET + 100 * (1 + r) ** -30
    perm.append(["replace by $100 permanent removal in year 30", f"r={r:.1%}", round(c / TARGET, 2), round(c, 2), ""])
# Groom & Venmans equivalence z, RCP2.6, poster table [S]: (years, annual failure risk) -> z
for (T, risk), z in {(25, 0): .24, (50, 0): .44, (100, 0): .70, (25, .01): .21, (50, .01): .34, (100, .01): .47}.items():
    perm.append(["damage-value equivalence", f"T={T}y annual risk={risk:.0%}", round(1 / z, 2),
                 round(TARGET / z, 2), round(TARGET * z, 2)])
# Linear tonne-year over a 1000-year horizon [A: undiscounted accounting convention, shown for scale]
for T in (30, 40, 100):
    f = 1000 / T
    perm.append(["linear tonne-year /1000", f"T={T}y", round(f, 2), round(TARGET * f, 2), round(TARGET / f, 3)])
for b in (0.087, 0.192):
    f = 1 / (1 - b)
    perm.append(["buffer pool (100-year only)", f"buffer={b:.1%}", round(f, 3), round(TARGET * f, 2), round(TARGET / f, 3)])
out("permanence.csv", ["method", "case", "cost_multiplier", "cost_of_a_5_dollar_temporary_tonne",
                       "max_temporary_cost_for_5_equivalent"], perm)

# 4. Unit conversions
conv = {
    "Zeng 2008 wood burial $/tCO2 from $50/tC": 50 / CO2_PER_C,
    "Markels & Barber $/tCO2 (developer claim)": 2.0,
    "Boyd 2008 revised OIF low $/tCO2 from $30/tC": 30 / CO2_PER_C,
    "Boyd 2008 revised OIF high $/tCO2 from $300/tC": 300 / CO2_PER_C,
    "Emerson 2024 low $/tCO2 from $7/tC": 7 / CO2_PER_C,
    "Emerson 2024 low with verification, plane ($21/tC)": 21 / CO2_PER_C,
    "Emerson 2024 low with verification, ship ($24/tC)": 24 / CO2_PER_C,
    "Emerson 2024 high $/tCO2 from $1500/tC": 1500 / CO2_PER_C,
    "Emerson 2024 high with verification, ship ($4691/tC)": 4691 / CO2_PER_C,
    "Atlantic Forest second growth $/tCO2 from 15.1 kgC/$": 1000 / (15.1 * CO2_PER_C),
    "Atlantic Forest plantations $/tCO2 from 9.4 kgC/$": 1000 / (9.4 * CO2_PER_C),
    "Australia HIR credit price low, USD (AU$10.23 x 0.70 [A])": 10.23 * 0.70,
    "Australia HIR credit price high, USD (AU$17.35 x 0.70 [A])": 17.35 * 0.70,
    "Austin $5 start price in 2025$ if stated in 2015$ [A]": to2025(5, 2015),
    "Charm-Frontier average contract $/tCO2": 53e6 / 112000,
    "Charm MRV $/tCO2 ($21.60/t bio-oil / 1.82 [U])": 21.60 / 1.82,
    "Soil MRV $/tCO2, 65 ha, 1.4 t/ha/y, 5 y": 4472 * EUR_USD / (65 * 1.4 * 5),
    "Soil MRV $/tCO2, 65 ha, 0.5 t/ha/y [A], 5 y": 4472 * EUR_USD / (65 * 0.5 * 5),
    "Griscom soil-carbon removal at <=$10, Gt/y": (248 + 45 + 88) / 1000,
}
out("conversions.csv", ["quantity", "value"], [[k, round(v, 3)] for k, v in conv.items()])

# 5. A real project: Humbo, Ethiopia, assisted natural regeneration on 2,728 ha
# Costs, thousand nominal USD, read from the bars of World Bank Fig. 6.6 (about +/-2 each); after 2011 they are plans.
# The figure does not name the project; size, yield and the match to World Vision's spending identify it [D].
COST = dict(zip(range(2006, 2018), (196, 195, 245, 228, 240, 59, 37, 18, 24, 17, 15, 22)))
CDM = {2006: 175, 2007: 71, 2008: 36, 2009: 56, 2010: 99, 2011: 16, 2017: 8}   # transaction part of the bars
DELIVERED = 165000         # contracted tonnes, delivered 2007-18 [S]
VERIFIED = 181650          # registry issue for the period to 1 Dec 2017 [U: search extract of the registry page]
VER_2011 = 73339           # first issue [S]; temporary credits are cumulative, so the two are not added
nominal = 1e3 * sum(COST.values())
real = 1e3 * sum(to2025(c, y) for y, c in COST.items())
startup = to2025(653303, 2008)
pace = VERIFIED / 11
tonnes = {y: VER_2011 / 5 if y <= 2011 else (VERIFIED - VER_2011) / 6 for y in range(2007, 2018)}
tonnes30 = {**tonnes, **{y: pace for y in range(2018, 2037)}}
def level(t, r):
    pv = lambda d, f: sum(f(v, y) * (1 + r) ** -(y - 2006) for y, v in d.items())
    return 1e3 * pv(COST, to2025) / pv(t, lambda v, y: v)
humbo = [
    ["check: non-transaction cost 2006-10, thousand nominal USD (World Vision reports 653)",
     sum(COST[y] - CDM[y] for y in range(2006, 2011))],
    ["total cost 2006-17, nominal USD", nominal], ["total cost 2006-17, 2025 USD", real],
    ["start-up spending only / delivered tonnes, nominal", 653303 / DELIVERED],
    ["start-up spending only / delivered tonnes, 2025$", startup / DELIVERED],
    ["start-up spending only / verified tonnes, 2025$", startup / VERIFIED],
    ["all cash cost / verified tonnes, nominal", nominal / VERIFIED],
    ["all cash cost / verified tonnes, 2025$", real / VERIFIED],
    ["all cash cost / delivered tonnes, 2025$", real / DELIVERED],
    ["verified share of the 338,000 t forecast for 2017", VERIFIED / 338000],
    ["30 years at verified pace, tonnes", pace * 30],
    ["30 years at verified pace, undiscounted, 2025$ per t", real / (pace * 30)],
    ["30 years at verified pace, 5% discount, 2025$ per t", level(tonnes30, 0.05)],
    ["30 years at verified pace, 7.5% discount, 2025$ per t", level(tonnes30, 0.075)],
    ["30 years at the design forecast (880,000 t), undiscounted, 2025$ per t", real / 880000],
]
out("humbo.csv", ["quantity", "value"], [[k, round(v, 2)] for k, v in humbo])

# 6. Ledger
H = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
full_mid = adders[3][6]
L = [
 ["reforestation","natural regeneration, Busch 2024","model on 355 reported implementation costs","2020","","","<=5 (2025$) before omitted costs",f"{full_mid} for a $5 base tonne with transaction+buffer+leakage","C",f"{supply[0][3]*1000:.0f}-{supply[0][4]*1000:.0f}","implementation; opportunity cost","MRV; transaction; buffer; leakage; offsite","land; permanence","busch2024,busch_data","D"],
 ["reforestation","assisted regeneration, Humbo Ethiopia","actual spending to 2011, planned after; registry tonnes","2006-2017",f"{nominal/VERIFIED:.1f} (nominal)","",f"{real/VERIFIED:.1f}-{real/DELIVERED:.1f}",f"{real/(pace*30):.1f} only if 30 years are undiscounted","C",f"{pace/1e6:.3f}","establishment; implementation; training; carbon-market transaction costs","unpaid community labour; grazing given up; costs after 2017; buffer","small scale; reversal","humbo_dfid,biocf,humbo_ox,humbo_reg","D"],
 ["reforestation","A/R, Global Timber Model, Austin 2020","economic model","2015 [A]","5 (starting carbon price)","","6.8 if 2015$","","C","125-271","opportunity cost via land rents; management; timber revenue is credited; no forest leakage by construction","transaction; MRV","land rent","austin2020,austin_data","S"],
 ["reforestation","NCS low-cost tier, Griscom 2017","literature synthesis with judged cost tiers","2015","","","<=10 tier: zero","","C","0 at <=10","not itemised","not itemised","land","griscom2017,griscom_si","S"],
 ["soil carbon","conservation agriculture + grazing, Griscom","literature synthesis","2015","<=10","","<=10","","C","381 at <=10","not itemised","MRV; reversal","saturation; reversal; MRV","griscom_si,kim2008,mrv_soil","S"],
 ["wood burial","Wood Vault, waste wood","engineering estimate","2022","13-22","","10-50","","B [A]","","land; construction; operation incl. monitoring; haul","transaction; life-cycle emissions; harvest if not waste","residue supply; durability unproven","zeng2022","S"],
 ["wood burial","forest burial, Zeng 2008","desk estimate","2008","14 (7-27)","","14 (7-27)","","B [A]","","harvest scaled from logging cost; allowance for trenching and roads","emissions; MRV; land","labour; ecology","zeng2008","S"],
 ["biochar","crop residues","supplier survey (breakeven) / NCS synthesis","2025","143 average breakeven","","143","50 (lowest survey answer)","B [A]","0 in Griscom <=10 tier","supplier-defined","independent audit","feedstock","cdrfyi,griscom_si","S"],
 ["bio-oil injection","Charm offtake","contract price","2024-2030","473 average","","473","","A [A]","0.112 Mt total contracted","removal and MRV","independent cost audit","cost","frontier,charm","D"],
 ["ocean iron","deployment models","model; no commercial programme","2024-2025","180-205","","180-205","25","B-C [A]","1-10 (modelled)","ships; iron; research-vessel MRV","proven export; ecological liability","export efficiency; verification","ward2025,emerson_pr,boyd2008","S"],
 ["macroalgae sinking","farmed seaweed","techno-economic model","2022","480-540","","480-540 under most optimistic assumptions","","B [A]","","farming; transport; air-sea uptake","ecological MRV","farm cost; uptake fraction","deangelo2022,coleman2022","S"],
 ["peat / blue carbon","restoration","NCS synthesis","2015","","","coastal restoration: zero at <=10","","C","","","most peat benefit is avoided emissions","area","griscom_si","S"],
]
out("ledger.csv", H, L)

S = [("busch2024","https://www.nature.com/articles/s41558-024-02068-1","main text, methods, Fig. 4 image","opened"),
("busch_data","https://zenodo.org/records/11372275","11_MAC_curves_consolidated.xlsx: Description, Core results, Other results, alt1-alt15","opened"),
("cpi","https://www.minneapolisfed.org/about-us/monetary-policy/inflation-calculator/consumer-price-index-1913-","annual averages 2006-2025","opened"),
("humbo_dfid","https://assets.publishing.service.gov.uk/media/57a08a85e5274a27b2000639/AfricanAgCarbon-CaseStudy-Humbo.pdf","project finances, Table 2","opened"),
("humbo_ox","https://gpg.oxfordeconomics.com/projects/HumboAssistedNaturalRegenerationProject.html","delivery of 165,000 t (citing a World Bank IEG case study, not itself read)","opened"),
("humbo_blog","https://blogs.worldbank.org/en/climatechange/how-small-grant-helped-lead-way-greener-landscape-humbo-ethiopia","73,339 credits issued; forecasts","opened"),
("humbo_reg","https://cdm.unfccc.int/Projects/DB/JACO1245724331.7/view","blocked for direct reading; 181,650 seen in a search extract only","could_not_open"),
("biocf","https://documents1.worldbank.org/curated/en/327231468336659605/pdf/765660WP0Bioca00Box374386B00PUBLIC0.pdf","paras 3.7, 6.21-6.27, Table 6.1, Figs 6.4 and 6.6","opened"),
("macintosh2024","https://www.nature.com/articles/s43247-024-01313-x.pdf","results and methods","opened"),
("atlantic2020","https://hal.inrae.fr/hal-02969261v1","abstract","opened"),
("carbonplan2023","https://carbonplan.org/blog/buffer-update-three","full post","opened"),
("carbonplan2025","https://carbonplan.org/blog/lionshead-fifth-anniversary","full post","opened"),
("pearson_t3","https://link.springer.com/article/10.1007/s11027-013-9469-8/tables/3","Table 3","opened"),
("busch2019","https://www.nature.com/articles/s41558-019-0485-x","abstract only (paywalled)","opened"),
("griscom2017","https://pmc.ncbi.nlm.nih.gov/articles/PMC5676916/","full text","opened"),
("griscom_si","https://bpb-us-e1.wpmucdn.com/blogs.cornell.edu/dist/2/7553/files/2017/11/Griscom2017_Natural-climate-solutions_and_supplement-1be1idj.pdf","Table S4, pp 22-27; methods","opened"),
("austin2020","https://pmc.ncbi.nlm.nih.gov/articles/PMC7708837/","full text","opened"),
("austin_data","https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-020-19578-z/MediaObjects/41467_2020_19578_MOESM4_ESM.xlsx","sheet 1, Total rows","opened"),
("roe2021","https://pmc.ncbi.nlm.nih.gov/articles/PMC9293189/","full text, only <=$100 potentials","opened"),
("zeng2022","https://repository.library.noaa.gov/view/noaa/58644/noaa_58644_DS1.pdf","abstract, Tables 3-4","opened"),
("zeng2008","https://pmc.ncbi.nlm.nih.gov/articles/PMC2266747/","full text","opened"),
("markels2001","https://webarchive.library.unt.edu/web/20130302180654id_/http://netl.doe.gov/publications/proceedings/01/carbon_seq/p25.pdf","full poster","opened"),
("boyd2008","https://www.vliz.be/imisdocs/publications/ocrd/141438.pdf","p. 217, Fig. 2","opened"),
("harrison2013","https://www.inderscienceonline.com/doi/abs/10.1504/IJGW.2013.055360","HTTP 403; figure from search snippet only","could_not_open"),
("nasem2022","https://www.nationalacademies.org/read/26278/chapter/11","bot check page","could_not_open"),
("emerson2024","https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2023EF003732","HTTP 403; abstract figures seen in a search extract; range confirmed in ward2025","could_not_open"),
("emerson_pr","https://www.eurekalert.org/news-releases/1039584","official news release (403 on the second check)","opened"),
("ward2025","https://public-pages-files-2025.frontiersin.org/journals/climate/articles/10.3389/fclim.2025.1509367/xml","first 100k characters","opened"),
("deangelo2022","https://pmc.ncbi.nlm.nih.gov/articles/PMC9873559/","full text","opened"),
("coleman2022","https://par.nsf.gov/servlets/purl/10438576","abstract, cost tables","opened"),
("cdrfyi","https://cdr.fyi/blog/cdr-pricing-survey-jan-2025","survey figures","opened"),
("frontier","https://frontierclimate.com/writing/first-offtake","offtake announcement","opened"),
("charm","https://charmindustrial.com/blog/learnings-from-the-field","MRV costs","opened"),
("pearson2014","https://link.springer.com/article/10.1007/s11027-013-9469-8","abstract and introduction","opened"),
("badgley2022","https://www.frontiersin.org/journals/forests-and-global-change/articles/10.3389/ffgc.2022.930426/pdf","methods, Fig. 1","opened"),
("murray2004","https://econpapers.repec.org/RePEc:uwp:landec:v:80:y:2004:i:1:p:109-124","abstract page; numeric range not verified","opened"),
("kim2008","https://agecoresearch.tamu.edu/mccarl/wp-content/uploads/sites/4/2023/12/1136.pdf","author preprint, sec. 4","opened"),
("groom2023","https://www.exeter.ac.uk/v8media/research/leep/documents/events/leepat10/LEEP10-social-value-offsets-poster.pdf","authors' poster (Nature paper not read)","opened"),
("mrv_soil","https://research.dial.uclouvain.be/bitstreams/17fb593b-88c4-4bff-a9e7-807c2e9f8976/download","cost results","opened"),
("smith2016","https://core.ac.uk/download/78911648.pdf","HTTP 403","could_not_open"),
("ipcc_ar6_ch12","https://www.ipcc.ch/report/ar6/wg3/chapter/chapter-12/","HTTP 403","could_not_open")]
out("sources.csv", ["key","url","what_was_read","date_opened","status"], [[k,u,w,"2026-12-31",s] for k,u,w,s in S])

if __name__ == "__main__":
    for r in supply: print("supply", r)
    print("sensitivity at 2025$5, Gt", sens)
    for k, v in humbo: print("humbo", k, round(v, 2))
    for r in adders: print("adder", r)
    for r in perm: print("perm", r)
    for k, v in conv.items(): print("conv", k, round(v, 3))
