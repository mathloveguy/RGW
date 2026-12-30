#!/usr/bin/env python3
"""Rebuilds verification.csv and sources.csv. Stdlib only, no network."""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
USD_PER_EUR = 1.130    # 2025 ECB average, taken from ../../ancillary (not reopened here)
USD_PER_GBP = 1.2785   # 2024 ECB average, same source
rows = []  # programme, scale, cost, unit, currency, year, what_is_included, source_key, tag


def add(programme, scale, cost, unit, cur, year, what, src, tag):
    rows.append([programme, scale, cost, unit, cur, year, what, src, tag])


# Compliance programmes
add("EU ETS stationary", "all sizes", "0.2-0.8", "per tCO2", "EUR", 2023, "all MRV and accreditation, operator costs, standard-cost extrapolation", "swd2026", "S")
add("EU ETS stationary", "largest installations", "0.1-0.4", "per tCO2", "EUR", 2023, "all MRV", "swd2026", "S")
add("EU ETS stationary", "below 25 kt/y", "3-7", "per tCO2", "EUR", 2023, "all MRV", "swd2026", "S")
add("EU ETS stationary", "average installation", "9000", "per installation-year", "EUR", 2023, "verification only (58000 monitoring, 27000 reporting)", "swd2026", "S")
for t in (1e6, 1e7):
    add("EU ETS verification, derived", f"{t/1e6:g} Mt/y", f"{9000/t:.4f}", "per tCO2", "EUR", 2023, "all-size average fee divided by tonnes; large sites probably pay more than average", "swd2026", "D")
add("EU ETS aviation", "54 Mt over 378 operators", "0.2-0.4", "per tCO2", "EUR", 2023, "all MRV", "swd2026", "S")
add("EU ETS administrative cost study", "average", "0.16", "per tCO2", "EUR", 2016, "all MRV (as cited in SWD 2026)", "swd2026", "S")
for scale, c in (("below 25 kt/y", "2.83"), ("25-50 kt/y", "0.59"), ("50-500 kt/y", "0.34"), ("above 500 kt/y", "0.03")):
    add("UK participants in EU ETS phase III", scale, c, "per tCO2e", "GBP", 2015, "weighted compliance cost, mainly MRV", "uk_cost", "S")
add("US GHGRP Subpart RR, saline reference site", "1.84 Mt/y, first year", f"{318000/1842885:.3f}", "per t received", "USD", 2008, "reporting cost 318000 per year incl MRV-plan duties; EPA reporting programme, ex-ante estimate", "fr2010", "D")
add("US GHGRP Subpart RR, saline reference site", "1.84 Mt/y, second year", f"{240000/1842885:.3f}", "per t received", "USD", 2008, "as above", "fr2010", "D")
add("US GHGRP RR and UU average", "50.6 Mt/y, 93 projects", "0.02", "per t", "USD", 2008, "reporting cost only", "fr2010", "S")
add("California MRR, simple facility", "per facility", "3000-20000", "per year", "USD", 2007, "reporting (and verification where required), ex-ante", "carb2007", "S")
add("California MRR, medium complexity", "per facility", "7000-50000", "per year", "USD", 2007, "reporting and verification, ex-ante", "carb2007", "S")
add("California MRR, refinery-class", "per facility", "50000-300000", "per year", "USD", 2007, "reporting incl monitoring equipment, ex-ante", "carb2007", "S")
add("California MRR 2018 amendments", "newly subject entity", "5155", "per year after year one", "USD", 2018, "added cost, mostly verification; small electricity importers", "carb2018", "S")

# Field monitoring of stored CO2
add("Commercial CO2 storage monitoring", "about 1 Mt/y", "1-4", "million per year (= per t at 1 Mt/y)", "USD", 2020, "monitoring programme, no verifier or registry", "ieaghg", "S")
add("Sleipner", "about 1 Mt/y", "2.0", "per tCO2", "EUR", 2018, "monitoring estimates incl 4D seismic; excludes staff", "ieaghg", "S")
add("Quest", "about 1 Mt/y", "1.5-2.0", "per tCO2", "CAD", 2017, "operational monitoring, from interviews", "ieaghg", "S")
add("Michigan MRCSP", "2.2 Mt over 1996-2018", "1.23", "per tCO2", "USD", 2018, "monitoring invoices; excludes wells and staff", "ieaghg", "S")

# Registry list fees, one project, one verification a year
def puro(t):
    return {1e5: 4.00, 1e6: 0.90, 1e7: 0.40}[t]

iso = {1e5: 6.0, 1e6: 3.0, 1e7: 3.0}
for t in (1e5, 1e6, 1e7):
    s = f"{t/1e3:g} kt/y"
    add("Verra VCS", s, f"{(0.23*t + 750 + 2500)/t:.3f}", "per t", "USD", 2026, "levy + account + verification review; auditor extra", "verra", "D")
    add("Gold Standard", s, f"{(0.25*t + 1000 + 2000)/t:.3f}", "per t", "USD", 2025, "cash issuance + account + performance review; auditor extra", "gs", "D")
    add("American Carbon Registry", s, f"{(0.30*t + 1500)/t:.3f}", "per t", "USD", 2026, "activation + account; auditor, transfer and retirement 0.02 extra", "acr", "D")
    add("Climate Action Reserve", s, f"{(0.20*t + 500)/t:.3f}", "per t", "USD", 2026, "issuance + account; snippet only", "car", "U")
    eur = puro(t) + 1400 / t
    add("Puro.earth", s, f"{eur:.3f}", "per t", "EUR", 2026, "tier fee + annual fee; auditor, premiums and 0.25 retirement extra; tier rate on all tonnes assumed", "puro", "D")
    add("Puro.earth", s, f"{eur*USD_PER_EUR:.2f}", "per t", "USD", 2025, "same, converted", "puro", "D")
    add("Isometric", s, f"{iso[t]:.2f}", "per t", "USD", 2026, "certification fee including verification body; removal schedules except biosphere", "isometric", "S")

# Offsets-era and Australian figures seen only in snippets
add("CDM very large projects", "very large", "0.1", "per tCO2e", "EUR", 2003, "all transaction costs, not verification alone", "cdm_snip", "U")
add("Australia ERF land projects", "per audit", "9000-13250", "per audit", "AUD", 2017, "audit fee estimate", "meta_snip", "U")

with open(os.path.join(HERE, "verification.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("programme,scale,cost,unit,currency,year,what_is_included,source_key,tag".split(","))
    w.writerows(rows)

D = "2026-12-31"
SRC = [
 ("swd2026", "https://climate.ec.europa.eu/document/download/99598752-a214-4e89-bddd-6aeb10a96d0d_en?filename=swd_2026_616_part_5_en.pdf", "SWD(2026) 616 part 5: pp.46-47; appendix section 8.4 pp.168-176", "opened"),
 ("uk_cost", "https://assets.publishing.service.gov.uk/media/5ccb1d40e5274a34eb6b991f/Cost_of_Compliance_Report.pdf", "key findings; Tables 2, 5, 6; Figure 6", "opened"),
 ("fr2010", "https://www.govinfo.gov/content/pkg/FR-2010-12-01/pdf/2010-29934.pdf", "p.75073 Tables 4 and 5", "opened"),
 ("rr_rtc", "https://www.epa.gov/sites/default/files/2015-07/documents/subpart-rr-uu_rtc.pdf", "response 10.1-d", "opened"),
 ("carb2007", "https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2007/ghg2007/isor.pdf", "economic impacts, p.64", "opened"),
 ("carb2018", "https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2018/ghg2018/isor.pdf", "economic impacts section", "opened"),
 ("ieaghg", "https://publications.ieaghg.org/technicalreports/2020-01%20Monitoring%20and%20Modelling%20of%20CO2%20Storage.pdf", "key messages; project sheets pp.43-45", "opened"),
 ("verra", "https://verra.org/wp-content/uploads/2026/09/Verra-Program-Fee-Schedule-v1.2.pdf", "sections 2.1-2.3", "opened"),
 ("gs", "https://globalgoals.goldstandard.org/fees/", "Fee Schedule v3.1", "opened"),
 ("acr", "https://acrcarbon.org/wp-content/uploads/2026/04/ACR-Fee-Schedule-April-2026.pdf", "effective 1 June 2026", "opened"),
 ("car", "https://climateactionreserve.org/how/program/program-fees/", "HTTP 403; figures from search summary only", "could_not_open"),
 ("puro", "https://puro.earth/fees", "tier table, via WebFetch", "opened"),
 ("isometric", "https://isometric.com/pricing", "fee bands in page script; statement that the fee covers VVB costs", "opened"),
 ("canada", "https://www.canada.ca/en/treasury-board-secretariat/news/2026/11/government-of-canada-establishes-national-standing-offers-for-canadian-carbon-dioxide-removal-credits.html", "news release", "opened"),
 ("ms_ab1305", "https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/2026-FY25-California-AB-1305-Regulation.pdf", "project table: registries of delivered credits", "opened"),
 ("doe_prize", "https://www.energy.gov/node/4833574", "redirect not followed; search summary only", "could_not_open"),
 ("euets2016", "https://climate.ec.europa.eu/system/files/2016-11/review_of_eu_ets_en.pdf", "HTTP 429", "could_not_open"),
 ("epa_appg", "https://downloads.regulations.gov/EPA-HQ-OAR-2012-0333-0042/content.pdf", "HTTP 403", "could_not_open"),
 ("meta_snip", "https://www.climatechangeauthority.gov.au/sites/default/files/Meta%20Economics%20Consulting%20Group.pdf", "HTTP 403; search summary only", "could_not_open"),
 ("cdm_snip", "https://core.ac.uk/download/14039727.pdf", "not opened; search summary only, attribution uncertain", "could_not_open"),
]
with open(os.path.join(HERE, "sources.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["key", "url", "what_was_read", "date_opened", "status"])
    w.writerows([(k, u, n, D, s) for k, u, n, s in SRC])
