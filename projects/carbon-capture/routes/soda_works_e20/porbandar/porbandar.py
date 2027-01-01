#!/usr/bin/env python3
"""Acid figures for the Gujarat coastal soda works. Stdlib, deterministic. AI desk work; nothing measured.
Writes acid.csv and sources.csv next to this file; uses the cost model in ../../consent_e20/."""
import csv, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, "..", "..", "consent_e20")
if not os.path.isfile(os.path.join(p, "consent_e20.py")):        # build location: look up the tree
    q = HERE
    while not os.path.isfile(os.path.join(q, "projects", "carbon-capture", "routes", "consent_e20", "consent_e20.py")):
        q = os.path.dirname(q)
    p = os.path.join(q, "projects", "carbon-capture", "routes", "consent_e20")
sys.path.insert(0, p)
import consent_e20 as C      # noqa: E402
import thresholds_e20 as T   # noqa: E402


def write(name, cols, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def cost(t_co2eq):
    m = C.means([T.scaled(w, t_co2eq / T.UNIT) for w in T.PAPER], C.CHECK_SHARE)
    return C.sig(C.mix(m, 0.02, 0.10, 0.0)[0])


mithapur = 64800 * 0.33 / 36.46 * T.TO_CO2EQ       # t/y 33 % HCl -> million eq -> t CO2-eq
ROWS = [  # works, figure found, source, tag, what it is, implied t CO2-eq/y (None = cannot be computed)
 ("Porbandar (Nirma)", "HCl and 40 % CO2 gas dosed to the effluent channel; no quantity", "pfr;ngt45", "S", "acid tonnage not found", None),
 ("Porbandar (Nirma)", "checked note: typical distiller alkali at 2020-21 output, if HCl destroyed all of it", "parent", "D on S, A", "PAPER CASE: hypothetical; not an acid figure", 5120),
 ("Porbandar (Nirma)", "checked note: dissolved-only ceiling at consented output", "parent", "D on S, A", "PAPER CASE: hypothetical; not an acid figure", 41900),
 ("Mithapur (Tata)", "33 % HCl made on site, capacity 64,800 t/y; soda ash raw-material table lists no acid; cement-kiln exhaust gas used to carbonate soda ash effluent", "tata16", "S", "PAPER CASE: hypothetical; no acid use documented; assumes the whole acid capacity went to the effluent", mithapur),
 ("Kalatalav (Nirma)", "HCl (100 %) 280 t/day existing, 500 proposed; 0.37 t of 32 % per t NaOH", "nirmaF1", "S", "chlor-alkali product, not neutralization use", None),
 ("Sutrapada (GHCL)", "nothing found", "searches", "U", "acid tonnage not found", None),
 ("Bada (GHCL, unbuilt)", "hearing reply: effluent will be mixed with HCl; no quantity", "eac78", "S", "plan only", None),
]
write("acid.csv", ["works", "figure_found", "source_key", "tag", "what_it_is", "implied_alkali_t_co2eq_per_yr",
                   "expected_usd_per_net_t"],
      [[a, b, c, d, e, "not computable" if t is None else C.sig(t), "" if t is None else cost(t)]
       for a, b, c, d, e, t in ROWS])

G = "https://www.greentribunal.gov.in/sites/default/files/news_updates/"
E = "https://environmentclearance.nic.in/writereaddata/"
S = [
 ("pfr", E + "Online/TOR/15_Apr_2019_151023353PL3SC84MPFR.pdf", "Porbandar pre-feasibility report", "opened"),
 ("ngt45", G + "Oversight%20Committee%20Report%20in%20Appeal%20No.%2045-2020%20(page%20nos.%20324-419).pdf", "Porbandar committee report, clearance letter", "opened"),
 ("porb_risk", E + "online/RiskAssessment/12032020HR6J1KTIRiskreduce.pdf", "Porbandar risk and EIA file: no HCl quantity", "opened"),
 ("porb_brief", E + "Online/TOR/23_Feb_2017_161751450VD5FJ54MAnnexure_Briefsummary.pdf", "one-page summary: no acid", "opened"),
 ("tata16", E + "Online/TOR/04_May_2016_172107557VLKD0QLPAnnexure-PreFeasibilityReport(PFR).pdf", "Mithapur products, raw materials, kiln gas carbonating the effluent", "opened"),
 ("nirmaF1", E + "modification/Amendment/Attach_file/01062018KRQ7LPK1Annexure-RevisedForm1.pdf", "Kalatalav products and mass balances", "opened"),
 ("eac78", E + "Form-1A/Minutes/1305202441773775ApprovedMinutesPariveshPortal1-30-4-2024.pdf", "GHCL Bada minutes", "opened"),
 ("eac80", E + "Form-1A/Minutes/2006202450956107ApprovedMoMof80EACparivesh1.pdf", "later GHCL Bada minutes: no HCl", "opened"),
 ("tor21", E + "Online/TOR/13_Sep_2021_05562247785056258AdditionalAttachment.pdf", "unrelated chemical works", "opened, not used"),
 ("lords", E + "modification/Amendment/Attach_file/26122017FRHAI0QFpfr.pdf", "unrelated chlor-alkali works", "opened, not used"),
 ("ghcl_ec", "https://ghcl.co.in/wp-content/uploads/2024/12/Environment-clearance-for-Green-Field-project.pdf", "Bada clearance letter", "could_not_open (403)"),
 ("kanoon", "https://future.indiankanoon.org/doc/127933542/", "Porbandar tribunal order", "could_not_open (host not found)"),
 ("tgm_retry", E + "Form-1A/HomeLinks/TGM_Soda%20Ash_160910_NK.pdf", "Indian soda-ash manual, Table 3-4", "opened (checker); the 404 came from an address missing Form-1A"),
 ("tata_es", "https://sustainability.tatachemicals.com/assets/environment_doc/environment-statement-2023-2420241108103748.pdf", "Mithapur environment statement", "could_not_open (timeout, first pass); not retried"),
 ("searches", "web search summaries", "Porbandar Form V, consent and annual-report figures: none found", "search summary only"),
 ("parent", "../README.md", "checked soda-works note", "sibling note"),
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [(k, u, w, "2027-01-01", s) for k, u, w, s in S])
for r in open(os.path.join(HERE, "acid.csv")):
    print(r.strip())
