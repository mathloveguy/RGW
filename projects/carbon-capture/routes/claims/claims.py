#!/usr/bin/env python3
"""Benchmark table of published and claimed air-CO2-removal costs (opened 31 Dec 2026).

Stdlib only, deterministic, no network. Writes claims.csv, ledger.csv, sources.csv
next to this file and prints every ratio and derived number used in README.md.
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = 5.0

# Assumed conversions [A]: rough US CPI factors to 2025 USD, and a round EUR->USD rate.
TO_2025 = {2016: 1.34, 2019: 1.26, 2020: 1.24, 2022: 1.10}
USD_PER_EUR = 1.15
C_TO_CO2 = 44.0 / 12.0

C = ["claim", "who", "year", "usd_per_t", "boundary", "storage_included", "energy_price",
     "crf_or_wacc", "scale", "evidence_class", "source_key", "tag", "note"]


def r(*v):
    assert len(v) == len(C), v[0]
    return dict(zip(C, v))


ns = "not stated"
CLAIMS = [
    # --- DAC: engineering studies and forecasts
    r("Liquid-solvent DAC, levelized capture", "Keith et al. (Carbon Engineering)", 2018, "94-232", "gross", "no (15 MPa or 0.1 MPa outlet)", "gas 3.5 $/GJ; power 30-60 $/MWh", "CRF 7.5-12.5%; 90% util.", "~1 Mt/y", "model with pilot data", "keith", "S", "p.1 summary and Table 2; 2016 USD; A 168-232, B 126-170, C 113-163, D 94-130"),
    r("Solid-sorbent DAC capture, conservative, hybrid PV-wind-battery, Morocco", "Fasihi, Efimova, Breyer", 2019, "EUR 222/133 (2020); 105/60 (2030); 69/40 (2040); 54/32 (2050) without/with free waste heat", "gross", "no (capture only per abstract)", "own PV-wind-battery model", ns, "mass deployment", "peer-reviewed model", "fasihi", "S", "abstract (OpenAlex record); full text not read"),
    r("DAC capture cost, large plant today", "IEA", 2022, "125-335", "gross", "no (compression yes; transport, storage, EPC no)", "power 75.6 $/MWh; gas 2.1 $/MBtu", "8%, 25 y, 90% CF", "1 Mt/y", "model", "iea2022", "S", "p.28 and footnote 15; ref. year 2020"),
    r("DAC could fall below this by 2030 in best sites", "IEA", 2022, "<100", "gross", ns, "low-cost renewables", ns, "large", "forecast", "iea2022", "S", "executive summary"),
    r("Net removal cost of DACS", "IEAGHG 2021 as cited by IEA", 2021, "200-700", "net", "yes", ns, ns, ns, "model (second-hand)", "iea2022", "S", "p.28 and footnote 12; IEAGHG report itself not opened"),
    r("DACS first plant (FOAK), solid sorbent, US nuclear", "Young et al.", 2023, "1300-3100", "net", "yes", "nuclear power", "location discount rate, 25 y, 90% CF", "FOAK", "model", "young", "S", "Results in context; 2019 USD"),
    r("DACS at Gt/y scale, four technologies", "Young et al.", 2023, "100-440 (KOH-Ca); 450-1350 (BPMED); 170-730 (sorbent); 100-540 (MgO)", "net", "yes", "lower bounds need 0.09 $/kWh power, 3 $/GJ gas", "location discount rate, 25 y, 90% CF", "1 Gt/y", "learning-curve model", "young", "S", "Conclusions; lower bounds need learning rates 15-19% and 50% lower energy; 2019 USD"),
    r("DACCS net removed at 1 Gt cumulative capacity", "Sievert, Schmidt, Steffen", 2024, "341 (226-544) liquid; 374 (281-579) solid; 371 (230-835) CaO", "net", "yes", "solar PV with storage 39 $/MWh; gas 5.6 $/GJ", "7%, 25 y", "1 Gt/y cumulative", "probabilistic model", "sievert_full", "S", "open-access full text p.984; multi-component curves; 5th-95th percentile; 2022 USD"),
    r("DACCS net removed at 1 Gt, single-component learning curves (authors reject this method as too optimistic)", "Sievert, Schmidt, Steffen", 2024, "165 (43-459) liquid; 36 (7-236) solid; 16 (2-123) CaO", "net", "yes", "solar PV with storage 39 $/MWh; gas 5.6 $/GJ", "7%, 25 y", "1 Gt/y cumulative", "naive extrapolation shown for comparison", "sievert_full", "S", "p.984: overlooks components that do not profit from additional deployment; same plants start at 670, 1282, 2481; 2022 USD"),
    r("End-to-end DAC with storage today; needed by 2050; status-quo outcome", "BCG", 2023, "600-1000 today; <200 needed; 300-400 status quo; <150 achievable as a stretch", "net", "yes", ns, ns, "Gt", "consultancy model", "bcg", "S", "web report text"),
    r("DAC today, mid-century, next-generation target", "IEA commentary", 2025, "500-1900 today; ~300 mid-century; 100 target", ns, ns, ns, ns, ns, "agency summary", "iea2025", "U", "search snippet; page returned 403"),
    r("DACCS gross levelized cost, systematic review", "van der Spek et al. 2025 via SoCDR 3rd ed.", 2026, "400-2500 now; 100-600 at Gt scale", "gross", "often incomplete", ns, ns, "current / Gt", "review (second-hand)", "socdr10", "S", "Ch.10 p.242-243 DACCS"),
    r("S-DAC and L-DAC break-even, US 2026 setting, AFTER the 45Q tax credit", "Mannheim working paper", 2026, "245-1076", "net", "see paper", ns, "investor WACC", "current projects", "working paper", "mannheim", "S", "p.2-3 and p.23; metric nets off tax subsidies; policy-free 2050 cases are 182-207; not peer-reviewed"),
    r("Generic solid sorbent, range; lower bound called perhaps not realistically achievable", "NASEM 2019 as quoted by Eisenberger and Realff", 2019, "18-1000 (first version); lower limit 25 in published version; mid-range 88-228", "gross", "no", ns, ns, "1 Mt/y", "committee model (second-hand)", "eisenberger", "S", "read second-hand in the preprint, p.6 and p.27; the NASEM chapter itself returned 403"),
    r("Carbon Negative Shot target (a goal, not a forecast)", "US DOE", 2025, "<100", "net", "yes, 100+ years", "n/a", "n/a", "Gt", "policy target", "doe_cns", "S", "'less than $100/net metric ton CO2e for both capture and storage'"),
    # --- contracted and disclosed prices
    r("Disclosed weighted average price: biomass direct storage", "CDR.fyi", 2026, 61, "net credit", "yes", "n/a", "n/a", "market", "transaction price", "cdrfyi", "S", "home page chart"),
    r("Disclosed weighted average price: biochar", "CDR.fyi", 2026, 136, "net credit", "yes", "n/a", "n/a", "market", "transaction price", "cdrfyi", "S", "home page chart"),
    r("Disclosed weighted average price: BECCS", "CDR.fyi", 2026, 220, "net credit", "yes", "n/a", "n/a", "market", "transaction price", "cdrfyi", "S", "home page chart"),
    r("Disclosed weighted average price: enhanced weathering", "CDR.fyi", 2026, 352, "net credit", "yes", "n/a", "n/a", "market", "transaction price", "cdrfyi", "S", "MBCCS 250, mineralization 392, alkalinity 395, biomass geological 403, direct ocean removal 1331"),
    r("Disclosed weighted average price: DACCS", "CDR.fyi", 2026, 516, "net credit", "yes", "n/a", "n/a", "market", "transaction price", "cdrfyi", "S", "home page chart"),
    r("All durable CDR average price, home-page headline", "CDR.fyi", 2026, 335, "net credit", "yes", "n/a", "n/a", "market", "transaction price", "cdrfyi", "S", "shown as $335/t; leaderboards dated 29 Dec 2026; averaging period of the price chart not shown"),
    r("All durable CDR weighted average price 2023 -> 2024", "CDR.fyi", 2025, "490 -> 320", "net credit", "yes", "n/a", "n/a", "market", "transaction price", "cdrfyi2024", "S", "2024 year in review"),
    r("DAC credits for delivery by early 2030s", "Google - Holocene", 2024, "100 paid by buyer, on top of the 180 US tax credit; ~280 unsubsidized", "net credit", "yes", "n/a", "n/a", "100 kt", "contracted future price, not cost", "googleblog;trellis", "S", "Google: projects qualify for 45Q 'on top of Google's payment'; Trellis: 'non-subsidized price of $280 per ton'"),
    r("Frontier DAC offtake average price (step-down 650 to 350 by 2028)", "CarbonCapture", 2023, 440, "net credit", "yes", "n/a", "n/a", "45.5 kt to 2028", "contracted price", "payne", "S", "Payne Institute summary"),
    r("Frontier DAC offtake price", "Heirloom", 2023, 990, "net credit", "yes", "n/a", "n/a", "26.9 kt to 2030", "contracted price", "payne", "S", "Payne Institute summary"),
    r("Stratos estimated cost; expected later-generation cost", "Oxy/1PointFive", 2023, "400-500; <250", ns, ns, ns, ns, "0.5 Mt/y", "developer estimate (second-hand)", "payne", "S", "not measured; plant not yet at full start-up"),
    r("Orca quoted price", "Climeworks via Young et al.", 2021, "EUR 1000", "net credit", "yes", "n/a", "n/a", "4 kt/y", "developer price", "young", "S", "also $500-600 quoted in 2019"),
    # --- developer and advocate low claims
    r("New DAC process now below this", "Prometheus Fuels", 2025, "<50", "gross (CO2 feed for e-fuel)", "no", ns, ns, "200 t/y system being added to 16 t/y", "developer claim; Ramboll validation asserted, report not seen", "prometheus", "S", "trade-press report of press release; BusinessWire returned 403"),
    r("Mature technology below this at climate scale", "Global Thermostat", 2024, "<50", "gross", "no (no purification, compression, transport)", "power 25 $/MWh; heat ~25 $/t", "capital factor 0.14", "Gt", "developer claim plus heuristic preprint by co-founder", "eisenberger", "S", "arXiv 2411.15369 abstract and p.3-5; the same text puts energy alone near $50/t and energy plus capital near $100/t at moderate prices"),
    r("Fan and vacuum electricity alone (component, not a total)", "Eisenberger and Realff", 2024, "10 (400 kWh/t)", "gross, electricity only", "no", "25 $/MWh", "n/a", "n/a", "preprint calculation", "eisenberger", "S", "p.3: fans 300 kWh/t = $7.5/t"),
    r("Heirloom path to this cost", "Heirloom", 2023, "100", ns, ns, ns, ns, ns, "developer target", "heirloom_snip", "U", "search snippet only"),
    r("Parallel Carbon target capture cost (with hydrogen co-product)", "Parallel Carbon", 2025, "<100", "gross", ns, "renewables", ns, ns, "developer target", "gv", "S", "Global Venturing list"),
    # --- cheapest claims, any route
    r("Ocean iron fertilization, best case, no verification", "Emerson et al.", 2024, "7 per t C = 1.9 per t CO2", "net", "ocean export; duration per model", "ship/aircraft fuel", ns, "deployment scale", "peer-reviewed parametric model", "emerson;emerson_pre", "S", "abstract; worst case 1500 per t C; preprint: excludes overhead, administration, regulation and nutrient robbing"),
    r("Ocean iron fertilization with verification, best case", "Emerson et al.", 2024, "21 aerial, 24 ship per t C = 5.7-6.5 per t CO2", "net", "as above", "as above", ns, "deployment scale", "peer-reviewed parametric model", "emerson", "S", "intermediate 83-94 per t C = 23-26 per t CO2; worst 2033-4691 per t C; same exclusions; published abstract; preprint values were 23 and 25 = 6.3-6.8 per t CO2; best case sets every parameter to its best value"),
    r("Ocean iron fertilization FOAK; NOAK; MRV sensitivity", "Ward et al.", 2025, "~200 FOAK; ~180 NOAK; 25-53000 best to worst case", "net", "ocean export", ns, ns, "~1 Mt/y", "peer-reviewed model", "ward", "S", "abstract; range varies MRV, nutrient robbing, N2O, ventilation, production and export together"),
    r("Ocean fertilization literature range", "SoCDR 3rd ed.", 2026, "<10 to >10000", "mixed", "ocean", ns, ns, ns, "review", "socdr10", "S", "Ch.10: <10 for high assumed efficiency"),
    r("Afforestation/reforestation at scale (wider literature 0-240)", "SoCDR 3rd ed.", 2026, "5-53", "mixed", "biomass, reversible (class C)", "n/a", "varies", "up to 2 Gt/y", "review; implementation and opportunity cost only", "socdr10", "S", "Ch.10 p.233; MRV and transaction costs not included"),
    r("Reforestation, abatement cost map, 138 countries", "Busch et al.", 2024, "24.2 GtCO2 over 30 years below 20; 31.4 below 50", "gross, time-discounted", "biomass and wood products, reversible (class C)", "n/a", "see paper", "30-year total", "peer-reviewed model; implementation and opportunity cost", "busch", "S", "abstract (OpenAlex record)"),
    r("Average traded price, reforestation credits rated BB or lower / BBB or higher", "Sylvera", 2026, "9.12 / 28.55 (H1 2026); 12.80 / 23.47 (Q3 2026)", "credit", "biomass, reversible (class C)", "n/a", "n/a", "market", "transaction price", "sylvera_q2;sylvera_q3", "S", "a price, not a cost; low rating means doubtful climate benefit"),
    r("Listed price, afforestation credits", "Carbonmark", 2026, "6.94-30.00", "credit", "biomass, reversible (class C)", "n/a", "n/a", "about 74 kt for sale", "asking price", "carbonmark", "S", "16 Dec 2026; three projects"),
    r("Olivine sand on coasts, at full scale", "Vesta", 2026, "as little as 35", ns, "bicarbonate", ns, ns, "full scale", "developer claim", "vesta", "S", "company home page; no basis given"),
    r("Soil carbon, with crop-yield credit in best case", "SoCDR 3rd ed.", 2026, "-45 to 105", "mixed", "soil, reversible (class C)", "n/a", "varies", ns, "review", "socdr10", "S", "negative value relies on co-benefit revenue"),
    r("Coastal wetland restoration, grey literature", "SoCDR 3rd ed.", 2026, "11-300", "mixed", "sediment/biomass", "n/a", "varies", ns, "review", "socdr10", "S", "Ch.10"),
    r("Biomass burial at scale, excluding MRV", "SoCDR 3rd ed.", 2026, "10-200", "mixed", "burial (class B-C)", ns, "varies", "Gt potential", "review", "socdr10", "S", "Ch.10 p.238"),
    r("Wood burial estimate today; in 10-20 years", "Zeng et al. 2024, commentary by Yao", 2024, "100-200; 30-100", "net", "burial", ns, ns, "project", "field-informed model", "yao", "S", "Science perspective"),
    r("Dunite enhanced weathering break-even", "Mannheim working paper", 2026, "29-70", "net", "bicarbonate/carbonate", ns, "investor WACC", "site-specific", "working paper", "mannheim", "S", "excludes MRV (paper adds 5-20 per t as a stress test); 25 C rates; 84-232 with a temperate factor"),
    r("Mineral products from reactive industrial wastes (mineralization step only)", "SoCDR 3rd ed.", 2026, "tens to >500", "gross", "mineral (class A)", ns, ns, "feedstock-limited", "review", "socdr10", "S", "Ch.10; excludes other steps"),
    # --- floors and contrary evidence
    r("Cost of thermodynamically required energy only", "Lackner", 2013, "1-2", "gross, energy minimum only", "no", "low-grade heat", "none", "n/a", "thermodynamic analysis", "lackner", "S", "abstract: 'as small as $1 to $2 per metric ton'"),
    r("Sherwood-plot extrapolation for air capture total cost", "House et al.", 2011, "~1000 (constant gives 2500; acid-gas fit >1100)", "gross", "no", "carbon-free power 100-200 $/MWh", "see paper", "n/a", "empirical analogy", "house;house_pubmed", "S", "~1000 and >400 kJ/mol confirmed in abstract; 2500, >1100 and 2008 USD read once in full text, not re-checked"),
    # --- system lines that bind regardless of capture
    r("Compression + transport/storage component: compression", "SoCDR 3rd ed.", 2026, "10-30", "component", "compression only", ns, ns, "varies", "review", "socdr10", "S", "Ch.10 p.249"),
    r("Geological storage incl. MRV, onshore / offshore", "SoCDR 3rd ed.", 2026, "few-25 onshore; 5-55 offshore", "component", "yes", ns, ns, "varies", "review", "socdr10", "S", "Ch.10 p.249; pipeline a few $ per t per 100 km"),
]

SOURCES = [
    ("keith", "https://www.jefftk.com/keith2018.pdf", "full PDF (hosted copy of the CC BY-NC-ND Joule article): summary, Table 2, economics", "opened"),
    ("keith_cell", "https://www.cell.com/joule/fulltext/S2542-4351(18)30225-3", "publisher page", "could_not_open"),
    ("fasihi", "https://api.openalex.org/works/doi:10.1016/j.jclepro.2019.03.086", "abstract", "opened"),
    ("sievert_full", "https://www.research-collection.ethz.ch/bitstreams/30b806a3-a7d2-4265-b2ed-d7edeab9911f/download", "open-access full text (CC BY), p.979-990 and methods", "opened"),
    ("sievert", "https://api.openalex.org/works/doi:10.1016/j.joule.2024.02.005", "abstract", "opened"),
    ("young", "https://www.osti.gov/pages/servlets/purl/2424630", "full text PDF, One Earth 6:899", "opened"),
    ("mcqueen", "https://iopscience.iop.org/article/10.1088/2516-1083/abf1ce", "review text and cost tables (cites Keith 94-232; sorbent-only 60-194)", "opened"),
    ("iea2022", "https://iea.blob.core.windows.net/assets/78633715-15c0-44e1-81df-41123c556d57/DirectAirCapture_Akeytechnologyfornetzero.pdf", "summary, p.27-30", "opened"),
    ("iea2025", "https://www.iea.org/commentaries/driving-down-the-cost-of-carbon-removal-why-innovation-matters", "403; search snippet only", "could_not_open"),
    ("bcg", "https://www.bcg.com/publications/2023/solving-direct-air-carbon-capture-challenge", "article text", "opened"),
    ("eisenberger", "https://arxiv.org/pdf/2411.15369", "abstract, p.1-4, appendix greps", "opened"),
    ("house", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3251141/", "full text (first session); bot check on re-opening", "opened"),
    ("house_pubmed", "https://pubmed.ncbi.nlm.nih.gov/22143760/", "abstract, through the PubMed connector", "opened"),
    ("lackner", "https://econpapers.repec.org/RePEc:eee:energy:v:50:y:2013:i:c:p:38-46", "abstract", "opened"),
    ("azarabadi", "https://econpapers.repec.org/RePEc:eee:appene:v:250:y:2019:i:c:p:959-975", "truncated abstract only; no numbers used", "opened"),
    ("dahmus", "https://api.openalex.org/works/doi:10.1021/es062254b", "abstract (product-recycling Sherwood analogy); separation constants taken from House", "opened"),
    ("emerson", "https://api.openalex.org/works/doi:10.1029/2023EF003732", "abstract (DOAJ and Wiley pages returned 403)", "opened"),
    ("emerson_pre", "https://eartharxiv.org/repository/object/5272/download/10382/", "preprint full text: Tables 1-4, sections 2.1 and 5.3", "opened"),
    ("ward", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2025.1509367/pdf", "abstract and methods greps", "opened"),
    ("socdr10", "https://www.stateofcdr.org/asset/SoCDR-Ed3_Chapter-10_Final.pdf", "method cost paragraphs, p.233-253", "opened"),
    ("mannheim", "https://www.uni-mannheim.de/media/Einrichtungen/mises/Dokumente/260820_Comparative_Carbon_Removal.pdf", "abstract and introduction", "opened"),
    ("yao", "https://par.nsf.gov/servlets/purl/10545037", "Science perspective on Zeng et al.", "opened"),
    ("doe_cns", "https://www.energy.gov/sites/default/files/2025-01/Strategy%20for%20the%20Carbon%20Negative%20Shot.pdf", "target statement", "opened"),
    ("cdrfyi", "https://www.cdr.fyi/", "home page: price-by-method chart, contracted and delivered totals", "opened"),
    ("cdrfyi2024", "https://www.cdr.fyi/blog/2024-year-in-review", "price sentence", "opened"),
    ("ornl", "https://innovationcrossroads.ornl.gov/news/our-first-of-its-kind-direct-air-capture-deal-forges-a-path-to-lower-costs/", "Google-Holocene price text (first session); 403 on re-opening", "opened"),
    ("googleblog", "https://blog.google/outreach-initiatives/sustainability/google-holocene-direct-air-capture/", "announcement, 10 Sep 2024", "opened"),
    ("trellis", "https://trellis.net/article/how-google-negotiated-the-lowest-price-yet-for-a-direct-air-carbon-capture-contract", "unsubsidized price", "opened"),
    ("payne", "https://payneinstitute.mines.edu/dacs-recent-cost-curve-signals/", "Frontier offtake prices, Stratos estimate", "opened"),
    ("prometheus", "https://www.esgtoday.com/prometheus-announces-breakthrough-to-slash-cost-of-dac-carbon-capture-by-80/", "article", "opened"),
    ("gv", "https://globalventuring.com/corporate/energy-and-natural-resources/direct-air-capture-startups-slashing-carbon-costs/", "Parallel Carbon entry", "opened"),
    ("heirloom_snip", "https://www.canarymedia.com/articles/carbon-removal/heirloom-raises-150m-for-its-limestone-based-carbon-removal-tech", "page opened but figure not found in text; snippet only", "opened"),
    ("oxy_q3", "https://www.fool.com/earnings/call-transcripts/2026/11/10/occidental-petroleum-oxy-q3-2026-earnings-call-transcript/", "STRATOS remarks (third-party transcript)", "opened"),
    ("cleanthinking", "https://www.cleanthinking.de/climeworks-mammoth-durchsatz-kosten-2026/", "Mammoth output, container count, net full-build figure", "opened"),
    ("energyconnects", "https://www.energyconnects.com/news/renewables/2026/september/carbon-removal-pioneer-climeworks-increases-co2-capture-sixfold/", "syndicated Bloomberg report on Mammoth", "opened"),
    ("busch", "https://api.openalex.org/works/doi:10.1038/s41558-024-02068-1", "abstract", "opened"),
    ("sylvera_q2", "https://www.sylvera.com/blog/q2-2026-carbon-data-snapshot", "reforestation credit prices", "opened"),
    ("sylvera_q3", "https://www.sylvera.com/blog/q3-2026-carbon-data-snapshot", "reforestation credit prices", "opened"),
    ("carbonmark", "https://www.carbonmark.com/post/carbon-removal-credits-buyers-guide", "price table of 16 Dec 2026", "opened"),
    ("vesta", "https://vesta.earth/", "home page cost claim", "opened"),
    ("climeworks_pr", "https://climeworks.com/press-release/climeworks-doubles-capture-performance", "403", "could_not_open"),
    ("esgtoday_cw", "https://www.esgtoday.com/climeworks-doubles-co2-capture-performance-at-iceland-carbon-removal-plant/", "Mammoth upgrade", "opened"),
    ("mittr", "https://www.technologyreview.com/2025/10/24/1126478/whats-next-for-carbon-removal/", "Noya shutdown, Climeworks layoffs", "opened"),
    ("heatmap", "https://heatmap.news/politics/doe-dac-hubs", "DAC hub termination list", "opened"),
    ("wef", "https://reports.weforum.org/docs/WEF_Carbon_Dioxide_Removal_Technologies_2026.pdf", "cost ranges, 45Q values", "opened"),
]


def usd2025(value, year):
    return value * TO_2025[year]


def main():
    with open(HERE / "claims.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=C, lineterminator="\n")
        w.writeheader()
        w.writerows(CLAIMS)
    with open(HERE / "sources.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["key", "url", "what_was_read", "date_opened", "status"])
        for k, u, what, st in SOURCES:
            w.writerow([k, u, what, "2026-12-31", st])

    oif_nov = 7 / C_TO_CO2
    oif_v = (21 / C_TO_CO2, 24 / C_TO_CO2)
    fas = 32 * USD_PER_EUR
    ratios = [
        ("Lowest disclosed average price, any durable method (biomass direct storage)", 61),
        ("Biochar disclosed average price", 136),
        ("DACCS disclosed average price", 516),
        ("Lowest DAC contract price (Holocene, future delivery), buyer pays after 45Q", 100),
        ("Same contract without the tax credit (developer projection)", 100 + 180),
        ("Fasihi 2050 DAC capture, free waste heat, EUR 32 at assumed 1.15 (no 2025 inflation)", fas),
        ("Young lower bound with storage (2019 USD)", 100),
        ("Sievert lowest 90% bound, DACCS", 226),
        ("Sievert lowest median, DACCS", 341),
        ("Sievert single-component curve the authors reject, CaO median", 16),
        ("Lowest developer claim, DAC capture only (<50)", 50),
        ("OIF best case, no verification", oif_nov),
        ("OIF best case, aerial, with verification", oif_v[0]),
        ("Dunite weathering, low end (working paper), no MRV", 29),
        ("Dunite weathering, low end plus $5 MRV stress case", 28.9 + 5),
        ("Forestry low end (review)", 5),
        ("Reforestation credits rated BB or lower, average price H1 2026", 9.12),
    ]
    print(f"{'item':85s} {'$/t':>8s} {'x $5':>7s}")
    for name, v in ratios:
        print(f"{name:85s} {v:8.1f} {v / TARGET:7.1f}")
    print("\nOIF $/tCO2 from $/tC: no-verif %.2f; verif %.2f-%.2f; intermediate %.1f-%.1f"
          % (oif_nov, *oif_v, 83 / C_TO_CO2, 94 / C_TO_CO2))
    print("Keith scenario A 168 -> B 126 (Nth plant): %.0f%%" % (100 * (126 / 168 - 1)))
    print("Keith scenario A CRF 12.5%% -> 7.5%%: %.0f%%" % (100 * (168 / 232 - 1)))
    print("Fasihi 2050 free waste heat vs none: %.0f%%" % (100 * (32 / 54 - 1)))
    print("Fasihi 2020 -> 2050 (no waste heat): %.0f%%" % (100 * (54 / 222 - 1)))
    print("Keith low case in ~2025 USD: %.0f; Young lower bound: %.0f; Sievert lowest median: %.0f"
          % (usd2025(94, 2016), usd2025(100, 2019), usd2025(341, 2022)))
    mammoth = 2 * 675
    installed = 36000 * 12 / 72
    print("Mammoth: annualised net %d t/y; %.1f%% of 36,000 t/y gross full build; %.0f%% of %d t/y installed gross (12 of 72 containers)"
          % (mammoth, 100 * mammoth / 36000, 100 * mammoth / installed, installed))
    print("Mammoth net-to-net: %.1f-%.1f%% of 20,000-22,000 t/y net full build; %.0f-%.0f%% of the installed sixth"
          % (100 * mammoth / 22000, 100 * mammoth / 20000, 600 * mammoth / 22000, 600 * mammoth / 20000))
    print("CDR.fyi delivered/contracted: %.1f%%" % (100 * 1.9 / 50.8))
    print("Compression + onshore storage low end: ~$%d/t plus 'a few' for storage" % 10)

    L = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
         "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
         "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
         "source_keys", "tag"]
    # Lowest-credible values are the source figure moved to ~2025 USD with TO_2025 [A].
    rows = [
        ["DAC", "today, disclosed DACCS price", "transaction price", 2026, "", "", "516", "516", "A", "", "price of net credits", "audited cost", "capital and energy at tiny scale", "cdrfyi", "S"],
        ["DAC", "future offtake Holocene", "contract", 2024, "", "", "280", "", "A", "", "projected unsubsidized price; buyer pays 100 after the 180 tax credit", "cost basis; delivery not yet shown", "unproven", "googleblog;trellis", "S"],
        ["DAC", "liquid solvent engineering estimate (Keith)", "model+pilot", 2016, "94-232", "", "", "", "A", "1", "capture capital, gas, power, O&M", "transport, storage, MRV, net factor", "capital and energy", "keith", "S"],
        ["DACCS", "Gt-scale learning forecast (Young)", "model", 2019, "", "", "100-1350", "%.0f" % usd2025(100, 2019), "A", "1000", "capture, T&S, life cycle", "lower bound needs 15-19% learning and 50% less energy", "capital learning", "young", "S"],
        ["DACCS", "Gt cumulative (Sievert)", "model", 2022, "", "", "226-835", "%.0f" % usd2025(341, 2022), "A", "1000", "capture, T&S, net removed", "", "experience rates", "sievert_full", "S"],
        ["DAC", "2050 capture, PV-wind, free waste heat (Fasihi)", "model", 2019, "%.0f" % fas, "", "", "", "A", "", "capture capital and energy", "storage, transport, MRV, net factor", "assumes free heat and deep learning", "fasihi", "A"],
        ["DAC", "developer claim below 50 (Prometheus, Global Thermostat)", "developer claim", 2025, "<50", "", "", "", "", "", "capture", "storage, compression, net factor, audit", "unverified", "prometheus;eisenberger", "S"],
        ["OIF", "best case with verification (Emerson)", "model", "", "", "", "5.7-6.5", "23-26", "C", "", "deployment, verification", "overhead, administration, regulation, nutrient robbing, field validation", "export efficiency and MRV", "emerson;emerson_pre;ward", "D"],
        ["Forestry", "afforestation/reforestation", "review", "", "", "", "5-53", "", "C", "up to 2200", "implementation, opportunity cost", "MRV, reversal risk, permanence", "land and durability", "socdr10", "S"],
        ["Burial", "biomass burial", "review", "", "", "", "10-200", "", "B", "", "project costs", "MRV; durability proof", "biomass supply", "socdr10", "S"],
        ["ERW", "dunite (working paper)", "model", 2026, "", "", "29-70", "", "A", "", "investor break-even", "MRV (5-20 more in stress test); field-verified weathering rate", "weathering rate and MRV", "mannheim", "S"],
        ["Component", "compression plus geological storage", "review", "", "", "", "", "", "A", "", "compression 10-30; storage few-25 onshore", "capture itself", "alone exceeds $5 for gas-storage routes", "socdr10", "S"],
    ]
    with open(HERE / "ledger.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(L)
        w.writerows(rows)
    print("\nwrote claims.csv (%d rows), ledger.csv (%d), sources.csv (%d)" % (len(CLAIMS), len(rows), len(SOURCES)))


if __name__ == "__main__":
    main()
