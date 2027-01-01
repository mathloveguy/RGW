#!/usr/bin/env python3
"""World list of ammonia-soda works, alkali per works, and expected cost where acid use is documented.
Stdlib, deterministic (seed 20261231 via ../consent_e20/). AI desk work; nothing measured.
Writes works.csv, alkali.csv, results.csv, ledger.csv, sources.csv next to this file."""
import csv, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("consent_e20", "redteam_e20"):
    p = os.path.join(HERE, "..", d)
    if not os.path.isfile(os.path.join(p, d + ".py")):   # build location: look up the repository tree
        q = HERE
        while not os.path.isdir(os.path.join(q, "projects", "carbon-capture", "routes")):
            q = os.path.dirname(q)
        p = os.path.join(q, "projects", "carbon-capture", "routes", d)
    sys.path.insert(0, p)
import redteam_e20 as R   # noqa: E402  (pool_terms: the red team's sharing rules)
C, T = R.C, R.T
sig = C.sig


def write(name, cols, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


# operator, place, country, setting, capacity t/y (None = not found), capacity year/source, status,
# disposal of distiller waste, alkalinity published, neutralization, pH or solids limit, coverage
W = [
 ("Solvay", "Rosignano", "Italy", "coast", 684085, "2017 output [N effluent_sites]", "operating", "sea, open channel [N]", "excess lime [N]", "buys HCl [N]", "pH 5.5-9.5 [N]", "already covered"),
 ("Sisecam", "Lukavac", "Bosnia and Herzegovina", "inland", 420000, "lender review, 2013 visit [S ifc]", "operating", "river [N]", "pH 11.5 [N]", "none; flue gas ordered [N]", "pH 6.5-9 [N]", "already covered"),
 ("Lianyungang soda", "Lianyungang", "China", "coast", 1200000, "[N china_acid_e20]", "status unconfirmed", "settling yard, overflow [N]", "pH 10-12 [N]", "acid dosing, tonnage unknown [N]", "not read", "already covered"),
 ("Sanyou", "Tangshan", "China", "coast", 2300000, "[N china_acid_e20]", "operating", "sea after settling [N]", "pH 9-11 [N]", "acid dosing, maybe own waste acid [N]", "not read", "already covered"),
 ("Haihua", "Weifang", "China", "coast", 1200000, "ammonia-soda line [N china_acid_e20]; 3.0 Mt company [N alkali_bound]", "operating", "not read", "not read", "nothing found [N]", "not read", "already covered"),
 ("Nirma (Saurashtra Chemicals)", "Porbandar", "India", "coast", 540000, "consent after expansion 45,020 t/month light ash, dense and bicarbonate made from it [S ngt45; reading A]; output 2020-21 about 163,000 t/y light [S ngt45]", "operating", "channel 1.3 km and 270 m sea diffuser [S ngt45]", "distiller outlet pH 10.58, SS 928 mg/L (2021 sample) [S ngt45]", "HCl and 40 % CO2 gas dosed to the diluted channel as required; acid dosing also named in the consent [S ngt45]; tonnage, split and acid origin not found", "GPCB pH 6.5-9.0, SS 1300 mg/L [S ngt45]", "new"),
 ("Tata Chemicals", "Mithapur", "India", "coast", 1316000, "consent amended Oct 2023, up from 1,091,000 [S ngt228b]", "operating", "filtered, settled, diluted 8-10 times, 1.5 km open channel to sea [S ngt228]", "final pH 7.86, SS 64 mg/L (one sample) [S ngt228]", "cement-kiln exhaust gas carbonates the effluent, share not given [S tata16]; no acid described [S ngt228]; HCl made on site, consented 64,800 t/y at 33 % [S ngt228b]", "pH 6.5-9.5, SS 500 mg/L [S ngt228]", "named before; now read"),
 ("GHCL", "Sutrapada", "India", "coast", 1200000, "company [U search]", "operating", "sea [U]", "not read", "not found", "not read", "new"),
 ("GHCL (project)", "Bada, Kutch", "India", "coast", 1100000, "1.1 Mt light applied for; 0.5 Mt dense assumed made from it [S eac78; A]", "not built; clearance under appeal [U]", "sea after seawater dilution", "said to be highly alkaline [S eac78]", "reply at public hearing: to be mixed with HCl [S eac78]", "not read", "new"),
 ("Nirma", "Kalatalav, Bhavnagar", "India", "coast", 650000, "company figure, sites unclear [U search]", "operating", "not read", "not read", "not found", "not read", "new"),
 ("RSPL", "Kuranga, Dwarka", "India", "coast", 500000, "1,500 t/day cleared [S rspl_ec] x 333 days [A]; 547,500 at 365 days", "operating [U]", "treated, diluted, sea diffuser [U search]", "not read", "not found", "not read", "new"),
 ("DCW", "Dhrangadhra", "India", "inland", None, "", "operating [U]", "not read", "not read", "not searched", "not read", "new"),
 ("Sisecam", "Mersin", "Turkey", "coast", 1300000, "lender review, 2013 visit [S ifc]", "operating", "settling lagoons, then sea [S ifc]", "not read", "none described; settling only [S ifc]", "not read", "new"),
 ("Solvay", "Torrelavega", "Spain", "coast (estuary; sea outfall)", 600000, "from Jan 2024 [S icn]; 420,000 from 2026 announced [U]", "operating", "submarine outfall [S miteco]", "CaCl2, NaCl with minor Ca(OH)2; inorganic suspended solids [S miteco]", "not found (company statements not opened: site refused earlier)", "not read", "named before; now read"),
 ("Solvay Sodi", "Devnya", "Bulgaria", "near coast (lake to Black Sea)", 1500000, "company announcement, capacity from 2008 [S chemeurope]; 1.6 Mt on a later company page [U search]", "operating", "Padina settling basin [U search]", "not read", "not found", "not read", "new"),
 ("Solvay", "Rheinberg", "Germany", "inland", 645000, "2001 [S uba]", "operating [U]", "Rhine, no acid step [S uba]", "pH 9.5-11.3 [S uba]", "none [S uba]", "not read", "named before"),
 ("Solvay", "Bernburg", "Germany", "inland", 600000, "2001 [S uba]", "operating [U]", "settling basins then river [S uba]", "not read", "not found", "not read", "new"),
 ("Sodawerke", "Stassfurt", "Germany", "inland", 400000, "2001 [S uba]", "operating [U]", "settling basins then river [S uba]", "not read", "not found", "not read", "new"),
 ("Solvay", "Dombasle", "France", "inland", None, "", "operating [U]", "river [U]", "not read", "not searched", "not read", "new"),
 ("Qemetica", "Inowroclaw (Janikowo closed or converted [U])", "Poland", "inland", None, "", "operating [U]", "river or ponds [U]", "not read", "not searched", "not read", "new"),
 ("Govora and Ocna Mures works", "Romania", "Romania", "inland", None, "", "closed [U]", "ponds or river [U]", "not read", "not searched", "not read", "new"),
 ("Tata Chemicals Europe", "Northwich", "United Kingdom", "inland", None, "", "soda ash closed [U]", "not read", "not read", "not searched", "not read", "new"),
 ("Povoa works", "Povoa de Santa Iria", "Portugal", "estuary", None, "", "closed [U]", "not read", "not read", "not searched", "not read", "new"),
 ("Crimean Soda Plant", "Krasnoperekopsk", "Ukraine (Crimea, occupied)", "near coast", 698000, "design, all products [U search]", "operating 2019 [U]", "sludge ponds [U]", "not read", "not searched", "not read", "new"),
 ("Bashkir Soda", "Sterlitamak", "Russia", "inland", None, "", "operating", "white-sea ponds, river [U search]", "not read", "not searched", "not read", "new"),
 ("Berezniki Soda", "Berezniki", "Russia", "inland", 500000, "about 2010 [U search]", "operating", "sludge ponds, Kama basin [U search]", "not read", "not searched", "not read", "new"),
 ("Tokuyama", "Shunan", "Japan", "coast", None, "no company tonnage found; a third-party 181,440 [U] not used", "operating", "not read", "not read", "not found", "not read", "new"),
 ("Penrice", "Osborne, Adelaide", "Australia", "coast (river estuary)", None, "325,000 recalled, not used", "closed 2013-14 [U search]", "Port River [U]", "calcium chloride, ammonia, insolubles [U]", "not found", "not read", "new"),
 ("Lucky Core", "Khewra", "Pakistan", "inland", 425000, "2018 [U search]", "operating", "not read", "not read", "not searched", "not read", "new"),
 ("Iranian works", "south and Semnan/Shiraz", "Iran", "not established", 320000, "one southern plant [U search]", "not established", "not read", "not read", "not searched", "not read", "new"),
 ("Alexandria Sodium Carbonate", "Alexandria", "Egypt", "coast", None, "", "not established [U]", "not read", "not read", "not searched", "not read", "new"),
 ("OCI", "Incheon", "South Korea", "coast", None, "", "closed [U]", "not read", "not read", "not searched", "not read", "new"),
 ("Alcalis", "Cabo Frio", "Brazil", "coast", None, "", "closed [U]", "not read", "not read", "not searched", "not read", "new"),
 ("Alcalis de Colombia", "Cartagena", "Colombia", "coast", None, "", "closed [U]", "not read", "not read", "not searched", "not read", "new"),
 ("Industria del Alcali", "Monterrey", "Mexico", "inland", None, "", "operating [U]", "not read", "not read", "not searched", "not read", "new"),
]
write("works.csv", ["operator", "place", "country", "setting", "capacity_t_soda_ash_per_yr", "capacity_year_and_source",
                    "status", "distiller_waste_goes_to", "alkalinity_published", "neutralization", "ph_or_solids_limit",
                    "coverage"], [["" if v is None else v for v in r] for r in W])

# distiller-waste alkalinity, kg CaO per t soda ash, low / typical / high [S tgm Table 3-4, via alkali_bound]
CAO = (7.0, 20.0, 80.0)
PER_KG = 2 * 44.01 / 56.08 / 1000.0        # t CO2-eq per t soda ash per kg CaO (one CO2 per equivalent)
OH_HIGH = 30 * 44.01 / 17.007 / 1000.0     # top of the manual's DISSOLVED hydroxide range, 9-30 kg OH per t [S tgm]
NONE = "0 documented: no bought acid shown, so nothing to claim; absence of evidence, not proof of no acid"
DOC = {"Rosignano": ("documented purchase", "48400 all soda-unit acid [N effluent_sites]"),
       "Porbandar": ("documented dosing, tonnage not found", "unknown; only the HCl share counts; the CO2 gas share is carbonated and earns nothing"),
       "Mithapur": ("none; kiln gas carbonates the effluent", NONE),
       "Rheinberg": ("none", NONE),
       "Lukavac": ("none", NONE),
       "Lianyungang": ("dosing, no tonnage", "unknown; see china_acid_e20"),
       "Tangshan": ("dosing, no tonnage", "unknown; see china_acid_e20"),
       "Bada, Kutch": ("planned only", "none today (not built)")}
rows = []
for r in W:
    cap = r[4]
    v = [sig(cap * k * PER_KG) for k in CAO] if cap else ["", "", ""]
    oh = sig(cap * OH_HIGH) if cap else ""
    basis, dest = DOC.get(r[1], ("not found", NONE))
    # what reaches the sea unreacted: not measured anywhere; only works with a sea route get the chemical range
    sea = "baseline, earns nothing: all alkali not destroyed by bought acid; not measured" if r[3].startswith("coast") else "inland or not established"
    rows.append([r[1], r[2], cap or ""] + v + [oh, sea, basis, dest])
write("alkali.csv", ["place", "country", "capacity_t_per_yr", "distiller_alkali_low_t_co2eq", "typical_t_co2eq",
                     "high_incl_solid_lime_t_co2eq", "dissolved_only_high_t_co2eq", "reaches_sea_unreacted", "acid_evidence", "destroyed_by_bought_acid"], rows)

# Expected cost. Only Porbandar is a new documented acid case; its tonnage is unknown, so every row is a paper case.
PF, PP, SH = 0.02, 0.10, C.CHECK_SHARE
CASES = [("Porbandar, output 163,000 t, typical distiller alkali, all destroyed by HCl", 163000 * 20 * PER_KG),
         ("Porbandar, output 163,000 t, high distiller alkali, all destroyed by HCl", 163000 * 80 * PER_KG),
         ("Porbandar, consented 540,000 t, typical alkali, all destroyed by HCl", 540000 * 20 * PER_KG),
         ("Porbandar, consented 540,000 t, highest dissolved alkali (no solid lime), all destroyed by HCl", 540000 * OH_HIGH),
         ("Porbandar, consented 540,000 t, high alkali incl. solid lime, all destroyed by HCl (ceiling)", 540000 * 80 * PER_KG)]
FAV = R.pool_terms(mrv=0.0, fee=0.0, klass=True, permit=0.0, low=True)      # red team's most favorable row
res, led = [], []
for name, size in CASES:
    ws = [T.scaled(w, size / T.UNIT) for w in T.PAPER]
    m = C.means(ws, SH)
    e, net, _, _ = C.mix(m, PF, PP, 0.0)
    s = C.spread(ws, PF, PP, SH, 0.0)
    A, B, Ct = FAV
    k = size / T.UNIT
    fav = (A + B * k) / (Ct * k)
    res.append([name, sig(size), sig(e), sig(net), s["p10"], s["median"], s["share_no_removal"], s["share_le_20"],
                s["share_le_50"], s["share_le_100"], sig(fav),
                "PAPER CASE: no documented acid tonnage" + ("; the last figure is a ceiling on a ceiling, not a pass" if fav <= 20 else "")])
    led.append(["alkali left unneutralized at a soda works", "expected (E20): " + name, "AI model, paper case", 2025, "",
                "", sig(e), s["p10"], "A", sig(net / 1e6), "site-note cost lines; consent 2/10/88; failed projects",
                "PAPER CASE: no documented acid tonnage; part of the alkali goes to CO2 gas and would earn nothing; works not contacted"
                + ("; the sharing side figure of " + sig(fav) + " in results.csv is a ceiling on a ceiling, not a pass" if fav <= 20 else ""),
                "consent to discharge above pH 9; unknown acid tonnage", "ngt45;tgm", "D on S, A"])
write("results.csv", ["case", "alkali_t_co2eq_per_yr", "expected_usd_per_net_t", "expected_net_t_per_yr", "p10",
                      "median", "share_no_removal", "share_le_20", "share_le_50", "share_le_100",
                      "side_case_undocumented_sharing_and_low_site_costs_usd_per_net_t", "status"], res)
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
                     "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
                     "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
                     "source_keys", "tag"], led)

G = "https://www.greentribunal.gov.in/sites/default/files/news_updates/"
E = "https://environmentclearance.nic.in/writereaddata/Form-1A/"
S = [
 ("ngt45", G + "Oversight%20Committee%20Report%20in%20Appeal%20No.%2045-2020%20(page%20nos.%20324-419).pdf", "Porbandar: consent, effluent, HCl and CO2 dosing, samples", "opened"),
 ("ngt228", G + "Report%20by%20GPCB%20in%20OA%20No.228-2024%20(page%20nos.362-413).pdf", "Mithapur: treatment, limits, sample, capacities", "opened"),
 ("eac78", E + "Minutes/1305202441773775ApprovedMinutesPariveshPortal1-30-4-2024.pdf", "GHCL Bada project; public-hearing reply on HCl", "opened"),
 ("eac170", E + "Minutes/14062017J3K9U2FOFinalMinutes_170thMeeting_CRZ.pdf", "Mithapur outfall item; no HCl found", "opened (first tool refused the certificate; read with curl, certificate checked)"),
 ("rspl_ec", "https://www.rsplgroup.com/pdf/ec_and_crz_clearance_2015.pdf", "1,500 t/day; scanned, text layer only", "opened"),
 ("uba", "https://www.umweltbundesamt.de/system/files/medien/publikation/long/3233.pdf", "German capacities, Rheinberg pH, settling basins", "opened"),
 ("miteco", "https://www.miteco.gob.es/content/dam/miteco/images/es/solicituddragadoemisariosolvay_tcm30-523713.pdf", "Torrelavega effluent composition", "opened"),
 ("icn", "https://www.indianchemicalnews.com/chemical/solvay-to-reduce-the-production-capacity-of-its-torrelavega-plant-by-300-kilotons-per-annum-19151", "Torrelavega capacity 600 kt", "opened"),
 ("tgm", E + "HomeLinks/TGM_Soda%20Ash_160910_NK.pdf", "Table 3-4: 7-20-80 kg CaO and 9-30 kg OH per t, 8.5-10.7 m3/t, before treatment", "opened (checker)"),
 ("ngt228b", G + "Affidavit%20in%20Reply%20by%20R-2%20in%20OA%20No.228-2024%20(page%20nos.101-346).pdf", "Mithapur consent amendment of Oct 2023: soda ash 1,316,000 t/y, 33 % HCl 64,800 t/y", "opened (checker)"),
 ("tata16", E.replace("Form-1A/", "") + "Online/TOR/04_May_2016_172107557VLKD0QLPAnnexure-PreFeasibilityReport(PFR).pdf", "Mithapur: kiln exhaust gas used for carbonation of soda ash effluent", "opened (checker)"),
 ("ifc", "https://disclosures.ifc.org/project-detail/ESRS/34669/soda-sanayii", "Mersin 1.3 Mt, lagoons then sea; Lukavac 420,000 t", "opened (checker)"),
 ("chemeurope", "https://www.chemeurope.com/en/news/65662/solvay-sodi-expands-soda-ash-production-capacity-in-devnya-bulgaria-to-provide-for-the-growth-of-its-clients.html", "Devnya 1.2 to 1.5 Mt", "opened (checker)"),
 ("jrc_bref", "https://eippcb.jrc.ec.europa.eu/sites/default/files/2019-11/lvic-s_bref_0907.pdf", "European soda works table", "could_not_open (temporary unavailability page)"),
 ("usgs", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-soda-ash.pdf", "country production", "could_not_open (403)"),
 ("tata_es", "https://sustainability.tatachemicals.com/assets/environment_doc/environment-statement-2023-2420241108103748.pdf", "HCl use", "could_not_open (timeout)"),
 ("tata_es22", "https://sustainability.tatachemicals.com/assets/environment_doc/EnvStat202223_merged.pdf", "HCl use", "could_not_open (timeout)"),
 ("csir", "https://www.tatachemicals.com/tata/sites/default/files/2025-11/Ecology_Assessment_Study_Report_Aug%202026_CSIR_compressed.pdf", "Mithapur effluent system", "could_not_open (406)"),
 ("nirma17", "https://nirma.co.in/PDF/Monitoringreports/Year2017.pdf", "monitoring report", "could_not_open (404)"),
 ("solvay", "https://www.solvay.com/", "Torrelavega environmental statements", "not attempted (site refused earlier in the study)"),
 ("searches", "web search summaries", "every cell tagged [U]: capacities and status of works with no opened page", "search summary only"),
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [(k, u, w, "2027-01-01", s) for k, u, w, s in S])
# One-day sample check at Porbandar [S ngt45]: process water 11,955 m3/d consented, 928 mg/L solids, pH 10.58
V = 11955 * 365
print("sample check: solids if all Ca(OH)2", sig(V * 0.928 / 1000 * 88.02 / 74.09), "; dissolved, pH read cold / at 98 C (pKw 12.3 [A])",
      sig(V * 10 ** (10.58 - 14) * 44.01 / 1000), sig(V * 10 ** (10.58 - 12.3) * 44.01 / 1000))
print("Mithapur own HCl as CO2-eq", sig(64800 * 0.33 / 36.46 * 44.01), "; Devnya at 1.6 Mt", sig(1.6e6 * 80 * PER_KG),
      "; listed capacity Mt", sig(sum(r[4] or 0 for r in W) / 1e6))
print(len(W), "works,", len({r[2] for r in W}), "countries")
for r in res:
    print(r)
cst = [(r[1], r[4], sig(r[4] * 80 * PER_KG)) for r in W if r[4] and r[3].startswith(("coast", "near"))]
print(cst)
