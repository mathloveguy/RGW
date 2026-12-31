#!/usr/bin/env python3
"""Consent at Rosignano: precedents, judged chances and the expected (E20) cost they imply.

Stdlib only, deterministic (seed 20261231). Money in 2025 USD, tonnes = NET t CO2.
The cost model is a restatement of ../effluent_sites/effluent_sites.py (the "site note").
Each constant below names the symbol it was copied from. The acid values come from
../rules_e20/rules_e20.py. Tags: S read in an opened source, N sibling note, D derived,
A assumed, U unverified. Writes precedents.csv, chances.csv, expected.csv, ledger.csv, sources.csv.
"""
import csv
import math
import os
import random

SEED, N = 20261231, 200_000
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- inputs (site note unless said)
CRF = 0.075                      # CRF [S conventions]
EURUSD, FTE, CLOSURE = 1.13, 120000.0, 0.10      # EURUSD, FTE, CLOSURE [A]
MCO2 = 44.01e-6                  # MCO2: t CO2 per equivalent
ROS_M33 = 1279.9 * 0.33 / 36.46  # ROS_M33, million eq [S decree PDF p.113]
EARLY, MIN_NET = 0.75, 5000.0    # EARLY, MIN_NET [A]
LEAK, LEAK_FACTOR = 0.15, 0.41   # LEAK['rosignano'] [A], LEAK_FACTOR [N]
SITE_P = (0.03, 0.17)            # CONSENT['rosignano'] [A]
SITE_SHARE = (0.2, 0.6)          # LEFT_OUT [A]
PAPER_T = 200_000                # expected.paper_works size: net t/y before losses
PAPER_MEQ = PAPER_T / (MCO2 * 1e6 * 0.70 * 0.95)  # as in expected.paper_works
# PURO registry fee tiers (EUR/t), effluent_sites.PURO
PURO = [(2000,10),(5000,8),(10000,7.75),(20000,7.5),(30000,7),(40000,6.66),(50000,6.33),(60000,6),
        (70000,5.5),(80000,5),(90000,4.5),(100000,4),(125000,3.5),(150000,3.25),(175000,3),(200000,2.75),
        (250000,2.5),(300000,2.25),(350000,2.2),(400000,2.1),(450000,2),(500000,1.75),(600000,1.5),
        (700000,1.35),(800000,1.2),(900000,1.05),(1000000,0.9),(2000000,0.75),(3000000,0.7),
        (4000000,0.66),(5000000,0.61),(6000000,0.57),(7000000,0.53),(8000000,0.48),(9000000,0.44),(1e12,0.40)]
# acid not bought, USD per tonne of 33 % HCl: rules_e20.py HCL_LOW, HCL_HIGH [A]; 18 and 87.5 are its break-evens
ACID_PRICES = (0.0, 18.0, 87.5, 150.0)
KEQ_PER_T33 = 330 / 36.46        # thousand equivalents in one tonne of 33 % acid

# ---------------------------------------------------------------- this note's judged weights [A]
# (label, P full consent, P lasting partial consent, share of acid left out under partial)
MY_SHARE = (0.06, 0.40)          # [A on D] site note: a limit of 9.8 spares 6-17 %, of 10.0 spares 10-29 %; 40 % allows more
CHECK_SHARE = (0.06, 0.60)       # [A] second session: spans this note's and the site note's shares
WEIGHTS = [
    ("site note 3/17/80", SITE_P[0], SITE_P[1], SITE_SHARE),
    ("first version, central 1/4/95", 0.01, 0.04, MY_SHARE),
    ("first version, low end 0.2/1/98.8", 0.002, 0.01, MY_SHARE),
    ("first version, high end 3/12/85", 0.03, 0.12, MY_SHARE),
    ("first version, central, site note's share left out", 0.01, 0.04, SITE_SHARE),
    ("second session, central 2/10/88", 0.02, 0.10, CHECK_SHARE),
    ("second session, low end 0.3/3/96.7", 0.003, 0.03, CHECK_SHARE),
    ("second session, high end 5/20/75", 0.05, 0.20, CHECK_SHARE),
    ("consent certain, partial (not E20)", 0.0, 1.0, MY_SHARE),
    ("consent certain, full (not E20)", 1.0, 0.0, MY_SHARE),
]
TARGETS = (100.0, 50.0, 20.0)


def tri(rng, lo, mode, hi):
    return rng.triangular(lo, hi, mode)


def puro_fee(s):
    if s <= 1000:
        return (1400 + 12000) * EURUSD, 0.0
    return 1400 * EURUSD, next(f for u, f in PURO if s <= u) * EURUSD


def world(rng, paper):
    """One possible world, everything except the regulator's answer (effluent_sites.site_draw, site_costs)."""
    if paper:
        eq = PAPER_MEQ
    else:                                                    # destroyed_eq('rosignano'), million eq/yr
        u = rng.random()
        eq = rng.uniform(400, 700) if u < 0.70 else rng.uniform(150, 400) if u < 0.95 else ROS_M33
    hyd = rng.uniform(0.75, 1.0)
    chem = hyd + (1 - hyd) * 0.41
    eta = tri(rng, 0.5, 0.70, 0.8)
    v = rng.random()
    loss = 0.15 if v < 0.10 else 0.6 if v < 0.45 else 1.0    # CaCO3 loss
    if rng.random() < 0.05:                                  # no additional uptake
        loss = 0.0
    leaks = rng.random() < LEAK                              # spared acid is by-product sent to limestone
    c = {"desk": tri(rng, 1.0e5, 2.0e5, 4.0e5), "permit": tri(rng, 0.5e6, 2e6, 5e6),
         "capex": tri(rng, 1e6, 3e6, 6e6), "mrv1": tri(rng, 3.0e5, 5.5e5, 1.0e6),
         "fte1": tri(rng, 0.5, 1.5, 4.0), "ovh": tri(rng, 0.10, 0.20, 0.30),
         "var": tri(rng, 0.2, 1.0, 3.0), "cond_mrv": tri(rng, 1.2, 1.5, 2.5),
         "protocol": tri(rng, 0.3e6, 1.0e6, 3.0e6)}
    early = rng.random() < EARLY
    share_u, state_u = rng.random(), rng.random()
    full_net = eq * 1e6 * MCO2 * chem * eta * loss * (LEAK_FACTOR if leaks else 1.0) * 0.95
    known = eq * 1e6 * MCO2 * chem * 0.70 * 0.95             # what a year of titration would show
    keq = 0.0 if leaks else eq * 1e3                         # thousand eq of acid no longer bought, at 100 %
    return c, full_net, keq, known < MIN_NET, early, share_u, state_u


def outcome(w, state, share):
    """(yearly cost, net t/y, thousand eq of acid saved) for state 'full', 'partial' or 'no'."""
    c, full_net, keq, small, early, share_u, _ = w
    if small or (state == "no" and early):                   # stopped after the desk stage
        return c["desk"] * CRF, 0.0, 0.0
    if state == "no":                                        # refused after a full application
        return (c["desk"] + c["permit"]) * CRF, 0.0, 0.0
    left = 1.0 if state == "full" else share[0] + share_u * (share[1] - share[0])
    net = full_net * left
    mult = c["cond_mrv"] if state == "partial" else 1.0
    mrv = c["mrv1"] * (max(net, 5000.0) / 1e5) ** math.log10(1.0 / 0.55) * mult
    capex = c["capex"] * (1.5 if state == "partial" else 1.0)
    fte = c["fte1"] * FTE
    fixed = ((c["desk"] + c["permit"] + c["protocol"]) * CRF + capex * (1 + CLOSURE) * CRF
             + capex * 0.04 + mrv + fte + c["ovh"] * (mrv + fte))
    rf, rv = puro_fee(net)
    return fixed + rf + (c["var"] + rv) * net, net, keq * left


def sig(x, n=3):
    if x is None or x != x or x == float("inf"):
        return "no removal"
    if x == 0:
        return "0"
    return f'{float(f"{x:.{n}g}"):.10g}'


def worlds(paper):
    rng = random.Random(SEED)
    return [world(rng, paper) for _ in range(N)]


def means(ws, share):
    """state -> mean (cost, net, keq) over all worlds (common random numbers across weights)."""
    out = {}
    for s in ("full", "partial", "no"):
        tot = [0.0, 0.0, 0.0]
        for w in ws:
            o = outcome(w, s, share)
            for i in range(3):
                tot[i] += o[i]
        out[s] = [t / len(ws) for t in tot]
    return out


def mix(m, pf, pp, price):
    pn = 1 - pf - pp
    cost, net, keq = (pf * m["full"][i] + pp * m["partial"][i] + pn * m["no"][i] for i in range(3))
    saving = keq * price / KEQ_PER_T33
    return (cost - saving) / net, net, cost, saving


def spread(ws, pf, pp, share, price):
    per, nonet = [], 0
    for w in ws:
        u = w[6]
        state = "full" if u < pf else "partial" if u < pf + pp else "no"
        cost, net, keq = outcome(w, state, share)
        if net > 0:
            per.append((cost - keq * price / KEQ_PER_T33) / net)
        else:
            per.append(float("inf"))
            nonet += 1
    per.sort()
    q = lambda p: per[int(p * (len(per) - 1))]
    le = lambda lim: sum(1 for v in per if v <= lim) / len(per)
    return {"p10": sig(q(0.1)), "median": sig(q(0.5)), "p90": sig(q(0.9)),
            "share_no_removal": sig(nonet / len(per)), "share_le_20": sig(le(20)),
            "share_le_50": sig(le(50)), "share_le_100": sig(le(100))}


def chance_needed(m, ratio_full, target, price):
    """Smallest chance of any lasting consent q (split full:partial as ratio_full) giving expected <= target."""
    g = [ratio_full * m["full"][i] + (1 - ratio_full) * m["partial"][i] for i in range(3)]
    cg = g[0] - g[2] * price / KEQ_PER_T33      # cost less saving, consent held
    ng, cr = g[1], m["no"][0]
    if cg > target * ng:
        return None
    return cr / (target * ng - cg + cr)


# ---------------------------------------------------------------- precedents
PRE_COLS = ["case", "country", "year", "what_was_asked", "outcome", "outcome_class", "time_taken",
            "scale_alkali", "analogue_to_rosignano", "source_keys", "tag"]
PRECEDENTS = [
 ("Altéo Gardanne alumina outfall", "France", "2014-2018",
  "keep a sea outfall with a 6-year derogation; pH up to 12.4 against 9.5 (plus As, Al, Fe, COD, BOD5)",
  "granted by the prefect; court cut it from 2021 to 2019; CO2 treatment then planned instead", "granted, temporary, curtailed",
  "application May 2014 to order Dec 2015 (19 months); ruling July 2018", "270 m3/h effluent; alkali load not read",
  "close: EU industrial outfall, Mediterranean, pH above limit; but a time-limited bridge to treatment", "ta_alteo;tam_alteo_press", "S"),
 ("Ebb Carbon, Project Macoma, Port Angeles", "USA", "2024",
  "discharge electrochemical alkaline seawater above normal state pH into a mixing zone (two-year pilot)",
  "granted", "granted, pilot", "draft July 2024 to final 30 Oct 2024; application date not read",
  "not stated", "partial: pH above 9 allowed for CO2 removal, but pilot, mixing zone, US law",
  "wa_blog;ebb_macoma_paper;c2s_framework", "S"),
 ("WHOI LOC-NESS, Gulf of Maine", "USA", "2024-2025", "research permit to release 50 % NaOH from a ship",
  "granted (April 2025); run August 2025", "granted, research", "14 May 2024 to April 2025 (11 months)",
  "about 16,200 gal of 50 % NaOH, roughly 47 t NaOH [D on U]", "not close: one-off research dumping from a ship", "epa_locness;rdworld_locness", "S"),
 ("WHOI LOC-NESS, Martha's Vineyard phase", "USA", "2024", "same, nearer shore", "withdrawn by applicant after more lab work and stakeholder talks",
  "withdrawn", "May 2024 to late 2024", "not read", "not close", "epa_locness", "S"),
 ("Planetary, Halifax (Tufts Cove cooling-water outfall)", "Canada", "2023-2024",
  "add Mg(OH)2 slurry to an existing outfall, pH 6.5-9, suspended solids 40 mg/L",
  "approved 2023 for two years (a chemical-storage approval with outfall limits); amendment approved May 2024", "granted, two years, within pH 9", "amendment spring 2024 to May 2024",
  "company page: 10,200 t Mg(OH)2 dosed (unit and period unclear) [U]", "partial: industrial outfall, but stays within normal pH",
  "isometric_pdd;planetary_ns", "S (developer's document)"),
 ("Ebb Carbon at PNNL Sequim", "USA", "2024-2025", "release alkaline seawater through an existing permitted outfall",
  "run within the existing 6.0-9.0 limit; no new permission", "no new consent needed", "none", "small pulses",
  "analogue only for moving a set point inside the present band", "ebb_macoma_paper", "S"),
 ("Planetary and South West Water, St Ives Bay", "England", "2022-2025",
  "3-4 t test (2022), then up to 450 t Mg(OH)2 through a wastewater outfall",
  "test run; larger trial never decided; regulator had open requests; dropped April 2025 as commercially unviable, after strong local opposition",
  "stopped", "January 2022 to April 2025 without a decision", "about 4 t run; 450 t proposed", "partial: shows opposition and regulator caution",
  "hakai_stives;hits_stives", "U (press)"),
 ("Röst research centre, Hvalfjörður, first application", "Iceland", "2025", "research release of NaOH into a fjord",
  "rejected: no legal framework", "refused", "not read", "as below", "partial: legal gap caused a refusal", "dailynorthern", "U (press)"),
 ("Röst research centre, Hvalfjörður, second application", "Iceland", "2026", "up to 40,000 L of 30 % NaOH over 96 h",
  "research permit granted by the Foreign Ministry; legal basis disputed; release not confirmed", "granted, research, challenged",
  "about one year after the refusal", "about 16 t NaOH [D on U, A]", "not close: one-off research", "c2s_framework;dailynorthern", "U"),
 ("CarbonRun river liming, Saint-Maurice River", "Canada (Quebec)", "2026", "add limestone to a river for carbon removal",
  "approvals not yet obtained", "pending", "not decided", "not read", "not close", "carbonrun_search", "U (search summary)"),
 ("Acid-rain liming of lakes and rivers", "Sweden", "1982-present", "state-funded liming of acidified waters",
  "accepted, funded practice; peak above 200,000 t/y around 2000, since halved", "accepted practice", "standing programme",
  "about 100,000 t/y of lime products", "not close: restores acidified fresh water; does not raise pH above natural", "hav_2022", "S"),
 ("Solvay Rheinberg soda works", "Germany", "1999", "none read: distiller waste sent to the river with no acid step",
  "measured pH 9.5-11.3 at about 8.7 m3 per tonne of product", "standing discharge; the table shows no pH limit; permit not read", "standing",
  "not stated", "partial: same process; a regime where nothing was neutralised, so nothing to leave out", "uba_2001", "S"),
 ("Brunner Mond / Tata Winnington soda works, outfall W12", "England", "2007-2014",
  "permit for an outfall carrying clear distiller liquor to the River Weaver flood course",
  "granted: pH 5-11 (sample limit) after settling and pH adjustment; a stand-by outfall also 5-11; tightened to 5.5-10 or less once soda ash making stopped",
  "granted, standing, above 9.5", "application Aug 2005 to permit Feb 2007 (17 months)", "outfall flow limit 20,000 m3 a day (monthly mean), which includes the distiller liquor; alkali load not stated",
  "closest: same process and an ordinary works permit, no expiry date found; but some pH adjustment stayed, river, UK law", "ea_winnington", "S"),
 ("Rio Tinto Yarwun alumina, outfall W1", "Australia", "in force 2022", "standing permit for refinery effluent and seawater return",
  "granted: pH 6.5-9.5, diffuser with at least 1:54 dilution within 100 m", "granted, standing, up to 9.5", "not read", "not stated",
  "partial: alumina works with a mixing zone, but pH no looser than Rosignano's", "yarwun_ea", "S"),
 ("Şişecam Lukavac soda works", "Bosnia", "2024", "none read: overflow at pH 11.5 against 6.5-9",
  "permit requires neutralising with flue gas", "neutralisation required", "permit renewal", "about 400 m3/h",
  "close: same process, regulator chose neutralisation", "lukavac (site note)", "N"),
 ("Rosignano's own permit: suspended solids", "Italy", "2014-2022", "departure from the standard solids limit",
  "granted: cap of 250,000 t/y under a 2014 law tying such limits to output; chlorate and boron allowances too", "granted, other parameters",
  "review March 2019 to January 2022 (34 months)", "solids, not alkali", "shows this regulator and legislature can accommodate the works; not pH",
  "mite_pic", "S"),
 ("German High Seas Dumping Act amendment", "Germany", "2026", "law on marine geoengineering",
  "alkalinity addition allowed only as non-commercial research under permit; other dumping prohibited", "law: commercial dumping barred",
  "in force 9 June 2026", "none", "not close: covers dumping, not land outfalls", "uba_mge", "S"),
]

SOURCES = [
 ("mite_pic", "https://va.mite.gov.it/File/Documento/574322", "DM 38/2022 file with the commission opinion: prescriptions 17-35 (outfall SF limits, solids cap, mixing ban), BAT 10 discussion, water status, art. 29-sexies recitals", "opened"),
 ("mite_ph", "https://va.mite.gov.it/File/Documento/679794", "operator study July 2022: pH at SF, 3-hour mean within 5.5-9.5, HCl dosing, decree art. 1(3)(e)", "opened"),
 ("mite_1941", "https://va.mite.gov.it/it-IT/Oggetti/Info/1941", "portal list of AIA procedures for Solvay and Inovyn with dates, including review 127/19595 filed 15 Dec 2026", "opened"),
 ("mite_19164", "https://va.mite.gov.it/File/Documento/1414547", "start notice for procedure 127/19164 (dechlorination change), July 2026", "opened"),
 ("mite_19595_zip", "https://va.mite.gov.it/File/Documento/1464618", "content of review 127/19595: a zip archive; fetched by mistake, deleted unopened, not read", "not read (archive)"),
 ("dlgs152", "https://www.bosettiegatti.eu/info/norme/statali/2006_0152.htm", "arts. 5, 29-nonies, 29-sexies(9-ter), 101(1), (2), (3), (5), (6); unofficial consolidation, date of consolidation not checked", "opened"),
 ("dlgs152_all", "https://www.bosettiegatti.eu/info/norme/statali/2006_0152_allegati.htm", "Annex 5 part III: Table 5 list (pH not in it)", "opened"),
 ("arpat", "https://www.arpat.toscana.it/documentazione/report/sintesi-delle-attivita-di-controllo-di-arpat-presso-lo-stabilimento-solvay-chimica-italia-s.p.a/attachment_download/pubblicazione", "connection failed", "could_not_open"),
 ("tar_appeal", "https://www.ansa.it/toscana/notizie/2022/03/22/solvay-da-bluebell-al-wwf-ricorso-al-tar-su-rosignano_25e9dc9b-63bb-4368-ac5b-ae59d30daadb.html", "March 2022 appeal against DM 38 (solids); no ruling found", "search summary only"),
 ("lp_text", "https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/PROTOCOLAmended2006.pdf", "art. 1(4): dumping is from vessels, aircraft, platforms or structures at sea", "opened"),
 ("lc_statement", "https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/LC_LP/2023%20STATEMENT%20ON%20MARINE%20GEOENGINEERING.pdf", "2023: non-research marine geoengineering, alkalinity enhancement included, should be deferred", "opened"),
 ("columbia_2026", "https://blogs.law.columbia.edu/climatechange/2026/10/07/parties-to-the-london-convention-and-protocol-debate-marine-carbon-dioxide-removal-governance/", "HTTP 403; not retried", "could_not_open"),
 ("uba_mge", "https://www.umweltbundesamt.de/en/topics/water/seas/permitting-research-projects-on-marine", "amendment in force 9 June 2026: research only", "opened"),
 ("ta_alteo", "https://marseille.tribunal-administratif.fr/content/download/196036/file/26f47846859411de8ee7061ebebf4905.pdf", "interim order: application May 2014, 6-year derogation, pH up to 12.4 (claimants' statement), 270 m3/h", "opened"),
 ("tam_alteo_press", "https://marseille.tribunal-administratif.fr/content/download/195977/file/b34f0db7c5e394b1748150473f841d35.pdf", "press release 20 July 2018: derogation shortened to 31 Dec 2019", "opened"),
 ("wa_blog", "https://ecology.wa.gov/blog/july-2024/proposed-port-angeles-pilot-project-seeks-to-test-technology-to-pull-harmful-carbon-dioxide-out-of-t", "comment period and final permit dates; two-year pilot", "opened"),
 ("wa_paris", "https://apps.ecology.wa.gov/paris/PermitVersionDocuments.aspx?PermitId=924355", "permit documents index returned an empty page; the permit WA0991051 itself was not read", "could_not_open"),
 ("ebb_macoma_paper", "https://www.frontiersin.org/journals/environmental-engineering/articles/10.3389/fenve.2025.1641277/full", "Sequim trial within 6.0-9.0; Macoma permit allows below pH 9.8 into a mixing zone", "opened"),
 ("c2s_framework", "https://www.carbontosea.org/oae-field-research-environmental-impact-monitoring-framework/1-0-0/", "permitted-project tables: Macoma (7-12 at discharge point, 7.0-8.5 at mixing-zone edge: conflicts with the paper), Hvalfjordur, LOC-NESS", "opened"),
 ("epa_locness", "https://www.epa.gov/marine-protection-permitting/mprsa-research-permit-loc-ness-wilkinson-basin-study", "dates, withdrawal of one study, permit April 2025", "opened"),
 ("rdworld_locness", "https://www.rdworldonline.com/scientists-release-sodium-hydroxide-into-the-ocean-to-combat-acidification/", "about 16,200 gallons released", "search summary only"),
 ("isometric_pdd", "https://storage.googleapis.com/isometric--production--eu--public-documents/spl_1H4RJ0NBR1S0JKNR/prj_1H502CZZH1S0VMYW/pjd_1K5EZPEM31S0KEH1/pdd.pdf", "Nova Scotia approval 2023-3366981-00, pH 6.5-9, amendment May 2024 (developer's document)", "opened"),
 ("planetary_ns", "https://www.planetarytech.com/projects/nova-scotia/", "tonnage dosed", "opened"),
 ("hakai_stives", "https://hakaimagazine.com/features/a-dose-of-antacids-a-quaint-british-bay-and-a-public-relations-fiasco/", "tonnages, council vote, regulator's audit, pause", "opened (press)"),
 ("hits_stives", "https://www.hellorayo.co.uk/hits-radio/cornwall/news/magnesium-hydroxide-plans-abandoned-st-ives", "April 2025: plans dropped; regulator had outstanding requests", "opened (press)"),
 ("dailynorthern", "https://www.dailynorthern.com/34550/leaseholder-says-hvalfjord-permit-relies-on-unpassed-bill/", "2025 refusal, 2026 permit, dispute", "opened (press)"),
 ("carbonrun_search", "https://www.nationalobserver.com/2026/10/20/news/capture-carbon-company-proposes-adding-limestone-quebecs-saint-maurice-river", "approvals not yet obtained", "search summary only"),
 ("natobserver_402", "https://www.nationalobserver.com/2026/12/15/news/scientists-independent-assessment-carbon-project", "HTTP 402; not retried", "could_not_open"),
 ("hav_2022", "https://www.havochvatten.se/download/18.7b3c5e1618cf60211e36e03e/1705328473649/rapport-kalkaret-2022.pdf", "liming history and quantities", "opened"),
 ("uba_2001", "https://www.umweltbundesamt.de/system/files/medien/publikation/long/3233.pdf", "Table 2: Rheinberg pH 9.5-11.3 direct to the river", "opened"),
 ("mite_562917", "https://va.mite.gov.it/File/Documento/562917", "2021 commission opinion on an AIA change; nothing on the pH limit used", "opened"),
 ("mite_356751", "https://va.mite.gov.it/File/Documento/356751", "2019 study on ammonia basins; not relevant", "opened"),
 ("mite_1946", "https://va.mite.gov.it/it-IT/Oggetti/Info/1946", "neighbouring INEOS installation's procedures; not used", "opened"),
 ("mite_docs", "https://va.mite.gov.it/it-IT/Oggetti/Documentazione/1941/19595", "document lists for procedures 19595, 19164, 14123", "opened"),
 ("caa_alteo", "https://marseille.cour-administrative-appel.fr/decisions-de-justice/dernieres-decisions/alteo-gardanne", "stay of the 2019 deadline refused", "opened"),
 ("imo_lclp", "https://www.imo.org/en/OurWork/Environment/Pages/London-Convention-Protocol.aspx", "no definition of dumping; also meeting note whatsnew-2170, neither used", "opened"),
 ("ea_winnington", "https://assets.publishing.service.gov.uk/media/5a80743ae5274a2e8ab503c5/Partial_Surrender_and_Consolidation_Notice.pdf", "Tata Chemicals Europe permit EPR/SP3630BE: Table 1.1.1 (pH adjustment of clear liquor), 2.2.4a, 2.2.5a (W12 pH 5-11), 2.2.5b; permit issued 9 Feb 2007", "opened (second session)"),
 ("yarwun_ea", "https://storagesolutiondocsprod.blob.core.windows.net/register-documents-ea/EPPR00926513.pdf", "environmental authority: W4 dilution 1:54, Table 2 W1 pH 6.5-9.5", "opened (second session)"),
 ("omaha_softening", "https://mudomaha.com/sites/default/files/NPDES%20Studies%20Memos%203-6.pdf", "HTTP 403; search summary: two lime-softening plants whose permits require pH mixing-zone studies", "could_not_open"),
 ("dlgs152_recheck", "https://www.bosettiegatti.eu/info/norme/statali/2006_0152.htm", "second session: refused (code 999), so the first session's reading of arts. 29-sexies and 101 was not re-checked", "could_not_open"),
 ("limenet", "https://www.limenet.tech/", "page fetched; no permit text found; the company's claim of an Italian wastewater permit for a pH-balanced release rests on a search summary", "opened, nothing used"),
]


def write(name, cols, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def main():
    write("precedents.csv", PRE_COLS, PRECEDENTS)
    write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"],
          [(k, u, r, "2027-01-01", s) for k, u, r, s in SOURCES])

    cols = ["kind", "deployment", "weights", "acid_credit", "acid_usd_per_t_33pct", "p_full", "p_partial",
            "share_left_out_partial", "target_usd", "expected_usd_per_net_t", "chance_needed",
            "expected_net_t_per_yr", "p10", "median", "p90", "share_no_removal", "share_le_20",
            "share_le_50", "share_le_100"]
    rows, led = [], []
    for dep, paper in (("Rosignano", False), ("paper 200,000 t/y works", True)):
        ws = worlds(paper)
        cache = {s: means(ws, s) for s in (SITE_SHARE, MY_SHARE, CHECK_SHARE)}
        rules = [("strict", None)] + [("avoided acid purchase counted (not the study's rule)", p) for p in ACID_PRICES]
        for label, pf, pp, share in WEIGHTS:
            for rule, price in rules:
                e, net, cost, sav = mix(cache[share], pf, pp, price or 0.0)
                sp = spread(ws, pf, pp, share, price or 0.0)
                rows.append(["expected", dep, label, rule, "" if price is None else sig(price), pf, pp,
                             f"{share[0]}-{share[1]}", "", sig(e), "", sig(net)] +
                            [sp[k] for k in ("p10", "median", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100")])
                if "certain" not in label and price in (None, 87.5, 150.0):
                    missing = []
                    if paper:
                        missing.append("PAPER CASE: no works of this size is known")
                    elif e <= 5:
                        missing.append("PAPER CASE: rests on an assumed acid price")
                    if price is not None:
                        missing.append(f"assumes the works saves {sig(price)} USD per tonne of 33 % acid not bought; no price for this works is known")
                    missing.append("consent is not held; consent weights are AI judgment; alkali load inferred; uptake unmeasured; no registry method for leaving acid out")
                    var = f"expected (E20) {dep}; {label}; " + ("strict" if price is None else f"avoided acid purchase counted (not the study's rule), {sig(price)} USD/t")
                    led.append(["alkaline wastewater left un-neutralized (class A)", var, "AI model on desk inputs; judged consent",
                                2025, "", "", sig(e), sp["p10"], "A", sig(net / 1e6),
                                "titration and first talk; application (also when refused); method development; capital; closure; O&M; monitoring; staff; overhead; registry; acid leakage; CaCO3 loss",
                                "; ".join(missing), "lawful discharge above pH 9.5; small documented load",
                                "mite_pic;mite_ph;dlgs152;effluent_sites;rules_e20", "D on A"])
        for label, ratio, share in (("full:partial 3:17, site note share", 0.15, SITE_SHARE),
                                    ("full:partial 1:4, first version's share", 0.2, MY_SHARE),
                                    ("full:partial 1:5, second session's share", 1 / 6, CHECK_SHARE),
                                    ("partial only", 0.0, MY_SHARE), ("full only", 1.0, MY_SHARE)):
            for rule, price in rules:
                for t in TARGETS:
                    q = chance_needed(cache[share], ratio, t, price or 0.0)
                    rows.append(["threshold", dep, label, rule, "" if price is None else sig(price), "", "",
                                 f"{share[0]}-{share[1]}", sig(t), "",
                                 "never (above target even with consent certain)" if q is None else sig(q)] + [""] * 8)
        # acid price at which the expected cost is $20, per weight set
        for label, pf, pp, share in WEIGHTS:
            e, net, cost, sav = mix(cache[share], pf, pp, 1.0)
            _, _, c0, _ = mix(cache[share], pf, pp, 0.0)
            price20 = (c0 - 20 * net) / sav
            rows.append(["acid price for $20", dep, label, "avoided acid purchase counted (not the study's rule)",
                         sig(price20), pf, pp, f"{share[0]}-{share[1]}", "20"] + [""] * 10)
    write("expected.csv", cols, rows)
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
                         "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
                         "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
                         "source_keys", "tag"], led)

    ch_cols = ["outcome_or_item", "central", "low", "high", "site_note", "basis", "tag", "first_version"]
    # [D] magnesium hydroxide that might stay solid if no acid were dosed, against the solids cap
    mg = [meq * 1e6 * 29.16 / 1e6 for meq in (400, 550, 700)]
    # [D] alkali at Rosignano expressed as NaOH, and research releases
    naoh = [meq * 1e6 * 40.0 / 1e6 for meq in (400, 700)]
    chances = [
        ("full consent: lasting permission to leave out most of the acid", "2 %", "0.3 %", "5 %", "3 %",
         "no case found of a lasting permission to stop neutralising; pH 9.5 is a national value the permit may not loosen; needs a regional or national act, or a lawyer's reading of art. 101(1), then a permit change", "A (judgment)", "1 % (0.2-3)"),
        ("lasting partial consent: raised or seasonal limit, about 6-60 % of the acid left out", "10 %", "3 %", "20 %", "17 %",
         "England gave a soda works a standing limit of pH 11; art. 101(2) lets a region set another pH value; Italy has already bent solids, boron and chlorate limits for this works; Washington allowed a high pH into a mixing zone; Italian pH applies at the end of the channel", "A (judgment)", "4 % (1-12)"),
        ("trial only (no lasting tonnes, counted as no consent)", "10 %", "3 %", "20 %", "not separated",
         "research permits have been granted (USA, Iceland); a trial is not a consent for permanent discharge", "A (judgment)", "same"),
        ("no lasting consent (includes trial only)", "88 %", "75 %", "96.7 %", "80 %", "remainder", "D on A", "95 % (85-98.8)"),
        ("years to a lasting decision", "3", "2", "5", "not stated",
         "Rosignano procedures took 3 months (minor change) to 34 months (full review); a norm change comes first", "A on S", "same"),
        ("cost of applying, USD million", "2", "0.5", "5", "0.5-2-5",
         "no published cost found; the site note's assumption is kept", "A", "same"),
        ("Mg(OH)2 possibly left solid without acid, kt/y (cap on all solids 250 kt/y)", sig(mg[1] / 1000), sig(mg[0] / 1000), sig(mg[2] / 1000), "",
         "ceiling: every equivalent counted as solid Mg(OH)2, 29.16 g/eq", "D", "same"),
        ("alkali at stake at Rosignano as NaOH, kt/y", "", sig(naoh[0] / 1000), sig(naoh[1] / 1000), "",
         "400-700 million equivalents, 40 g/eq", "D on A", "same"),
    ]
    write("chances.csv", ch_cols, chances)
    for r in rows:
        if r[0] == "expected" and r[1] == "Rosignano":
            print(r[2], "|", r[4] or "strict", "|", r[9], "| net", r[11])
    for r in rows:
        if r[0] == "threshold":
            print(r[1], "|", r[2], "|", r[4] or "strict", "|", r[8], "|", r[10])
    for r in rows:
        if r[0] == "expected" and r[1] != "Rosignano":
            print("P", r[2], "|", r[4] or "strict", "|", r[9], "| net", r[11])
        if r[0] == "acid price for $20":
            print("BE", r[1], r[2], r[4])
    print([c[1:4] for c in chances[-2:]])


if __name__ == "__main__":
    main()
