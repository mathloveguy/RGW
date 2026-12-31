#!/usr/bin/env python3
"""Rebuild table.csv and sources.csv for claims_e20 (stdlib only, no network).

Columns keep four kinds of number apart: delivered_price (a sale, contract or
list price; `status` says whether tonnes were delivered), evidenced_cost
(published cost with checkable detail), auction_price (public procurement) and
stated_target (target, design or model). A figure sits in exactly one of them.
All values are USD per tonne CO2 unless `unit` says otherwise. Price years are
as published; no inflation adjustment.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- inputs -------------------------------------------------------------
TARGET = 20.0
EUR_USD = 1.15                 # [A] as in ../claims
EUR_PER_SEK = 0.08729          # [S] EU decision SA.107009, footnote 17 (April 2024)
DKK_PER_EUR = 874.75 / 117     # [D] from the Aalborg figures in a search summary [U]
SEK_USD = EUR_PER_SEK * EUR_USD
DKK_USD = EUR_USD / DKK_PER_EUR
CRF_RATE, CRF_YEARS = 0.075, 25  # [A]
CRF_FLAT = 0.075  # study convention: flat 7.5% of capital a year

VAULTED_USD, VAULTED_T = 58.3e6, 152480      # [S]
PLANETARY_USD, PLANETARY_T = 31.3e6, 115211  # [S]
NULIFE_USD, NULIFE_T = 44.2e6, 122000        # [S]
DK = [("BioCirc", 968.5, 130700), ("Bioman", 1117.5, 25000),
      ("Carbon Capture Scotland", 2600.0, 4650)]  # [S]
SE1_SEK, SE1_T = 20e9, 11e6    # [S] "just over 20 billion", "over 11 million"
SE2_SEK, SE2_T = 9.3e9, 5.75e6 # [S]
SE_EST = (1100, 2000)          # [S] SEK/t, pre-auction estimate from plant owners
EXERGI_CAPEX_SEK, EXERGI_T = 13e9, 800000  # [S]
ORSTED_DKK, ORSTED_YEARS, ORSTED_T = 8.2e9, 20, 430000  # [S]
ORSTED_REPORTED_DKK = 890      # [S] trade press, "about"
# ADM Decatur second well: DOE-ADM final report DE-FE0001547 (30 Sep 2023), Table 1, page 7 [S]
ADM_TOTAL, ADM_OPS, ADM_T = 208275489, 43122718, 2829554
ADM_SOFTWARE, ADM_TRAINING = 19.0e6, 4276913  # [S] donated software (note 2); training building
ADM_YEARS = 5.48               # [D] 7 Apr 2017 to 30 Sep 2022
ADM_CAP_IDX = 128.893 / 94.771 # [A] price year 2013; GDP deflator to 2025, ../basis/indices.csv
ADM_OPS_IDX = 128.893 / 105.377  # [A] price year 2020, same index
ADM_NET = 0.90                 # [N] net factor, ../replication/fermentation
FS_CAPEX_BRL, FS_T, BRL_USD = 552e6, 423000, 0.18  # [S], [S] design capacity, [U] rate implied in a search summary
LEARNING = (0.05, 0.10)        # [N] ../levers/learning, after Sievert 2024

def crf(r, n):
    return r / (1 - (1 + r) ** -n)

def doublings(start, lr, target=TARGET):
    return math.log(target / start) / math.log(1 - lr)

rows = []
def add(part, method, item, col, value, tag, src, status, unit="USD/t", cls=""):
    cols = {c: "" for c in ("delivered_price", "evidenced_cost", "auction_price", "stated_target", "other")}
    cols[col] = value
    rows.append(dict(part=part, method=method, item=item, **cols, unit=unit,
                     durability_class=cls, tag=tag, source_key=src, status=status))

def r(x, n=3):
    return float(f"{x:.{n}g}")

D, C, A, T, O = "delivered_price", "evidenced_cost", "auction_price", "stated_target", "other"

# ---- A. delivered and contracted prices ---------------------------------
add("A","DAC","Stripe-Climeworks 2020, 322.5 t",D,775,"S","stripe2020","contract; delivery not checked",cls="A")
add("A","DAC","Google-Holocene, before the $180 tax credit",D,280,"N","claims","contract, not delivered",cls="A")
add("A","DAC","CDR.fyi average of disclosed prices",D,516,"S","cdrfyi","market average, mostly future delivery",cls="A")
add("A","BECCS / fermentation","Gevo web list price, 1 t upward",D,200,"S","gevo_list","list price; issued credits; plant also earns 45Z fuel tax credits",cls="A")
add("A","BECCS / fermentation","Senken benchmark, delivered within 12 months, low (EUR 105-170)",D,120,"S","senken","broker's price range, not an identified sale",cls="A")
add("A","BECCS / fermentation","Senken benchmark, delivered within 12 months, high",D,195,"S","senken","broker's price range, not an identified sale",cls="A")
add("A","BECCS / fermentation","ClimeFi median, bioethanol CCS, 2026-28 vintages",D,130,"S","climefi","offer-side median; US plants can also earn tax credits",cls="A")
add("A","BECCS / fermentation","ClimeFi median, other BECCS",D,412,"S","climefi","offer-side median",cls="A")
add("A","BECCS / fermentation","Gevo management, voluntary market range, low (March 2026)",D,100,"S","gevo_q4","statement about the market, not a sale",cls="A")
add("A","BECCS / fermentation","Gevo management, voluntary market range, high (March 2026)",D,300,"S","gevo_q4","statement about the market, not a sale",cls="A")
add("A","BECCS / fermentation","FS, Brazil, corn ethanol, about 50,000 credits sold forward",D,150,"S","fs_brasilenergia;fs_h2","contract; no delivery found; public development loans",cls="A")
add("A","BECCS / fermentation","JPMorgan-CO280, 450,000 t ('below')",D,200,"U","search","contract ceiling, not delivered",cls="A")
add("A","DAC","Google-Holocene, what the buyer pays, 100,000 t",D,100,"N","claims","contract; $180 tax credit on top; not delivered",cls="A")
add("A","BECCS / fermentation","CDR.fyi average",D,220,"S","cdrfyi","market average",cls="A")
add("A","biochar","Carbonmark listing 16 Dec 2026, 180 t",D,87.48,"S","carbonmark","asking price; issued credits",cls="B")
add("A","biochar","Puro biochar index, Nov 2026",D,r(121.93*EUR_USD),"D","puro_index","index of trades",cls="B")
add("A","biochar","CDR.fyi average",D,136,"S","cdrfyi","market average",cls="B")
add("A","buried or cast biomass","Graphyte, 'already selling' (April 2024); 450 t later delivered to Frontier, their price not stated",D,100,"S","canary;frontier_portfolio","company statement",cls="B")
add("A","biochar","multi-year contracts, low (Platts, October 2025)",D,80,"S","senken_pdf","second-hand; contract, not delivered",cls="B")
add("A","biochar","multi-year contracts, high (Platts, October 2025)",D,120,"S","senken_pdf","second-hand; contract, not delivered",cls="B")
add("A","buried or cast biomass","CDR.fyi average, biomass direct storage",D,61,"S","cdrfyi","market average; sales behind it not found",cls="B")
add("A","buried or cast biomass","CDR.fyi average, biomass direct storage, April 2026",D,74,"S","cop31","market average, second-hand",cls="B")
add("A","buried or cast biomass","State of CDR average, biomass burial, 2024",D,101,"S","socdr","few public prices",cls="B")
add("A","buried or cast biomass","State of CDR average, biomass burial, 2025",D,127,"S","socdr","few public prices",cls="B")
add("A","buried or cast biomass","Carbon Sequestration Inc, Texas, 1,100 t (February 2024)",D,126,"S","csi","company statement: sold and transferred",cls="B")
add("A","bio-oil / slurry injection","Vaulted contract average 58.3M USD / 152,480 t; 68,651 t delivered (all buyers' price not stated)",D,r(VAULTED_USD/VAULTED_T),"D","vaulted_pr;frontier_portfolio","contract; partly delivered",cls="A")
add("A","bio-oil / slurry injection","Stripe-Charm 2020, 416 t",D,600,"S","stripe2020","contract",cls="A")
add("A","enhanced weathering","Frontier contract range, low end",D,270,"S","frontier_pathway","contract",cls="A")
add("A","enhanced weathering","CDR.fyi average",D,352,"S","cdrfyi","market average",cls="A")
add("A","enhanced weathering","Stripe-Vesta 2020 olivine sand, 3,333 t prepaid",D,75,"S","stripe2020","prepayment; delivery not found",cls="A")
add("A","alkalinity (ocean, river, wastewater)","Frontier-Planetary 31.3M USD / 115,211 t",D,r(PLANETARY_USD/PLANETARY_T),"D","planetary","contract average; 6,424 t delivered to Frontier, at most about 1,750 t of it under an earlier prepurchase",cls="A")
add("A","alkalinity (ocean, river, wastewater)","CDR.fyi average",D,395,"S","cdrfyi","market average",cls="A")
add("A","mineralization of wastes","Stripe-CarbonCure 2020, CO2 into concrete, 2,500 t",D,100,"S","stripe2020","contract; delivery not found",cls="A")
add("A","mineralization of wastes","CDR.fyi average, mineralization",D,392,"S","cdrfyi","market average",cls="A")
add("A","other: biowaste","Frontier-NULIFE 44.2M USD / 122,000 t",D,r(NULIFE_USD/NULIFE_T),"D","nulife","contract",cls="A")
add("A","other: marine biomass","CDR.fyi average, marine biomass",D,250,"S","cdrfyi","market average",cls="")
add("A","other: direct ocean removal","CDR.fyi average",D,1331,"S","cdrfyi","market average",cls="A")

# evidenced cost
add("A","DAC","no audited cost per net tonne found",C,"","S","claims","none")
add("A","BECCS / fermentation","ADM Decatur: all project spending over tonnes to Sept 2022",C,r(ADM_TOTAL/ADM_T,4),"S","adm_final","operator's report to DOE; gross tonnes; nominal dollars; all capital charged to six years",cls="A")
add("A","BECCS / fermentation","ADM Decatur: operating spending only",C,r(ADM_OPS/ADM_T,4),"S","adm_final","as above; not stated whether electricity is all included",cls="A")
adm_cap = ADM_TOTAL - ADM_OPS
def adm(cap, i=1, o=1): return cap*CRF_FLAT*ADM_YEARS/ADM_T*i + ADM_OPS/ADM_T*o
add("A","BECCS / fermentation","ADM Decatur: 7.5% a year on capital plus operating, nominal, gross tonne",C,r(adm(adm_cap)),"D","adm_final","no older compressor, registry, closure, insurance or later repairs",cls="A")
add("A","BECCS / fermentation","ADM Decatur: same in 2025 dollars per net tonne",C,r(adm(adm_cap,ADM_CAP_IDX,ADM_OPS_IDX)/ADM_NET),"D","adm_final","as above; price years and net factor assumed",cls="A")
add("A","BECCS / fermentation","ADM Decatur: same, without donated software and training building",C,r(adm(adm_cap-ADM_SOFTWARE-ADM_TRAINING,ADM_CAP_IDX,ADM_OPS_IDX)/ADM_NET),"D","adm_final","as above",cls="A")
add("A","BECCS / fermentation","FS, Brazil: capital charge only, BRL 552M, 423,000 t/y",C,r(FS_CAPEX_BRL*BRL_USD*CRF_FLAT/FS_T),"D","fs_brasilenergia","investment at full design output; exchange rate from a search summary",cls="A")
add("A","BECCS / fermentation","Exergi: capital charge only, SEK 13bn, 800,000 t/y, 7.5%, 25 y",C,r(EXERGI_CAPEX_SEK*crf(CRF_RATE,CRF_YEARS)/EXERGI_T*SEK_USD),"D","exergi_ar","investment budget, not an outturn; energy and O&M excluded",cls="A")
add("A","BECCS / fermentation","Exergi: same capital at the study's flat 7.5% a year",C,r(EXERGI_CAPEX_SEK*CRF_FLAT/EXERGI_T*SEK_USD),"D","exergi_ar","investment budget, not an outturn; energy and O&M excluded",cls="A")
add("A","BECCS / fermentation","Sweden pre-auction estimate, low",C,r(SE_EST[0]*SEK_USD),"D","eu_decision","consultation estimate, not audited",cls="A")
add("A","BECCS / fermentation","Sweden pre-auction estimate, high",C,r(SE_EST[1]*SEK_USD),"D","eu_decision","consultation estimate, not audited",cls="A")
add("A","buried or cast biomass","Carbon Lockdown, 100 t, 50-mile haul",C,105,"U","search","search summary only; original not found",cls="B")

# public auctions
for n, p, t in DK:
    add("A","BECCS / fermentation",f"Danish NECCS 2024: {n}, {t} t/y, {p} DKK/t support",A,r(p*DKK_USD),"D","ens_neccs","support awarded; credit sales may add income",cls="A")
dk_avg = sum(p*t for _,p,t in DK)/sum(t for *_,t in DK)
add("A","BECCS / fermentation","Danish NECCS 2024, volume-weighted support",A,r(dk_avg*DKK_USD),"D","ens_neccs","support only",cls="A")
add("A","BECCS / fermentation","Danish CCUS fund 2023: Orsted, DKK 8.2bn / 20 y / 430,000 t",A,r(ORSTED_DKK/ORSTED_YEARS/ORSTED_T*DKK_USD),"D","orsted_press","support only; the seller says credit sales are also needed",cls="A")
add("A","BECCS / fermentation","same, rate as reported, about DKK 890",A,r(ORSTED_REPORTED_DKK*DKK_USD),"D","orsted_press","does not match the total above; unexplained",cls="A")
add("A","BECCS / fermentation","Sweden round 1 (Jan 2025): award / tonnes (not the bid)",A,r(SE1_SEK/SE1_T*SEK_USD),"D","sea_r1","up to; net of expected other revenue",cls="A")
add("A","BECCS / fermentation","Sweden round 2 (Oct 2026): award / tonnes (not the bid)",A,r(SE2_SEK/SE2_T*SEK_USD),"D","sea_r2","up to",cls="A")
add("A","DAC","US DOE purchase pilot: no clearing price found",A,"","U","search","none")
add("A","all","Canada 2026 standing offers, 19 projects: prices not published",A,"","U","search","none")

# ---- B. claims at or below 50 -------------------------------------------
B = [
 ("ocean iron","Emerson 2024, no verification",1.9,"model, best case","N","claims","replication/ocean"),
 ("ocean iron","Emerson 2024 with verification, low",5.7,"model, best case","N","claims","replication/ocean"),
 ("ocean fertilization","State of CDR 2026, 'under 10'",10,"model, high-efficiency end","N","claims","replication/ocean"),
 ("biochar, China","Han et al. 2026, bioenergy crops on abandoned land",9.6,"model; revenue treatment not read","S","press_news","replication/biomass (no China crop case)"),
 ("DAC","Sievert 2024 single learning rate (authors reject it)",16,"model, rejected","N","claims","levers/learning"),
 ("DAC","NASEM 2019 lower bound, second-hand",18,"model","N","claims","frontier"),
 ("buried wood","Zeng-Hausmann 2022, range low (mid 30)",10,"design estimate; urban wood arrives free","S","zeng2022","replication/biomass"),
 ("buried wood","Zeng-Hausmann 2022, 1 ha unit table, low",12,"design estimate","S","zeng2022","replication/biomass"),
 ("enhanced weathering","Mannheim / Holler-Reichelstein dunite, low",29,"model, before monitoring","N","claims","replication/croprock"),
 ("enhanced weathering","Vesta 'as little as'",35,"developer claim","N","claims","replication/slag (nearest)"),
 ("DAC","Prometheus, Global Thermostat 'under 50'",50,"developer claim, capture only","N","claims","machine notes"),
 ("bio-oil","Charm long-run target",50,"company target","U","search","sweep_e20"),
]
for m, item, v, kind, tag, src, cover in B:
    add("B",m,item,T,v,tag,src,f"{kind}; covered by {cover}")
add("B","BECCS","Microsoft-C2X, 'USD 30M for 3.6 Mt' (REJECTED)",O,r(30/3.6),"S","c2x_repost","rejected: only a repost site has it; the original article and company text give no price")
add("B","concrete mineralization","market-report page, 2025 credits, low",O,40,"S","dataintelo","publisher names no source; not used")
add("B","concrete mineralization","market-report page, 2025 credits, high",O,85,"S","dataintelo","publisher names no source; not used")
add("B","concrete mineralization","CarbonCure credits, blog range, low",O,50,"S","regreener","credit also counts avoided cement; not a removal price")
add("B","mixed biochar, concrete, wood","Puro first auction May 2019, volume-weighted EUR 26.92",D,r(26.92*EUR_USD),"D","puro_auction","real trades; permanence only 50 years or more; no per-method price",cls="mixed, not A")
add("B","mixed biochar, concrete, wood","Puro auctions, October 2019, EUR 22.67",D,r(22.67*EUR_USD),"D","puro_slides","real trades; same limits",cls="mixed, not A")

# ---- C. short-lived -------------------------------------------------------
for item, v, tag, src in [("ARR rated BB or lower, H1 2026",9.12,"S","sylvera_q2"),
    ("ARR rated BBB+ , H1 2026",28.55,"S","sylvera_q2"),
    ("ARR rated BB or lower, Q3 2026",12.80,"S","sylvera_q3"),
    ("ARR rated BBB+, Q3 2026",23.47,"S","sylvera_q3")]:
    add("C","afforestation, reforestation",item,D,v,tag,src,"retired-credit average; contents not stated",cls="C")
add("C","afforestation, reforestation","Carbonmark listing, lowest (Paraguay, 2000 vintage)",D,6.94,"S","carbonmark","asking price",cls="C")
add("C","forests, all types","State of CDR average, 2025",D,17,"S","socdr","contracted credits; contents not stated",cls="C")
add("C","afforestation, reforestation","Senken Q4 2026 range low, EUR 18",D,r(18*EUR_USD),"D","senken","credits delivered within a year, ex VAT; storage up to 100 years",cls="C")
add("C","afforestation, reforestation","Senken Q4 2026 range high, EUR 35",D,r(35*EUR_USD),"D","senken","same",cls="C")

# ---- D. gaps, trend, learning --------------------------------------------
for item, v in [("biochar asking price (class B)",87.48),("Graphyte statement (class B)",100),
                ("Senken BECCS benchmark, low (class A)",120),("ClimeFi bioethanol median (class A)",130),
                ("Danish weighted support (class A)",r(dk_avg*DKK_USD)),("Gevo list price (class A)",200),
                ("Vaulted contract average (class A)",r(VAULTED_USD/VAULTED_T)),("DAC average",516)]:
    add("D","gap to 20",item,O,r(v/TARGET),"D","table","ratio of the figure to 20",unit="times")
for lr in LEARNING:
    for start in (100, 200, 500):
        add("D","learning",f"doublings from {start} to 20 at {int(lr*100)}% per doubling",O,r(doublings(start,lr)),"D","learning","",unit="doublings")
        add("D","learning",f"cumulative output multiple from {start} at {int(lr*100)}%",O,r(2**doublings(start,lr),2),"D","learning","",unit="times")
for item, v, unit, src, tag in [
    ("all-durable average 2023",490,"USD/t","cdrfyi2024","N"),
    ("all-durable average 2024",320,"USD/t","cdrfyi2024","N"),
    ("home-page price, read 31 Dec 2026",335,"USD/t","cdrfyi","S"),
    ("Puro composite index Nov 2026",130.33,"EUR/t","puro_index","S"),
    ("Puro composite, change since January",-3.52,"percent","puro_index","S"),
    ("Puro biochar, change since January",-8.21,"percent","puro_index","S"),
    ("Puro composite, one-month change",-17.5,"percent","puro_index","S"),
    ("supplier 'reasonable profit' price change 2025-26: biochar",10,"percent","cdrfyi_pricing","S"),
    ("same: DACCS",11,"percent","cdrfyi_pricing","S"),
    ("same: BECCS",1,"percent","cdrfyi_pricing","S"),
    ("survey 2030 supplier breakeven, low",140,"USD/t","cdrfyi_survey","S"),
    ("survey 2030 supplier breakeven, high",340,"USD/t","cdrfyi_survey","S"),
    ("contracted durable volume",50.8,"Mt","cdrfyi","S"),
    ("delivered durable volume",1.9,"Mt","cdrfyi","S"),
    ("delivered to Frontier: Vaulted",68651,"t","frontier_portfolio","S"),
    ("delivered to all buyers: Graphyte",36693,"t","cdrfyi_graphyte","S"),
    ("delivered to Frontier: Graphyte",450,"t","frontier_portfolio","S"),
    ("delivered to Frontier: Planetary",6424,"t","frontier_portfolio","S")]:
    add("D","trend",item,O,v,tag,src,"",unit=unit)

# ---- sources -------------------------------------------------------------
S = [
 ("cdrfyi","https://www.cdr.fyi/","home page: prices by method, contracted and delivered","opened"),
 ("cdrfyi_pricing","https://www.cdr.fyi/reports/durable-cdr-pricing-2026-2030-abridged-report.pdf","abridged pricing report, pdftotext","opened"),
 ("cdrfyi_survey","https://www.cdr.fyi/blog/2025-cdr-market-survey-report","2030 supplier price ranges","opened"),
 ("cdrfyi_survey2026","https://www.cdr.fyi/blog/cdr-pricing-survey-may-2026","$100 by 2030 unlikely","opened"),
 ("cdrfyi2024","../claims/sources.csv","2023 and 2024 averages, as recorded in the claims note","sibling note"),
 ("cdrfyi_yir2025","https://www.cdr.fyi/blog/2025-year-in-review","404","could_not_open"),
 ("claims","../claims/README.md","last night's claim review","sibling note"),
 ("learning","../levers/learning/README.md","learning rates","sibling note"),
 ("table","table.csv","computed from rows above","derived"),
 ("stripe2020","https://stripe.com/blog/first-negative-emissions-purchases","four prices and tonnages","opened"),
 ("gevo_list","https://gevocarbon.com/buy-now/","$200 per tonne","opened"),
 ("gevo_10q","https://www.sec.gov/Archives/edgar/data/0001392380/000162828026072816/gevo-20260930.htm","first 100,000 characters: no CDR price or cost per tonne; second session: 403","opened"),
 ("carbonmark","https://www.carbonmark.com/post/carbon-removal-credits-buyers-guide","durable listings","opened"),
 ("puro_index","https://puro.earth/buy-carbon-credits/removal-certificate-corc/carbon-removal-indexes/","Nov 2026 index; signs of changes inferred","opened"),
 ("puro_auction","https://www.linkedin.com/pulse/puro-auction-1-everything-happened-antti-vihavainen","EUR 26.92","opened"),
 ("fow","https://www.fow.com/insights/3698841-the-fluctuating-fortunes-of-the-carbon-removal-market","same figure; 50 and 100 year minimums","opened"),
 ("puro_slides","https://www.ieabioenergy.com/wp-content/uploads/2019/10/12_Tikkanen-Puro.pdf","EUR 22.67; minimum 50 years","opened"),
 ("canary","https://www.canarymedia.com/articles/carbon-capture/burying-plant-waste-removes-co2-from-the-air.-but-can-it-scale","Graphyte $100","opened"),
 ("frontier_portfolio","https://frontierclimate.com/portfolio","contracted and delivered tons by supplier","opened"),
 ("frontier_pathway","https://frontierclimate.com/pathway","price ranges by pathway","opened"),
 ("frontier_graphyte","https://frontierclimate.com/portfolio/graphyte","404","could_not_open"),
 ("frontier_vaulted","https://frontierclimate.com/portfolio/vaulted-deep","404","could_not_open"),
 ("vaulted_pr","https://www.prnewswire.com/news-releases/frontier-buyers-sign-58-3m-offtakes-with-vaulted-deep-302132437.html","$58.3M, 152,480 t","opened"),
 ("planetary","https://frontierclimate.com/writing/planetary","$31.3M, 115,211 t; <$100 path","opened"),
 ("nulife","https://frontierclimate.com/writing/nulife","$44.2M, 122,000 t","opened"),
 ("exergi_frontier","https://frontierclimate.com/writing/exergi","no price disclosed; <$100 long-run aim","opened"),
 ("exergi_ar","https://www.stockholmexergi.se/arsredovisning-2025/files/PDF/annualreport_2025_en.pdf","investment level SEK 13 billion","opened"),
 ("sea_r1","https://www.energimyndigheten.se/en/news/2025/20-billion-to-capture-and-store-over-11-million-tons-of-biogenic-carbon-dioxide/","round 1","opened"),
 ("sea_r2","https://via.tt.se/pressmeddelande/4599762/energimyndigheten-beviljar-93-miljarder-kronor-i-bio-ccs-stod-for-att-lagra-575-miljoner-ton-koldioxid?publisherId=3236218","round 2; no per-tonne bid","opened"),
 ("eu_decision","https://ec.europa.eu/competition/state_aid/cases1/202451/SA_107009_141.pdf","C(2024) 4582, recitals 26, 35, 79, 97","opened"),
 ("ens_neccs","https://ens.dk/en/press/three-new-ccs-projects-have-been-pledged-support-capture-and-store-biogenic-co2","three support rates","opened"),
 ("ens_orsted","https://ens.dk/en/node/4316","404; Orsted rate not found","could_not_open"),
 ("ted","https://ted.europa.eu/en/notice/342907-2023/pdf","returned empty","could_not_open"),
 ("zeng2022","https://repository.library.noaa.gov/view/noaa/58644/noaa_58644_DS1.pdf","abstract and Tables 3-4; second session: 403","opened"),
 ("press_news","https://press-news.org/222072-biochar-from-energy-crops-could-remove-co2-at-9-60-per-ton-in-china.html","press account only; journal article not opened","opened"),
 ("sylvera_q2","https://www.sylvera.com/blog/q2-2026-carbon-data-snapshot","ARR by rating","opened"),
 ("sylvera_q3","https://www.sylvera.com/blog/q3-2026-carbon-data-snapshot","ARR by rating","opened"),
 ("senken","https://www.senken.io/academy/carbon-credit-price","ARR range","opened"),
 ("charm_tech","https://charmindustrial.com/resources/technology","cites a study: $146/t at 1,000 units","opened"),
 ("adm_final","https://www.osti.gov/servlets/purl/2315702","final report DE-FE0001547, Table 1 (image, read by eye) and Table 2","opened"),
 ("climefi","https://www.climefi.com/blog-posts/bioethanol-ccs-and-the-near-term-cdr-trade-off","bioethanol median, issuance, tax credits; 14 Dec 2026","opened"),
 ("climefi_index","https://www.climefi.com/resources/cdr-price-index","prices are indicative offers; numbers not shown","opened"),
 ("gevo_q4","https://www.fool.com/earnings/call-transcripts/2026/03/05/gevo-gevo-q4-2025-earnings-call-transcript","voluntary price range; tax credits","opened"),
 ("fs_h2","https://h2businessnews.com/fs-bioenergia-anuncia-la-primera-venta-futura-de-creditos-de-remocion-de-carbono-en-brasil/","average $150 per tonne of CO2; 30 Sept 2025","opened"),
 ("fs_brasilenergia","https://brasilenergia.azurewebsites.net/brasilenergia/rio-oil-gas-energy-2026/fs-quer-comecar-operar-planta-de-beccs-ainda-este-ano","$150; about 50,000 credits; BRL 552M","opened"),
 ("orsted_press","https://industrydecarbonization.com/news/denmarks-ccs-strategy-deliver-or-pay.html","DKK 8.2bn, 20 years, 430,000 t; about DKK 890","opened"),
 ("nordic","https://perspectives.cc/wp-content/uploads/2026/03/Helsinki_bioCCS_workshop_paper-1.pdf","support covers part of cost; page 7","opened"),
 ("senken_pdf","https://www.senken.io/reports/carbon-removal-prices-2026-2040-en.pdf","page 13: multi-year biochar $80-120, citing Platts","opened"),
 ("cop31","https://cop31tr.com/cdr-brief-issue-5-cdr-credits-supply-gaps-and-the-shape-of-the-market/","biomass storage about $74","opened"),
 ("socdr","https://www.stateofcdr.org/asset/State-of-Carbon-Dioxide-Removal-Edition-3_June-2026.pdf","Table 4.3, page 101","opened"),
 ("csi","https://www.carbonsequestration-inc.com/02202024","1,100 t at $126","opened"),
 ("cdrfyi_graphyte","https://www.cdr.fyi/supplier/graphyte","36,693 t delivered; under $100 cost claim","opened"),
 ("c2x_repost","https://gulfpress.net/technology/microsoft-buys-3-6m-metric-tons-of-carbon-removal-from-bioenergy-plant/","$30 million, 3.6M credits; unsupported","opened"),
 ("c2x_original","https://techcrunch.com/?p=3075667","no price given","opened"),
 ("dataintelo","https://dataintelo.com/report/mineralization-of-co2-in-concrete-market","$40-85, no source named","opened"),
 ("regreener","https://www.regreener.earth/blog/the-5-best-us-carbon-credit-projects-of-2026","CarbonCure $50-120, includes avoided cement","opened"),
 ("platts_biochar","https://www.spglobal.com/energy/en/news-research/latest-news/energy-transition/071125-asias-carbon-credit-developers-mull-industrial-biochar-price-cuts-to-boost-demand","403","could_not_open"),
 ("ieefa","https://ieefa.org/fact-sheet-carbon-dioxide-removal","403","could_not_open"),
 ("quest","https://open.alberta.ca/dataset/113f470b-7230-408b-a4f6-8e1917f4e608","cost-per-tonne file, 403; fossil CO2","could_not_open"),
 ("search","(web search summaries)","rows tagged U: no page opened","not opened"),
]

def write(name, header, data):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header); w.writerows(data)

head = ["part","method","item","delivered_price","evidenced_cost","auction_price","stated_target","other","unit","durability_class","tag","source_key","status"]
write("table.csv", head, [[x[h] for h in head] for x in rows])
write("sources.csv", ["key","url","what_was_read","date_opened","status"],
      [[k,u,w,"2026-12-31",s] for k,u,w,s in S])
for x in rows:
    print(x["part"], x["method"], "|", x["item"], "|", x["delivered_price"], x["evidenced_cost"], x["auction_price"], x["stated_target"], x["other"])
