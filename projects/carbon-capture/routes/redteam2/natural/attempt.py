#!/usr/bin/env python3
"""Cost of two natural-system nudges. Writes results.csv, ledger.csv, sources.csv.
Tags: [S] read in an opened source, [D] derived here, [A] assumed, [U] search summary only."""
import csv

R = 0.075
CPI_2022 = 1.10   # [A] 2022 int$ to 2025 US$
TODAY = "2026-12-31"


def annuity(n):
    return (1 - (1 + R) ** -n) / R


def levelized(capex, yearly, gain, survival, delay, life, fee):
    """Cost per net tonne: PV of cost / PV of tonnes; no uptake for `delay` years."""
    pv_cost = capex + yearly * annuity(life)
    pv_t = gain * survival * (annuity(life) - annuity(delay))
    return pv_cost / pv_t + fee


# Mangroves. Alkalinity uptake read from Fig. 4 of the 2023 model paper [S, +-0.3 reading], less bare flat (0.1).
CH4 = 2.53 * 44.01 / 12.011 / 13.776  # t CO2e/ha/yr, GWP100: 2.53 Tg C-eq/yr over 13.776 Mha, field compilation [S]
BARE = 0.1
STRICT_MID, STRICT_HIGH, STRICT_LOW = 2.3, 3.8, 0.9
# Carbonate dissolution adds 2 alkalinity but brings 1 mineral carbon with it, so air uptake is (2e - 1) per mole, not 2e.
TA_NO, TA_YES = 6.8, 36.2       # mol/m2/yr, Fig. 4 left panel [S, read by eye]
EFF = STRICT_MID / (TA_NO * 0.4401)   # implied uptake per mole of alkalinity
CARB = STRICT_MID + (TA_YES - TA_NO) / 2 * (2 * EFF - 1) * 0.4401   # t CO2/ha/yr [D]; the figure shows 12
# name: capex, upkeep, mrv ($/ha, /ha/yr), gain, survival, delay, fee $/t, area ha, class, label
MANGROVE = [
    ("mangrove central, strict, net of methane", 4800 * CPI_2022, 100, 40, STRICT_MID - BARE - CH4, 0.51, 5, 3, 478000, "unproven", "AI calculation on a model"),
    ("mangrove best defensible, strict, net of methane", 500 * CPI_2022, 25, 15, STRICT_HIGH - BARE - CH4, 0.8, 3, 3, 98000, "unproven", "AI calculation on a model"),
    ("mangrove best, carbonate dissolution counted correctly, net of methane", 500 * CPI_2022, 25, 15, CARB - BARE - CH4, 0.8, 3, 3, 98000, "unproven", "AI calculation on a model"),
    ("mangrove paper case, strict: $100/ha tranche, no upkeep, no land cost", 100 * CPI_2022, 0, 15, STRICT_HIGH - BARE - CH4, 0.8, 3, 3, 53900, "unproven", "AI calculation; PAPER CASE"),
    ("mangrove paper case, carbonate counted: $100/ha, no methane, no losses, no delay", 100, 0, 10, CARB, 1.0, 0, 3, 53900, "unproven", "AI calculation; PAPER CASE"),
]
M_LIFE = 30

# Oxalate-carbonate trees: per hectare the carbonate cannot exceed the yearly supply of calcium [S, thesis section 5.4.2].
CA_ROCK, CA_DUST, CA_RAIN = 1.43, 3.5, 5.4   # kg Ca/ha/yr, top of each range (rock 0.03-1.43; rain 4.8-5.4)
TREE_CO2 = 5.763 * 44.01 / 12.011            # kg CO2 per tree per year: 979.71 kg C over 170 years [S]
TREE_CA = 5.763 * 40.08 / 12.011             # kg Ca that tree locks up per year [D]
O_LIFE = 80
def ca_limit(kg_ca, captured):
    return kg_ca * captured * 44.01 / 40.08 / 1000   # t CO2/ha/yr
# name: t/ha/yr, capex, upkeep+mrv per ha/yr, delay (yr), share of carbonate kept, fee, class
OXALATE = [
    ("iroko worst: rock calcium only", ca_limit(CA_ROCK, 0.5), 3000, 80, 40, 0.5, 3, "unproven"),
    ("iroko central: half of all calcium supply", ca_limit(CA_ROCK + CA_DUST + CA_RAIN, 0.5), 2000, 80, 20, 0.8, 3, "unproven"),
    ("iroko best: all calcium supply captured", ca_limit(CA_ROCK + CA_DUST + CA_RAIN, 1.0), 1000, 30, 10, 1.0, 3, "unproven"),
]
O_AREA = 1.0e6  # ha, [A] illustrative programme

results, ledger = [], []


def add(variant, cost, mt, capex, gain, cls, label, missing, constraint, keys, items):
    if cost <= 5 and "PAPER CASE" not in missing:
        missing = "PAPER CASE; " + missing
    results.append([variant, round(cost, 1), round(mt, 3), capex, round(gain, 3), cls])
    ledger.append(["redteam2/natural", variant, label, "2025", round(cost, 1), 1.0, round(cost, 1), "",
                   cls, round(mt, 3), items, missing, constraint, keys, "D on S, U and A"])


for name, capex, upkeep, mrv, gain, surv, delay, fee, area, cls, label in MANGROVE:
    cost = levelized(capex, upkeep + mrv, gain, surv, delay, M_LIFE, fee)
    missing = "mud disturbance over 1,000 years; emissions from planting and earthworks; no field measurement of restored minus unrestored alkalinity; pyrite reoxidation; no crediting method found"
    if "PAPER" in label:
        missing = "PAPER CASE; upkeep; land or lost income; " + ("losses; methane; start-up delay; " if gain == CARB else "") + missing
    add(name, cost, area * gain * surv / 1e6, round(capex), gain, cls, label, missing,
        "uptake modeled not measured; restoration cost per hectare", "ns2023;reith2023;goto;methane;survival",
        "planting or hydrological repair; upkeep; assumed monitoring; registry fee")

for name, per_year, capex, yearly, delay, kept, fee, cls in OXALATE:
    cost = levelized(capex, yearly, per_year, kept, delay, O_LIFE, fee)
    add(name, cost, O_AREA * per_year * kept / 1e6, capex, per_year, cls, "AI calculation on one field account",
        "land; planting emissions; baseline export of the same calcium as dissolved bicarbonate; dissolution in acid soil; methane from termites",
        "calcium supply per hectare", "thesis;cail2011",
        "planting; upkeep; assumed monitoring; registry fee")

results.insert(0, ["mangrove worst: low end of model, model methane: no net removal", "", 0, "", round(STRICT_LOW - BARE - 1.2, 3), "unproven"])
ledger.insert(0, ["redteam2/natural", "mangrove worst", "AI calculation on a model", "2025", "", "", "", "", "unproven", 0,
                  "gain only", "no finite cost: methane exceeds the alkalinity uptake", "net uptake is not positive", "ns2023", "D on S"])
results.append(["mangrove: carbonate-counted uptake corrected for mineral carbon (figure shows 12)", round(CARB, 2), "", "", "", ""])
results.append(["mangrove: measured mean methane, t CO2e/ha/yr", round(CH4, 2), "", "", "", ""])
results.append(["iroko: kg CO2 per tree per year at the measured tree", round(TREE_CO2, 1), "", "", "", ""])
results.append(["iroko: hectares of full calcium supply one such tree needs", round(TREE_CA / (CA_ROCK + CA_DUST + CA_RAIN), 2), "", "", "", ""])

# What $5 allows, and the irrigation water bound.
pv_t = (STRICT_HIGH - BARE - CH4) * 0.8 * (annuity(M_LIFE) - annuity(3))  # best case, discounted tonnes per ha
for t in (5, 10, 20):
    allow = (t - 3) * pv_t
    results.append([f"mangrove: present value of all costs per ha allowed at ${t}, $3 fee, best strict gain", round(allow), "", "", "", ""])
HCO3 = 0.010  # [A] mol/L extra bicarbonate in drainage, all counted (generous)
kg_per_m3 = HCO3 * 1000 * 44.01 / 1000
m3_per_t = 1000 / kg_per_m3
results.append(["irrigation leaching: m3 of extra water per t CO2", round(m3_per_t), "", "", "", ""])
results.append(["irrigation leaching: water price that uses up $5 ($/m3)", round(5 / m3_per_t, 4), "", "", "", ""])

SOURCES = [
    ["ns2023", "https://www.nature.com/articles/s41893-023-01128-2", "PDF text; Fig. 4 read by eye from a rendered page; restoration cost paragraph", TODAY, "opened"],
    ["reith2023", "https://www.nature.com/articles/s41467-023-44037-w", "PDF text: abstract, Fig. 4, implications", TODAY, "opened"],
    ["cail2011", "https://bg.copernicus.org/articles/8/1755/2011/bg-8-1755-2011.pdf", "PDF text: abstract, calcium source, discussion", TODAY, "opened"],
    ["thesis", "https://libra.unine.ch/bitstreams/de9c4f2e-864c-4c38-8efa-a0734d049b22/download", "PDF text of the 2005 doctoral thesis: abstract, sections 5.4.1-5.4.4 (carbonate mass, calcium supply, tree age, trees per ha)", TODAY, "opened"],
    ["cail2004", "https://doc.rero.ch/record/313033/files/114_2004_Article_512.pdf", "server error 503; replaced by the thesis", TODAY, "could_not_open"],
    ["mongabay", "https://news.mongabay.com/short-article/how-much-does-it-cost-to-restore-a-mangrove-forest/", "median $8,143/ha, range from $9 (news account of Goto 2025); 403 to the checker", TODAY, "opened by first session only"],
    ["goto", "https://zenodo.org/records/15786388", "data files: project database (256 projects), areacurve.csv (modeled area by cost, with and without opportunity cost), READ_ME; paper itself not opened", TODAY, "opened (data only)"],
    ["methane", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6007160/", "full text: mean flux and GWP100 global total; doi 10.1126/sciadv.aao4985", TODAY, "opened"],
    ["survival", "https://conservationevidencejournal.com/individual-study/6979", "summary of Bayraktarov 2016: 51% mean survival, 0-95%+ range; original not opened", TODAY, "opened (secondary summary)"],
    ["marsh2026", "https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5782/egusphere-2026-5782.pdf", "abstract: marsh alkalinity export 3.9 +- 1.4 mmol/m2/day; preprint", TODAY, "opened"],
    ["pyrite", "https://ui.adsabs.harvard.edu/abs/2021GBioC..3506785R", "pyrite-linked alkalinity about 3 mol/m2/yr, search summary", TODAY, "search_summary_only"],
    ["li2015", "https://agupubs.onlinelibrary.wiley.com/doi/10.1002/2015GL064222", "403; only the Crossref abstract and press accounts seen", TODAY, "could_not_open"],
    ["schlesinger", "https://deepblue.lib.umich.edu/bitstream/2027.42/95356/1/gbc1382.pdf", "irrigation carbonate releases CO2; secondhand figures in a search summary", TODAY, "search_summary_only"],
]


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


write("results.csv", ["case", "value_usd_per_net_t_or_stated_unit", "mt_co2_per_yr", "capex_usd_per_ha", "gain_t_co2_per_ha_yr", "class"], results)
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), ledger)
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], SOURCES)
for row in results:
    print(row)
