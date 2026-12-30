#!/usr/bin/env python3
"""Cost stack for storing near-pure biogenic CO2. Writes ledger.csv and sources.csv.
2025 USD, US GDP deflator (World Bank NY.GDP.DEFL.ZS). Stdlib only, no network."""
import csv, math, pathlib

HERE = pathlib.Path(__file__).resolve().parent
DEFL = {2014: 91.500690, 2018: 97.070984, 2022: 112.000017, 2023: 116.144258, 2024: 119.027387, 2025: 122.361625}
def usd25(x, year): return x * DEFL[2025] / DEFL[year]
def crf(r, n): return r / (1 - (1 + r) ** -n)

# Capture plant (dehydration + compression) for ethanol fermentation CO2
npc = (usd25(24, 2018), usd25(34, 2018))       # NPC 2019 Table 2-7, 342 kt/y; dollar year 2018 assumed
san = (usd25(25, 2014), usd25(32, 2014))       # Sanchez 2018, 60 % / 90 % of US ethanol CO2; 2014$ assumed
netl_low = 13.9                                # ../ancillary: NETL complete plant, 1 Mt/y, $0.03/kWh
# Transport, storage, registry (2025 $/t; see ../ancillary/README.md)
T_ONSITE, T_100KM_1MT = 0.0, 4.4
T_EXP = math.log(4.4 / 1.7) / math.log(4.3)    # scale exponent from ../ancillary: 4.4 at 1 Mt/y, 1.7 at 4.3 Mt/y
T_100KM = T_100KM_1MT * (1 / 0.342) ** T_EXP   # own 100 km line for one 342 kt/y plant
S_LOW, S_BEST_NETL, S_TYP = 2.1, usd25(5.97, 2023), 10.3
REG_LOW, REG_HI = 0.23, 0.85
# Net factor
NF_BEST = 0.93                                 # Sanchez: abated / sequestered
NF_RTE = 157 / 180                             # Red Trail: CORCs issued / captured

# Electricity: Payne reports "33.4 MWh" for 180,000 t; read as 33.4 GWh (unit slip) it is 186 kWh/t
RTE_KWH = 33.4e6 / 180_000

def rte(rate, om=0.03, tax=0.02, price=0.06, t=180_000):
    """Red Trail reconstruction. rate is the capital recovery factor."""
    capex = usd25(39e6, 2022)                  # reported project spend (secondary source)
    parts = {"capital": capex * rate / t,      # t: design rate; 14-month average is 154,000 t/y
             "O&M [A]": capex * om / t,
             "tax+insurance [A]": capex * tax / t,
             "electricity [A]": RTE_KWH * price,
             "registry": REG_HI}
    return parts, sum(parts.values())

STACKS = {  # name: (compression, transport, storage, registry, net factor)
    "literature_floor_1Mt": (netl_low, T_ONSITE, S_LOW, REG_LOW, NF_BEST),
    "documented_ethanol_low": (npc[0], T_ONSITE, S_BEST_NETL, REG_HI, NF_BEST),
    "typical_ethanol": (sum(npc) / 2, T_100KM, S_TYP, REG_HI, NF_RTE),
}

def main():
    rows = []
    print("CRF 7.5%%/20y=%.4f" % crf(0.075, 20))
    print("NPC capture $2025: %.1f-%.1f; Sanchez: %.1f-%.1f" % (npc + san))
    for k, (c, tr, s, r, nf) in STACKS.items():
        gross = c + tr + s + r
        rows.append((k, gross, nf, gross / nf))
    for lab, a in (("rte_crf5", 0.05), ("rte_crf7.5", 0.075), ("rte_crf12.5", 0.125)):
        parts, g = rte(a)
        rows.append((lab, g, NF_RTE, g / NF_RTE))
        print(lab, {k: round(v, 1) for k, v in parts.items()})
    for lab, kw in (("rte_low", dict(rate=0.05, om=0.02, tax=0.01, price=0.05)),
                    ("rte_high", dict(rate=0.125, om=0.07, tax=0.02, price=0.08, t=180_000 * 12 / 14))):
        g = rte(**kw)[1]
        rows.append((lab, g, NF_RTE, g / NF_RTE))
    parts, g = rte(0.075)
    print("RTE power %.0f kWh/t; capital share of central case %.0f %%" % (RTE_KWH, 100 * parts["capital"] / g))
    g = rte(0.075, t=180_000 * 12 / 14)[1]
    print("RTE central at 14-month average tonnage: %.1f per net t" % (g / NF_RTE))
    # Dubois & McFarlane 2018, case 2: 150 kt/y, plant plus Class VI well, design estimate, 2018$ [A]
    cap, opx = usd25(19.75e6, 2018), usd25(1.48e6, 2018)
    g = (cap * (0.075 + 0.02) + opx) / 150_000 + REG_HI
    rows.append(("single_plant_design_2018", g, NF_BEST, g / NF_BEST))
    print("capital per annual t: 2018 design $%.0f, Red Trail reported $%.0f" % (cap / 150e3, usd25(39e6, 2022) / 180e3))
    # Summit, 2022 filing with South Dakota PUC: $4.0bn, $262M/y including taxes and insurance, 2022$ [A]
    # Tonnes: 12 Mt/y capacity [U]; or $414M of 2025 credits / $46.96 per t statutory 45Q rate for 2025 [U]
    for lab, q in (("summit_filing_capacity", 12e6), ("summit_filing_implied_volume", 414e6 / 46.96)):
        g = usd25(4.0e9 * 0.075 + 262e6, 2022) / q
        rows.append((lab, g, NF_BEST, g / NF_BEST))
    print("Summit volume implied by credits: %.1f Mt/y" % (414 / 46.96))
    # Danish Energy Agency 2024, biogas upgrading 50 kt/y, truck, 7 % real, 15 y; net factor 0.90 [U]
    usd_dkk = 7.4589 / 1.08238                 # ECB 2024 averages
    for lab, dkk in (("biogas_dea_onshore", 760), ("biogas_dea_offshore", 920)):
        g = usd25(dkk / usd_dkk, 2024)
        rows.append((lab, g, 0.90, g / 0.90))
    print("DEA biogas split $/t: liquefaction and buffer %.0f, transport %.0f, onshore storage %.0f"
          % tuple(usd25(x / usd_dkk, 2024) for x in (380, 200, 180)))
    print("100 km line at 0.342 Mt/y: %.1f" % T_100KM)
    for k, g, nf, n in rows:
        print("%-28s gross %6.1f  nf %.2f  net %6.1f  x$5 %.1f" % (k, g, nf, n, n / 5))
    floor = STACKS["literature_floor_1Mt"]
    print("floor without compression: %.2f per net t" % ((floor[1] + floor[2] + floor[3]) / NF_BEST))
    # ADM Decatur CCS2: DOE project value $208M (2013 presentation; 2014 deflator used)
    adm = usd25(208e6, 2014) * 0.075
    for lab, q in (("design 1 Mt/y", 1e6), ("new capacity 2,000 t/d", 7.3e5), ("delivered ~0.5 Mt/y", 3.8e6 / 7.4)):
        print("ADM capital charge, %s: $%.0f/t" % (lab, adm / q))
    # Supply: 2,853 t CO2 per million gallons ethanol (Sanchez, Methods)
    print("fermentation CO2 world %.0f Mt/y, US %.0f Mt/y" % (32000 * 2853 / 1e6, 16494 * 2853 / 1e6))
    mol_ch4 = 0.22 * 1785e15 / 890e3           # biomethane share of 2025 biogases [U]
    print("biomethane upgrading CO2 %.0f Mt/y" % (mol_ch4 * (40 / 60) * 44.01e-12))
    g_per_mj = 2853 / 1e6 * 1e6 / 80.5         # 2.853 kg CO2 per gallon, 80.5 MJ LHV per gallon [A]
    print("stored CO2 per MJ ethanol: %.0f g" % g_per_mj)
    for ci in (45, 75):                        # fuel intensity before CCS: GREET without land use; Sanchez
        print("all emissions charged to stored CO2, CI %d: net %+.0f g/MJ" % (ci, ci - g_per_mj * NF_BEST))
    # Prices (not costs)
    dk = 968.5 / usd_dkk
    print("Danish NECCS BioCirc price: $%.0f/t (2025$)" % usd25(dk, 2024))
    print("Stockholm capex per annual t: SEK %.0f; capital charge at 7.5%%: SEK %.0f/t (~$%.0f at 9.79 SEK/$)"
          % (13e9 / 8e5, 13e9 / 8e5 * 0.075, 13e9 / 8e5 * 0.075 / 9.793))

    cols = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
            "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,"
            "items_missing,binding_constraint,source_keys,tag").split(",")
    meta = {
        "literature_floor_1Mt": ("AI composite of engineering models", "1", "compression+drying; on-site; lowest current storage; registry", "overheads beyond NETL; well at this scale unproven"),
        "documented_ethanol_low": ("published cost studies", "0.34", "NPC capture; on-site; NETL best-site storage; registry", "best-site storage assumes 4.3 Mt/y"),
        "typical_ethanol": ("published cost studies", "0.34", "NPC mid; own 100 km line; typical storage; registry", "land; decommissioning"),
        "rte_crf5": ("AI reconstruction from reported capex", "0.18", "capital; O&M; tax; power; registry", "separate MRV; post-closure; capex scope unaudited"),
        "rte_crf7.5": ("AI reconstruction from reported capex", "0.18", "capital; O&M; tax; power; registry", "separate MRV; post-closure; capex scope unaudited"),
        "rte_crf12.5": ("AI reconstruction from reported capex", "0.18", "capital; O&M; tax; power; registry", "separate MRV; post-closure; capex scope unaudited"),
        "rte_low": ("AI reconstruction, low end", "0.18", "capital; O&M; tax; power; registry", "separate MRV; post-closure"),
        "rte_high": ("AI reconstruction, high end", "0.15", "capital; O&M; tax; power; registry", "separate MRV; post-closure"),
        "single_plant_design_2018": ("engineering design estimate before construction", "0.15", "compression; well; O&M; tax; registry", "MRV; post-closure; contingency not stated"),
        "summit_filing_capacity": ("developer estimate filed with regulator; AI capital charge", "12", "capture; pipeline; storage; taxes; insurance", "registry; later cost growth"),
        "summit_filing_implied_volume": ("developer estimate filed with regulator; AI capital charge", "8.8", "capture; pipeline; storage; taxes; insurance", "registry; later cost growth"),
        "biogas_dea_onshore": ("government model", "0.05", "liquefaction; buffer; 100 km truck; onshore storage", "registry; decommissioning"),
        "biogas_dea_offshore": ("government model", "0.05", "liquefaction; buffer; truck; ship; offshore storage", "registry; decommissioning"),
    }
    KEYS = dict.fromkeys(meta, "payne;puro_audit")
    KEYS.update({"literature_floor_1Mt": "ancillary;sanchez", "documented_ethanol_low": "npc2;ancillary;sanchez",
                 "typical_ethanol": "npc2;ancillary;payne", "rte_high": "payne;puro_audit;efi", "single_plant_design_2018": "kgs;ancillary;sanchez",
                 "summit_filing_capacity": "summit_ey;sanchez", "summit_filing_implied_volume": "summit_ey;sanchez",
                 "biogas_dea_onshore": "dea_cost;ecb", "biogas_dea_offshore": "dea_cost;ecb"})
    with open(HERE / "ledger.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(cols)
        for k, g, nf, n in rows:
            ev, sc, inc, miss = meta[k]
            w.writerow(["biogenic_point_source_storage", k, ev, 2025, f"{g:.1f}", f"{nf:.2f}", f"{n:.1f}",
                        f"{rows[0][3]:.1f}" if k == rows[0][0] else "", "A", sc, inc, miss,
                        "compression/drying plant plus well and monitoring", KEYS[k], "D"])
    SRC = [
        ("npc2", "https://www.energy.gov/sites/default/files/2022-10/CCUS-Chap_2-030521.pdf", "Tables 2-4, 2-6, 2-7; assumptions", "opened"),
        ("sanchez", "https://pure.iiasa.ac.at/id/eprint/15245/1/4875.full.pdf", "pp. 4875-4879 text", "opened"),
        ("payne", "https://payneinstitute.mines.edu/largest-ccs-vcm-credit-issuance-to-date/", "page via WebFetch", "opened"),
        ("adm_few", "https://www.netl.doe.gov/sites/default/files/netl-file/Gollakota_Wed12June_Track3_FEW2013.pdf", "project cost, capacity slides", "opened"),
        ("adm_deck", "https://www.rite.or.jp/news/events/pdf/1-2_Greenberg.pdf", "timeline and tonnage slides", "opened"),
        ("adm_stmt", "https://www.adm.com/globalassets/standalone-pages/carbon-capture-and-storage/adm-statement---8.29.25.pdf", "full", "opened"),
        ("lse_prices", "https://www.lse.ac.uk/granthaminstitute/wp-content/uploads/2026/06/CDR-prices-and-the-challenge-of-emissions-trading-system-integration.pdf", "section on price drivers", "opened"),
        ("ens_neccs", "https://ens.dk/en/press/three-new-ccs-projects-have-been-pledged-support-capture-and-store-biogenic-co2", "award table", "opened"),
        ("exergi_fid", "https://www.stockholmexergi.se/nyheter/stockholm-exergi-to-build-one-of-the-worlds-largest-facilities-for-removing-carbon-dioxide-from-the-atmosphere/", "investment and capacity", "opened"),
        ("rfa", "https://ethanolrfa.org/markets-and-statistics/annual-ethanol-production", "table: 2025 world 32,000 and US 16,494 million gal (31,360 is 2024)", "opened"),
        ("trailblazer", "https://pgjonline.com/news/2026/may/tallgrass-launches-open-season-for-trailblazer-co2-pipeline", "article", "opened"),
        ("iea_biogases", "https://www.iea.org/reports/renewables-2026/biogases", "search snippet only (HTTP 403)", "could_not_open"),
        ("puro_verif", "https://puro.earth/documents/content/jEy8DL_ASdmY3YXIS4ZS5wo19a4", "HTTP 404; search snippet only", "could_not_open"),
        ("ndic_report", "https://www.ndic.nd.gov/sites/www/files/documents/Renewable-Energy-Program/Grant-Rounds--Final-Reports/Approved-Projects/Grant-Rounds-49-40/FR-R-43-53.pdf", "timed out", "could_not_open"),
        ("puro_audit", "https://my.puro.earth/website/listing/audit_pdf/54", "audit statement: 157,592 CORCs, 1 June 2022 to 31 July 2023", "opened"),
        ("puro_method", "https://7518557.fs1.hubspotusercontent-na1.net/hubfs/7518557/Geologically_Stored_Carbon_2024_6.pdf", "rule 5.2.8, biomass emission attribution", "opened"),
        ("goldstd", "https://globalgoals.goldstandard.org/standards/440_V2.0_CCS_Biomass-Fermentation-with-Carbon-Capture-and-Geologic-Storage.pdf", "section 5.2.3", "opened"),
        ("argonne", "https://www.energy.gov/sites/default/files/2022-03/02-beto-gen-1-wksp-wang.pdf", "slide 6: 45 g/MJ without land-use change", "opened"),
        ("kgs", "https://www.kgs.ku.edu/PRS/ICKan/2018/Aug/Dubois_Economics_for_Capture_Transport_0726-2018.pdf", "case 2 cost table, slide 11 (image); case 1 and 3", "opened"),
        ("efi", "https://efifoundation.org/wp-content/uploads/sites/3/2023/02/20230212-CCS-Final_Full-copy.pdf", "Tables 1 and C.1", "opened"),
        ("summit_ey", "https://puc.sd.gov/commission/dockets/HydrocarbonPipeline/2022/HP22-001/SCSIMPACTREPORT.pdf", "executive summary; Figure 1.1; notes 1, 2, 4", "opened"),
        ("dea_cost", "https://ens.dk/media/386/download", "sector assumptions; Table 2", "opened"),
        ("chalmers", "https://odr.chalmers.se/bitstreams/6c4f2408-f3e6-4204-b0fa-10c73da722a0/download", "Table 6.13; section 6.2.3", "opened"),
        ("ecb", "https://data-api.ecb.europa.eu/service/data/EXR/A.DKK+USD+SEK.EUR.SP00.A", "annual averages 2024 and 2025", "opened"),
        ("rte_10k", "https://www.sec.gov/Archives/edgar/data/1359687/000135968725000002/rte-20240930.htm", "HTTP 403; cost figures from other filings seen in search snippets only", "could_not_open"),
        ("ancillary", "../ancillary/README.md", "compression, transport, storage, registry figures", "opened"),
    ]
    with open(HERE / "sources.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["key", "url", "what_was_read", "date_opened", "status"])
        for k, u, wr, st in SRC:
            w.writerow([k, u, wr, "2026-12-31", st])

main()
