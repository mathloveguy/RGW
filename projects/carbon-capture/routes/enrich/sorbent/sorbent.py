#!/usr/bin/env python3
"""Moisture-swing sorbent line. Stdlib only. Writes sorbent.csv, ledger.csv, sources.csv."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = 44.009        # g CO2/mol
UP = 0.90         # [A] uptime
NET = 0.90        # [A] net factor, as routes/cycle variant B'


def crf(r, n):
    return r / (1 - (1 + r) ** -n)


# Real rate giving CRF 7.5 %/y over 25 y (same convention as routes/cycle).
lo, hi = 1e-6, 0.2
for _ in range(100):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if crf(mid, 25) < 0.075 else (lo, mid)
R = lo


def inventory(q, cycles):
    """kg dry sorbent per (t CO2/yr). q = working capacity, mol/kg."""
    return 1 / (q * M * 1e-6 * cycles * 365.25 * UP)


def cost(price, q, cycles, life):
    """$/gross t: sorbent purchase annualized over its life."""
    return price * inventory(q, cycles) * crf(R, life)


def price_for(target, q, cycles, life):
    return target / (inventory(q, cycles) * crf(R, life))


def life_for(target, price, q, cycles):
    """years of life needed; None if interest alone exceeds the target."""
    c = target / (price * inventory(q, cycles))
    if c <= R:
        return None
    a, b = 1e-3, 1e4
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if crf(R, m) > c else (a, m)
    return a


# Commodity resin: trade unit values, UN Comtrade 2024, HS 391400, all ion exchangers.
CN_EXPORT = 394095050.0 / 171560522.328
US_IMPORT = 389845703.0 / 58315307.0
US_EXPORT = 287817509.0 / 17874611.0
IN_EXPORT = 87617697.959 / 24291572.485
WATER_AS_SHIPPED = 0.50   # [A] mass fraction; IRA900 beads hold 58-64 wt% (VMS preprint)
CN_DRY = CN_EXPORT / (1 - WATER_AS_SHIPPED)

# Made-in-China listing, 201x7 (gel strong-base anion) resin: $2,900/t FOB asking price; page gives
# >=1.4 mmol/mL wet, >=3.6 mmol/g dry and 0.67-0.73 g/mL apparent wet density.
ANION_SOLIDS = (1.4 / 3.6) / 0.70
ANION_DRY = 2.90 / ANION_SOLIDS

# Measured outdoor productivity, mol CO2/kg dry sorbent/day: 782 g in 7 days (arXiv 2508.02650, p. 9-10)
# from 278 two-gram packets (188 + 50 + 40, p. 29).
FIELD = 782 / 44.009 / (278 * 2 / 1000) / 7
# The preprint's own cost-model rates (its Table S1), umol/g/s: practical 0.08 on, 0.5 off;
# aspirational 0.125 on, 2 off.
PRACT = 0.0864 / (1 / 0.08 + 1 / 0.5) * 1000
ASPIR = 0.0864 / (1 / 0.125 + 1 / 2) * 1000
# Wind tunnel at 5 m/s, 15 % RH: 90 % of capacity loaded in 80 min and released in 15 min.
LAB = [0.9 * q * 1440 / 95 for q in (0.50, 0.675)]

# name: (price $/kg dry, q mol/kg, cycles/day, life y, tag, sources, note)
# For productivity-based rows only q x cycles matters; 9 cycles/day is nominal (2 h day, 4 h night).
CASES = {
    "field_rate_mean_price_2y": (54, FIELD / 9, 9, 2, "D", "flory2025", "measured outdoor rate; $54/kg; life assumed"),
    "field_rate_floor_price_2y": (7, FIELD / 9, 9, 2, "D", "flory2025", "measured outdoor rate; $7/kg; life assumed"),
    "field_rate_floor_price_3y_central": (7, FIELD / 9, 9, 3, "A", "flory2025", "central case; life assumed"),
    "field_rate_floor_price_5y": (7, FIELD / 9, 9, 5, "D", "flory2025", "as above with the preprint's assumed 5 y"),
    "mesh_packet_life_0.5y": (7, FIELD / 9, 9, 0.5, "D", "flory2025;cyano2025", "packet (mesh) failure in summer, not resin life"),
    "preprint_aspirational": (54, ASPIR / 24, 24, 10, "D", "flory2025", "Table S1 aspirational rates, 10 y; not demonstrated"),
    "supplement_practical_unconfirmed": (7, 0.56, 6, 2, "U", "florysi2025", "values the first session read in the supplement; differ from the preprint"),
    "optimistic_5y_no_fade": (CN_DRY, 0.70, 12, 5, "A", "comtrade2024;flory2025;dupont2026", "trade-value price; 2 h cycle; water-service life; no fade; capacity 0.70 EXCEEDS the isotherm reading of 0.47-0.52"),
    "optimistic_5y_no_fade_q050": (CN_DRY, 0.50, 12, 5, "A", "comtrade2024;guzzo2025;dupont2026", "as optimistic_5y_no_fade but 0.50 mol/kg, within the isotherm reading; no fade"),
    "optimistic_3y": (7, 0.52, 12, 3, "A", "guzzo2025;flory2025", "isotherm working capacity at 1 % product; $7; 3 y"),
}

print(f"implied real rate {R*100:.2f} %; CRF 5 y {crf(R,5):.4f}")
print(f"Comtrade 2024 $/kg as shipped: CN export {CN_EXPORT:.2f}, IN export {IN_EXPORT:.2f},"
      f" US import {US_IMPORT:.2f}, US export {US_EXPORT:.2f}; CN dry basis {CN_DRY:.2f}")
print(f"201x7 anion resin listing: solids {ANION_SOLIDS:.2f}, ${ANION_DRY:.2f}/kg dry")
print(f"mol/kg/day: outdoor measured {FIELD:.2f}; preprint practical rates {PRACT:.2f}, aspirational {ASPIR:.1f};"
      f" wind tunnel 5 m/s {LAB[0]:.1f}-{LAB[1]:.1f}; vacuum-swing model at 0.28-0.55 kg/kg/day"
      f" {280/M:.1f}-{550/M:.1f}")
print(f"preprint practical inventory without downtime {1e6/(PRACT*M*365.25):.1f} kg per t/y; its Table S7 implies {2.1*5:.1f}")
print(f"ResinTech SBG1 retail $505.88/ft3 = {505.88/28.317:.1f} $/L")

res = {}
for n, (p, q, c, L, tag, src, note) in CASES.items():
    inv, x = inventory(q, c), cost(p, q, c, L)
    res[n] = (inv, x)
    print(f"{n:34s} p={p:6.2f} q={q:.2f} cyc/d={c:5.1f} L={L}: {inv:6.2f} kg per t/y,"
          f" ${x:8.2f}/gross t, ${x/NET:8.2f}/net t")

# Fade: 70 % left after 9,700 cycles (second-hand aging figure, unconfirmed), exponential.
from math import exp, log
kT = -log(0.70) / 9700 * 12 * 365.25 * UP * 5
MEANCAP = (1 - exp(-kT)) / kT
print(f"optimistic case with fade: {12*365.25*UP*5:.0f} cycles, {exp(-kT)*100:.0f} % left at 5 y,"
      f" mean {MEANCAP*100:.0f} %: ${res['optimistic_5y_no_fade'][1]/MEANCAP:.1f}/gross t")

VAC = 500 / M / 24   # vacuum-swing model, 0.50 kg/kg/day at 50 % RH
print("vacuum-swing model rate at CN dry price: " + ", ".join(f"{L} y ${cost(CN_DRY, VAC, 24, L):.1f}/t" for L in (5, 10)))

# The inventory implied by the cycle note's $1.80/t at $1/kg, 5 y, no financing.
inv180 = 1.80 * 5 / 1
print(f"cycle note: {inv180:.1f} kg per t/y = {1000/inv180/M/365.25/UP*1000:.1f} mol/kg/day;"
      f" with financing ${1*inv180*crf(R,5):.2f}/t")
for price in (CN_DRY, 7, 54):
    print(f"  cycle-note inventory at ${price:.2f}/kg, 5 y: ${price*inv180*crf(R,5):.1f}/t")

print("\nBreak-even price ($/kg dry) for target $1/$2/$5:")
for q, c in ((0.56, 6), (FIELD / 9, 9), (0.52, 12), (0.70, 12), (ASPIR / 24, 24)):
    for L in (0.5, 2, 5, 10):
        print(f"  q={q:.2f} c={c:.1f} L={L:>4}: " + " / ".join(f"{price_for(t,q,c,L):6.2f}" for t in (1, 2, 5)))
print("Life (y) needed for $1/$2/$5:")
for price in (1, CN_DRY, 7, 54):
    for q, c in ((0.56, 6), (0.70, 12)):
        v = [life_for(t, price, q, c) for t in (1, 2, 5)]
        print(f"  ${price:5.2f}, q={q}, c={c}: "
              + " / ".join("never" if a is None else f"{a:.1f}" for a in v))

print("\nWater, t per t CO2:")
theory = 3 * 18.015 / M
# Fig. 6 of Guzzo et al. (read by eye): water loading at 25 C about 3.5 and 14 mmol/g at 15 and 80 % RH.
vap = (14 - 3.5) / 0.52 * 18.015 / M
dipA = 3.3 / (0.56e-3 * M)
dipE = 1.0 / (0.56e-3 * M)
print(f"  stoichiometric 3:1 {theory:.2f}; vapor swing 15-80 % RH {vap:.1f};"
      f" wet Excellion sheet {dipE:.0f}; wet A501 packet {dipA:.0f}; preprint model 3 g/g / 0.675 mol/kg = {3/(0.675e-3*M):.0f}")
for t in (theory, vap, dipE, 100):
    print(f"  {t:6.1f} t/t: ${0.1*t:.2f} at $0.1/m3, ${1*t:.2f} at $1/m3,"
          f" ${0.22*t:.2f}-{0.36*t:.2f} at the preprint's $0.22-0.36/m3")
print("Working capacity, 15 % RH load to 80 % RH release at 25 C (figure reading):")
for ppm, qw in ((10000, 0.30), (30000, 0.33), (57000, 0.35)):
    print(f"  product {ppm/1e4:.1f} % CO2: {0.82-qw:.2f} mol/kg")

with open(HERE / "sorbent.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["property", "value", "conditions", "source_key", "tag"])
    w.writerows([
        ["max loading, mol/kg", "0.82 / 0.64", "Fiban A1 fiber, 15 % RH, 25 / 45 C, saturates near 200 ppm", "guzzo2025", "S"],
        ["loading at 80 % RH, mol/kg", "about 0.2 at 400 ppm; 0.30 at 1 %; 0.35 at 6 %", "25 C, read by eye from Fig. 8", "guzzo2025", "S"],
        ["release partial pressure, kPa", "5-10", "wet resin, highest at 45 C and full load; article statement, no table", "lackner2009", "S"],
        ["working capacity at 1 % product, mol/kg", "0.52", "0.82 - 0.30", "guzzo2025", "D"],
        ["IEC, mol/kg", "1.7 (0.85 CO2); 1.91; beads 2.1-2.4; Excellion 1.2", "theoretical CO2 is half the IEC", "lackner2009;vms2026;cyano2025", "S"],
        ["effective capacity, mol/kg", "0.675 practical; 4.0 aspirational", "preprint Table S1; aspirational not demonstrated", "flory2025", "S"],
        ["wind-tunnel capacity, mol/kg", "about 0.50", "A501 packets, 5 m/s, 15 % RH; read from Fig. S5B; authors note chamber leak", "flory2025", "S"],
        ["effective capacity, mol/kg", "0.56 practical; 1.6 aspirational; 0.7 wind tunnel", "first session's reading of the supplement; could not be reopened", "florysi2025", "U"],
        ["outdoor productivity, mol/kg/day", f"{FIELD:.2f}", "782 g CO2 in 7 days, 278 two-gram packets, 24.4 C, 16.7 % RH, May 2024, release into alkaline pond", "flory2025", "D"],
        ["loading and release time, min", "80 to 90 % loaded; about 15 to 90 % released", "5 m/s, 15 % RH, 25 C; release into 10 mM Na2CO3", "flory2025", "S"],
        ["vacuum-swing productivity, kg/kg/day", "0.55 / 0.50 / 0.44 / 0.28 at 20 / 50 / 65 / 80 % RH", "model at 5 MJ/kg; needs vacuum and pure water vapor", "vms2026", "S"],
        ["assumed resin life, y", "5 practical; 10 aspirational", "preprint Table S1, reference column says Assumption", "flory2025", "S"],
        ["half-time, min", "28.6 release / 31.1 uptake", "50 um Fumasep FAA-3 membrane, 30 to 55 ppt water and back", "kaneko2022", "S"],
        ["uptake rate, umol/g/s", "0.09 at 1.6 m/s; 0.14 at 5 m/s", "A501 packets, 15 % RH, 22 C; not reopened", "florysi2025", "U"],
        ["release rate, umol/g/s", "0.24 Excellion; about 1 A501", "into alkaline solution, not gas; not reopened", "florysi2025", "U"],
        ["cycle time used outdoors, h", "2 day, 4 night", "Arizona, May 2024", "flory2025", "S"],
        ["uptake surface flux, umol/m2/s", "10-80", "carbonate to bicarbonate range", "lackner2009", "S"],
        ["water use, t/t", "about 100", "life-cycle model input: 3 g water/g resin in a dipped wet packet; not an outdoor measurement", "flory2025", "S"],
        ["water use, t/t", "1.4-3.5", "model of vacuum vapor swing, evaporation to air only", "vms2026", "S"],
        ["water use, t/t", f"{vap:.1f}", "vapor-only swing 15 to 80 % RH, all sorbed water lost", "guzzo2025", "D"],
        ["low temperature limit, C", "about -5", "kinetics too slow below; developer statement", "lackner2009", "S"],
        ["anion resin life in water treatment, y", "3-8 (gel type 1: 6; 3 %/y capacity, 5 %/y attrition)", "not air service", "dupont2026", "S"],
        ["aging estimate", "~85 % after ~4,300 cycles; ~70 % after ~9,700", "Excellion, accelerated aging, cited second-hand; not reopened", "florysi2025", "U"],
        ["outdoor capacity, % of new", "35 d: 25 (70 after cleaning); 302 d: 10 (35 after cleaning)", "CO2 delivered into 10 mM Na2CO3 by dipped A501 packets; 33 and 78 of the days in algae culture; about 143 and 1,380 cycles", "cyano2025", "S"],
        ["fiber stability", "no significant change after 1,000 cycles", "Fiban A1; Soldatov, cited second-hand; conditions not given", "guzzo2025", "S"],
        ["bicarbonate-form oxidation", "oxidative degradation after 4 weeks of wet-dry cycles, faster than chloride form", "styrenic quaternary ammonium polyionic liquid; cited second-hand; no rate", "cyano2025", "S"],
        ["resin backbone loss in groundwater", "0.08 % of carbon in 10,000 y at 18 C (Arrhenius)", "Dowex 21K, iodide-loaded, submerged; not air or bicarbonate service", "srs2002", "S"],
        ["CO2 in collector gas during wash, ppm", "several thousand", "developer observation, carbonate wash, no table", "lackner2009", "S"],
        ["developer change of process", "moisture-assisted vacuum swing dropped for thermal vacuum swing", "winter weather, water, further development needed", "austell2023", "S"],
        ["resin price range, $/kg", "7-100", "TEA input, Table S5, one cited reference; mean used is 54", "flory2025", "S"],
        ["ion exchanger unit value, $/kg", f"CN export {CN_EXPORT:.2f}; IN export {IN_EXPORT:.2f}; US import {US_IMPORT:.2f}; US export {US_EXPORT:.2f}", "HS 391400, 2024, all types, shipped weight", "comtrade2024", "S"],
        ["anion resin asking price, $/kg", f"2.90-2.93 as shipped; {ANION_DRY:.1f} dry", "201x7 gel strong-base resin, FOB China, 1 t minimum, marketplace listing", "mic2026", "S"],
        ["MechanicalTree capture, kg/day", "up to 90 expected ('carbon'); no measurement found", "developer claim, 2022", "asu2022", "S"],
        ["Avnos pilot", "30 t CO2/y, 150 t water/y, <$250/t by 2030", "developer claim, search snippet", "avnos_search", "U"],
    ])

with open(HERE / "ledger.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("route variant evidence_class basis_year gross_cost_usd_per_t net_factor net_cost_usd_per_net_t "
                "lowest_credible_usd_per_net_t durability_class scale_mt_per_yr_at_that_cost items_included "
                "items_missing binding_constraint source_keys tag").split())
    for n, (p, q, c, L, tag, src, note) in CASES.items():
        x = res[n][1]
        w.writerow(["moisture-swing enrichment (sorbent line only)", n,
                    "AI calculation from lab, pilot and trade inputs", "2024-2025 (not escalated)",
                    f"{x:.2f}", NET, f"{x/NET:.2f}", "", "", "",
                    "sorbent purchase and replacement: " + note,
                    "contactor, packets, water, enclosure, absorption, storage, O&M, MRV",
                    "capacity x cycles x life", src, tag])

with open(HERE / "sources.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["key", "url", "what_was_read", "date_opened", "status"])
    rows = [
        ("lackner2009", "https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf", "sections 3-6", 1),
        ("guzzo2025", "https://par.nsf.gov/servlets/purl/10600043", "Chem. Eng. J. 514, 163024: abstract, Figs 6-8, Table 7", 1),
        ("flory2025", "https://arxiv.org/pdf/2508.02650", "full text and supplementary pages 20-31 (Tables S1-S9, Figs S4, S5)", 1),
        ("florysi2025", "https://ndownloader.figshare.com/files/67452171", "first session: Tables S1-S5, p. S15; second session: 403, could not reopen", 0),
        ("cyano2025", "https://arxiv.org/pdf/2508.04547", "sorbent IEC, outdoor biofouling, damage, QA loss", 1),
        ("vms2026", "https://arxiv.org/pdf/2606.26438", "abstract, methods, sorbent characterization", 1),
        ("kaneko2022", "https://www.osti.gov/pages/servlets/purl/1881281", "PCCP accepted manuscript, Table 2", 1),
        ("dupont2026", "https://www.dupont.com/content/dam/water/amer/us/en/water/public/documents/en/IER-Resin-wear-out-Guidelines-TechFact-45-D01119-en.pdf", "Table 1 and text", 1),
        ("comtrade2024", "https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=156&period=2024&cmdCode=391400&flowCode=X,M&partnerCode=0&motCode=0&customsCode=C00&partner2Code=0", "world totals; also reporterCode 842 and 699", 1),
        ("asu2022", "https://news.asu.edu/20220415-solutions-first-mechanicaltree-installed-asu-carbon-collect-tempe", "article (via fetch summary)", 1),
        ("behbahani", "https://par.nsf.gov/servlets/purl/10486089", "new QA polysulfone sorbents, capacities", 1),
        ("srs2002", "https://www.osti.gov/servlets/purl/799356", "Resin Longevity Studies, Dowex 21K, text and Table 3 discussion", 1),
        ("austell2023", "https://netl.doe.gov/sites/default/files/netl-file/23CM_CDR31_Austell.pdf", "Carbon Collect / ASU DOE project slides, risk table", 1),
        ("mic2026", "https://extrepureresin.en.made-in-china.com/product/aNcmGgYdaWVp/China-201-7-Strong-Alkaline-Anion-Resin-Ion-Exchange-Resin.html", "price, capacity, density; asking price, not a quote", 1),
        ("princeton2024", "https://international.princeton.edu/news/engineers-use-moisture-pull-carbon-dioxide-out-air", "press article", 1),
        ("klaschka1967", "https://core.ac.uk/download/76994368.pdf", "403; thermal stability of nine anion resins", 0),
        ("nrel63275", "https://nrel.gov/docs/fy15osti/63275.pdf", "no response; quaternary ammonium hydroxide kinetics", 0),
        ("us10807042", "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10807042", "429; greenhouse enrichment patent", 0),
        ("servapure", "https://www.servapure.com/ResinTech-SBG1-Strong-Base-Anion-Exchange-Resin-Cl-Form-1-Cubic-Foot_p_9386.html", "search snippet only", 0),
        ("avnos_search", "https://www.businesswire.com/news/home/20231106857589/en", "403; claims from search snippets", 0),
        ("wang2013", "https://pubs.rsc.org/en/content/articlehtml/2013/cp/c2cp43124f", "403", 0),
        ("shi2017pone", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5480984/", "bot check", 0),
        ("nasem2019", "https://www.nationalacademies.org/read/25259/chapter/7", "bot check", 0),
        ("delft2024", "https://repository.tudelft.nl/file/File_4128e48e-3f71-4fd5-9dd0-d4c5cda0ac1a", "404", 0),
    ]
    for k, u, what, ok in rows:
        w.writerow([k, u, what, "2026-12-31", "opened" if ok else "could_not_open"])
