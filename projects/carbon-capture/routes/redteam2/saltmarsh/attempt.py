#!/usr/bin/env python3
"""Cost of reopening diked or drained salt marsh to the tide, per net tonne of CO2 removed from air.
Tags: [S] read in an opened source, [D] derived here, [A] assumed."""
import csv

R, LIFE, FEE = 0.075, 30, 3          # capital charge; years; registry fee $/t [A]
GBP2010 = 1.95                       # [A] 2010 pounds to 2025 US$: UK inflation x1.5, $1.30 per pound
USD2020 = 1.24                       # [A] 2020 to 2025 US$
UPTAKE = 0.8                         # mol CO2 taken from air per mol alkalinity: 0.75-0.85 [S, ns2023]
AREA = 380000                        # ha behind tidal restrictions, US Atlantic coast [S, kroeger2017: "~3,800 km2", 39% extrapolation]


def annuity(n):
    return (1 - (1 + R) ** -n) / R


def alk(mmol):
    """Alkalinity export in mmol/m2/day to t CO2/ha/yr."""
    return mmol * 365 / 1000 * UPTAKE * 44.01 * 1e4 / 1e6


ORG = (197 - 96) * 44.01 / 12.011 * 1e4 / 1e6   # t CO2/ha/yr, restored minus impaired soil carbon burial [S, eagle2022]
HERRING = 70e6 / (900 * 0.4047)                 # $/ha [S, fws]: about $70 million, nearly 900 acres

# Strict cases count only the sulfide-backed share of a measured export. None was measured for marsh, so the
# mangrove model without carbonate dissolution over the measured mangrove export (10.4 t) is borrowed [A].
S_MID, S_HIGH = 2.3 / 10.4, 3.8 / 10.4

# name, capex $/ha, upkeep, monitoring $/ha/yr, gain t/ha/yr, working share, lag yr, building emissions t/ha, class, missing
CASES = [
    ("worst", HERRING, 116, 1000, alk(3.9) * S_MID, 0.5, 10, 11.0, "unproven", ""),
    ("central", 24000 * GBP2010, 116, 200, alk(25) * 0.5 * S_MID, 0.8, 5, 5.9, "unproven", ""),
    ("best defensible", 6640 * USD2020, 50, 25, alk(25 + 11) * S_HIGH, 0.9, 3, 2.0, "unproven", ""),
    ("favorable, all export counted (carbonate dissolution included)", 6640 * USD2020, 50, 25, alk(25 + 11), 0.9, 3, 2.0, "unproven", "not strict: export not backed by sulfide counted; "),
    ("best, soil organic carbon also counted", 6640 * USD2020, 50, 25, alk(25 + 11) * S_HIGH + ORG, 0.9, 3, 2.0, "C", "organic carbon not shown to last; part may be old carbon washed in; "),
    ("PAPER CASE: cheapest scheme, all export, no upkeep, monitoring, lag or losses", 1500 * GBP2010, 0, 0, alk(25 + 11), 1.0, 0, 0.0, "unproven", "PAPER CASE; upkeep; monitoring; land; lag; building emissions; "),
]
MISSING = "alkalinity exported by the diked marsh; share backed by buried sulfide; flood defense for neighbors; permitting delay"

results, ledger = [], []
for name, capex, upkeep, mrv, gain, works, lag, build, cls, extra in CASES:
    gross = gain * works * (annuity(LIFE) - annuity(lag))
    life_t = gain * works * (LIFE - lag)          # undiscounted tonnes over the project
    nf = 1 - build / life_t                       # building emissions as a share of them
    net = gross * nf
    base = [name, round(capex), round(gain, 2)]
    if net <= 0:
        results.append(base + [round(gross, 1), round(net, 1), "no net removal", 0, cls])
        ledger.append(["redteam2/saltmarsh", name, "AI calculation on field exports", "2025", "", "", "", "", cls, 0,
                       "tide gate, culvert or dike work; upkeep; monitoring", "no finite cost: building emissions exceed 30 years of uptake; " + MISSING,
                       "gain over the diked state unmeasured", "reith2023;marsh2026;fws;steart", "D on S and A"])
        continue
    pv = capex + (upkeep + mrv) * annuity(LIFE)
    cost = pv / net + FEE
    mt = AREA * life_t * nf / LIFE / 1e6
    if cost <= 5 and "PAPER CASE" not in extra:
        extra = "PAPER CASE; " + extra
    results.append(base + [round(gross, 1), round(net, 1), round(cost), round(mt, 2), cls])
    ledger.append(["redteam2/saltmarsh", name, "AI calculation on field exports", "2025", round(pv / gross + FEE), round(nf, 2), round(cost), "", cls,
                   round(mt, 2), "tide gate, culvert or dike work; upkeep; monitoring; registry fee; building emissions", extra + MISSING,
                   "cost per hectare against a small gain", "reith2023;ns2023;eagle2022;ea_realign;ea_habitat;review2022;steart;kroeger2017", "D on S and A"])

b = CASES[2]
pv_net = b[4] * b[5] * (annuity(LIFE) - annuity(b[6])) * (1 - b[7] / (b[4] * b[5] * (LIFE - b[6])))
extra_rows = [[f"present value of all costs per ha allowed at ${t}, best gain", round((t - FEE) * pv_net)] for t in (5, 10, 20)]
extra_rows += [
    ["present value of best-case upkeep and monitoring, $/ha", round((b[2] + b[3]) * annuity(LIFE))],
    ["soil organic carbon gain, t CO2/ha/yr", round(ORG, 2)],
    ["all measured marsh export as CO2, t/ha/yr (median)", round(alk(25), 2)],
    ["signal: alkalinity rise in ebb water, micromol/L, 25 mmol/m2/day over 1 m3/m2/day of tide", 25],
    ["signal as share of seawater alkalinity (2,350), percent", round(25 / 2350 * 100, 1)],
]


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


D = "2026-12-31"
SOURCES = [
    ["reith2023", "https://www.nature.com/articles/s41467-023-44037-w", "PDF text: marsh alkalinity export 25 +- 11 mmol/m2/day (median, 6 sites, -2 to 69)", D, "opened"],
    ["marsh2026", "https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5782/egusphere-2026-5782.pdf", "PDF text: 3.9 +- 1.4 mmol/m2/day; vegetated and bare core fluxes; preprint, no request against citing found", D, "opened"],
    ["ns2023", "https://www.nature.com/articles/s41893-023-01128-2", "supplement text: air uptake 0.75-0.85 per unit of alkalinity", D, "opened"],
    ["eagle2022", "https://par.nsf.gov/servlets/purl/10360796", "abstract of the full PDF: burial 96 -> 197 g C/m2/yr at restored sites", D, "opened"],
    ["portnoy1997", "https://seagrant.whoi.edu/wp-content/uploads/2015/01/WHOI-R-97-003-Portnoy-J.W.-Biogeochemica.pdf", "scanned text: abstract and introduction", D, "opened"],
    ["kroeger2017", "https://www.nature.com/articles/s41598-017-12138-4", "PDF text: Tables 1 and 2, methods on area", D, "opened"],
    ["ea_realign", "https://assets.publishing.service.gov.uk/media/6034ee49d3bf7f265dbbe305/Cost_estimation_for_managed_realignment.pdf", "PDF text: Tables 1.5-1.7", D, "opened"],
    ["ea_habitat", "https://assets.publishing.service.gov.uk/media/6034ef5ee90e0766033f2ea7/Cost_estimation_for_habitat_creation.pdf", "PDF text: saltmarsh creation and management costs", D, "opened"],
    ["review2022", "https://www.frontiersin.org/articles/10.3389/fevo.2022.865516/pdf", "PDF text: Tables 3 and 4", D, "opened"],
    ["steart", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9710768/", "full text searched for site area and construction emissions; doi 10.1371/journal.pone.0259033", D, "opened"],
    ["fws", "https://www.fws.gov/story/partners-break-ground-largest-salt-marsh-restoration-east-coast", "page read through a fetch tool: about $70 million, nearly 900-acre estuary", D, "opened"],
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], SOURCES)
H = ["case", "capex_usd_per_ha", "gain_t_co2_per_ha_yr", "discounted_gross_t_per_ha", "discounted_net_t_per_ha", "usd_per_net_t", "mt_co2_per_yr", "class"]
write("results.csv", H, results + [r + [""] * 6 for r in extra_rows])
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), ledger)
for r in results + extra_rows:
    print(r)
