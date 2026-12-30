#!/usr/bin/env python3
"""Experience-curve arithmetic for air CO2 removal. Stdlib only, no network.
Writes curves.csv, rates.csv, ledger.csv, sources.csv next to this file."""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
TARGETS = [100, 50, 20, 5]
LRS = [0.05, 0.10, 0.15, 0.20, 0.25]
Q0_BASE = 1e4          # [A] t CO2; above the 1,186 t DAC delivered by mid-2025
C0_BASE = 516.0        # [S] CDR.fyi disclosed DACCS average price
C0_PLANT = 1282.0      # [S] Sievert 2024, solid sorbent first plant (model)

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def curve(c0, floor, target, lr, q0):
    """C(Q) = F + (C0-F)(Q/Q0)^-b. Returns None if target is not above floor."""
    if target <= floor:
        return None
    if target >= c0:
        return (0.0, q0, 0.0, 0.0)
    b = -math.log2(1 - lr)
    x = ((c0 - floor) / (target - floor)) ** (1 / b)
    q = q0 * x
    total = floor * (q - q0) + (c0 - floor) * q0 * (x ** (1 - b) - 1) / (1 - b)
    invest = total - target * (q - q0)      # spending above the target price
    return (math.log2(x), q, total, invest)

# ---- floors, $ per net t. Capture hardware capital is left out of all: generous.
R, T, Y = 8.314462, 298.15, 420e-6
W_MIN = R * T * math.log(1 / Y) / 0.04401 / 3.6e3   # kWh/t, reversible, to 1 bar
def energy(eff, price):          # price $/kWh
    return W_MIN / eff * price
NET = 0.97                        # ancillary note, floor net factor
W_COMP = R * T * math.log(150) / 0.04401 / 3.6e3    # kWh/t, reversible, 0.1 -> 15 MPa
STORE_2005, STORE_NOW, STORE_NETL, LEVY = 1.0245, 2.05, 6.29, 0.23   # ancillary: IPCC 2005 + monitoring; GCCSI low; NETL best; Verra
COMP_1MT, COMP_10MT = 4.745, 2.777   # ancillary script: bare compressor capital + O&M, power price zero, at 1 and 10 Mt/y
def thermo(price, store=STORE_2005):
    return ((W_MIN + W_COMP) * price + store + LEVY) / NET
FLOORS = {
    # name: (floor $/net t, how built)
    "none": (0.0, "pure power law"),
    "saline_thermo": (thermo(0.02),
        "reversible capture and compression at $0.02/kWh + 2005 storage 1.02 + levy 0.23; unbuildable"),
    "saline_free_power": ((COMP_1MT + STORE_2005 + LEVY) / NET,
        "all energy free; bare compressor capital and O&M at 1 Mt/y; 2005 storage"),
    "saline_free_power_10mt": ((COMP_10MT + STORE_NOW + LEVY) / NET,
        "all energy free; compressor at 10 Mt/y; lowest current storage estimate 2.05"),
    "saline_favourable": ((energy(0.40, 0.02) + 9.14) / NET,
        "40 % second-law efficiency at $0.02/kWh + modelled compressor, lowest storage 9.14"),
    "saline_documented": ((energy(0.20, 0.03) + 14.41) / NET,
        "20 % second-law efficiency at $0.03/kWh + compressor and NETL best site 14.41"),
    "inplace_mrv_target": (0.73 / NET,
        "mineral/in-place with $0.50 MRV (not demonstrated); zero capture energy"),
    "inplace_puro_low": (2.42 / NET,
        "MRV and registry at 1 Mt/y, closed metered reactor, Puro list fee"),
    "inplace_isometric_low": (4.17 / NET,
        "MRV and registry at 1 Mt/y, closed metered reactor, Isometric list fee"),
    "inplace_isometric_high": (5.67 / NET,
        "MRV and registry at 1 Mt/y, tailings surface, Isometric list fee"),
    "tailings_fieldwork": ((4.0 + 3.86) / NET,
        "minerals note minimum field work about 4 (central inputs) + tailings MRV at 1 Mt/y, Puro list fee"),
}

rows = []
def add(case, c0, q0, floor_name, lr, target):
    floor = FLOORS[floor_name][0]
    r = curve(c0, floor, target, lr, q0)
    base = [case, c0, q0, floor_name, round(floor, 2), lr, target]
    if r is None:
        rows.append(base + ["unreachable"] + [""] * 9); return
    n, q, total, inv = r
    rows.append(base + ["reachable", round(n, 1), f"{q:.3g}", f"{total:.3g}", f"{inv:.3g}",
        round(2026 + n), round(2026 + 2 * n), round(2026 + 3 * n),
        f"{q / 40e9:.3g}", f"{q / 310e9:.3g}"])

for floor_name in FLOORS:
    for lr in LRS:
        for t in TARGETS:
            add("base_price", C0_BASE, Q0_BASE, floor_name, lr, t)
            add("first_plant_model", C0_PLANT, Q0_BASE, floor_name, lr, t)
for q0 in [1e3, 1186.0, 1e5, 1e6]:
    for lr in LRS:
        for t in TARGETS:
            add("q0_sensitivity", C0_BASE, q0, "none", lr, t)
write("curves.csv", ["case", "c0_usd_per_t", "q0_t", "floor_case", "floor_usd_per_t",
    "learning_rate", "target_usd_per_t", "status", "doublings", "cumulative_t",
    "total_spend_usd", "spend_above_target_usd", "year_if_double_1y", "year_2y", "year_3y",
    "years_of_40Gt_emissions", "multiple_of_310Gt_AR6_max_DACCS"], rows)

# ---- solar modules, OWID endpoints 1976 -> 2025 (MW, $/W)
pv_lr = 1 - (0.12021687 / 99.59758) ** (1 / math.log2(2378041.5 / 1.08))
pv_n = math.log2(2378041.5 / 1.08)
pv_n100 = math.log2(99540.65 / 0.54)          # 1975 ($132.38/W) -> 2012 ($1.11/W), first year 100x cheaper
pv_lr2010 = 1 - (2.5118067 / 99.59758) ** (1 / math.log2(39849.207 / 1.08))
w2lr = lambda w: 1 - 2 ** -w        # Way et al. experience exponent -> learning rate
rates = [
 ["solar PV modules 1976-2025", f"{pv_lr:.3f}", "own endpoint fit", "owid", "D"],
 ["solar PV electricity (Way)", f"{w2lr(0.319):.3f}", "exponent 0.319", "way", "D"],
 ["solar PV installed cost 2010-2023", "0.334", "p.51", "irena", "S"],
 ["solar PV, literature mean", "0.23", "range 0.10-0.47, Table 1", "rubin", "S"],
 ["onshore wind electricity (Way)", f"{w2lr(0.194):.3f}", "exponent 0.194", "way", "D"],
 ["onshore wind installed 2010-2023", "0.226", "0.086 since 1984, p.51", "irena", "S"],
 ["onshore wind, literature mean", "0.12", "range -0.11-0.32", "rubin", "S"],
 ["Li-ion batteries (Way)", f"{w2lr(0.342):.3f}", "exponent 0.342", "way", "D"],
 ["PEM electrolyzers (Way)", f"{w2lr(0.129):.3f}", "exponent 0.129, s.e. 0.067", "way", "D"],
 ["flue-gas desulfurization", "0.11", "secondary citation of Rubin 2004, which used five data points; one study found a rising but insignificant trend", "iiasa_fgd", "S"],
 ["SCR NOx control", "0.12", "secondary citation of Rubin 2004", "iiasa_fgd", "S"],
 ["pulverized coal plant", "0.083", "range 0.056-0.12", "rubin", "S"],
 ["coal plant with CCS", "", "projected 0.011-0.099, no history", "rubin", "S"],
 ["gas combined cycle with CCS", "", "projected 0.02-0.07, no history", "rubin", "S"],
 ["nuclear", "", "negative to 0.06", "rubin", "S"],
 ["large field-built process systems", "", "heuristic 0.10-0.15, p.912", "young", "S"],
 ["DAC, technology Type 1 / 2 / 3", "", "0.22 / 0.13 / 0.05", "sievert_full", "S"],
 ["DAC capex by design (Young)", "", "0.05-0.19; variable opex 0-0.05", "young", "S"],
 ["DAC whole system, Sievert to 10 Mt/y", "", "0.07 liquid, 0.08 solid, 0.10 CaO; later 0.05-0.07", "sievert_full", "S"],
]
write("rates.csv", ["technology", "learning_rate", "note", "source_key", "tag"], rates)

H = ["route","variant","evidence_class","basis_year","gross_cost_usd_per_t","net_factor",
 "net_cost_usd_per_net_t","lowest_credible_usd_per_net_t","durability_class",
 "scale_mt_per_yr_at_that_cost","items_included","items_missing","binding_constraint",
 "source_keys","tag"]
led = []
for k, (f, how) in FLOORS.items():
    if k == "none": continue
    led.append(["learning", "floor_" + k, "AI calculation: lower bound, not a plant cost", 2025,
        round(f * NET, 2), NET, round(f, 2), round(f, 2), "A", "", how,
        "all capture capital, sorbent, water, land, labor, overhead, decommissioning",
        "energy and storage chain" if k.startswith("saline") else "field work and MRV" if k.startswith("tail") else "MRV",
        "ancillary;young" if k.startswith("saline") else "minerals;mrv" if k.startswith("tail") else "ancillary;mrv", "D"])
write("ledger.csv", H, led)

D = "2026-12-31"
src = [
 ["claims", "../../claims/README.md", "benchmarks and forecasts (repository note)"],
 ["ancillary", "../../ancillary/README.md", "findings and storage-mode table"],
 ["mrv", "../../mrv/README.md", "findings and setting table"],
 ["cycle", "../../cycle/README.md", "headline variants"],
 ["minerals", "../../minerals/README.md", "findings"],
 ["waters", "../../waters/README.md", "findings"],
 ["bio", "../../bio/README.md", "findings"],
 ["sievert_full", "https://www.research-collection.ethz.ch/bitstreams/30b806a3-a7d2-4265-b2ed-d7edeab9911f/download", "full text: Fig.1, results p.984-985, methods p.992-993"],
 ["young", "https://www.osti.gov/pages/servlets/purl/2424630", "full text: results, Table 3, p.911-913"],
 ["rubin", "https://www.cmu.edu/epp/iecm/rubin/PDF%20files/2015/A%20review%20of%20learning%20rates%20for%20electricity%20supply%20technologies.pdf", "Table 1, section 3"],
 ["way", "https://ora.ox.ac.uk/objects/uuid:17256b64-f822-40ef-8770-5d0fa1ddc73e/files/s8k71nj39n", "SI technology sections 6.7-6.13"],
 ["irena", "https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2024/Sep/IRENA_Renewable_power_generation_costs_in_2023.pdf", "p.51"],
 ["owid", "https://ourworldindata.org/grapher/solar-pv-prices-vs-cumulative-capacity.csv", "World rows 1976 and 2025"],
 ["iiasa_fgd", "https://pure.iiasa.ac.at/id/eprint/10749/1/IR-13-008.pdf", "p.11 literature review"],
 ["spm", "https://www.ipcc.ch/report/ar6/wg3/downloads/report/IPCC_AR6_WGIII_SPM.pdf", "B.1.3, C.3.5"],
 ["socdr8", "https://www.stateofcdr.org/asset/SoCDR-2nd-Edition-Chapter-8.pdf", "key findings"],
 ["socdr26", "https://www.stateofcdr.org/asset/The-State-of-CDR-Executive-summary_June-2026.pdf", "key finding 3, CDR gap figure"],
 ["cdrfyi", "https://www.cdr.fyi/", "home page, delivered total and prices by method (page source: DACCS 516.14)"],
 ["cdrfyi_dac", "https://www.cdr.fyi/blog/direct-air-capture-market-snapshot-2025", "primary DAC report, 16 Oct 2025: 1,186 t delivered since 2023 by 6 suppliers; 2.47 Mt contracted"],
 ["heimildin", "https://heimildin.is/grein/24581/", "May 2025 investigation: Climeworks just over 2,400 units in Iceland since 2021"],
 ["carbonherald", "https://carbonherald.com/new-cdr-fyi-report-finds-dac-cdr-is-transitioning-from-early-adoption-to-build-out/", "article of 3 Nov 2025 on CDR.fyi DAC report"],
]
s = [r + [D, "opened"] for r in src]
s += [["malhotra", "https://doi.org/10.1016/j.joule.2020.09.004", "publisher 403; used through sievert_full Fig.1 and young", D, "could_not_open"],
      ["rubin2004", "https://seeds.lbl.gov/wp-content/uploads/sites/29/2018/02/Rubin-Taylor-Yeh-Hounshell-Energy-29-9-10.pdf", "timed out", D, "could_not_open"]]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], s)

# ---- console summary
print("min work kWh/t", round(W_MIN, 1), "| PV module LR", round(pv_lr, 3), "doublings", round(pv_n, 1))
for k, (f, _) in FLOORS.items(): print("floor", k, round(f, 2))
for c0 in (C0_BASE, C0_PLANT):
    print("\nC0", c0, "Q0", Q0_BASE, "no floor: LR target n Q total above-target years(1,2,3)")
    for lr in LRS:
        for t in TARGETS:
            n, q, tot, inv = curve(c0, 0, t, lr, Q0_BASE)
            print(f"{lr:.2f} {t:>3} {n:6.1f} {q:9.3g} {tot:9.3g} {inv:9.3g} {2026+n:.0f} {2026+2*n:.0f} {2026+3*n:.0f}")
for name in FLOORS:
    print("\nfloor", name)
    for lr in LRS:
        out = []
        for t in TARGETS:
            r = curve(C0_BASE, FLOORS[name][0], t, lr, Q0_BASE)
            out.append("never" if r is None else f"{r[1]:.3g}t/${r[3]:.3g}")
        print(lr, out)
print("\nLR needed for $5 (no floor) by cumulative Q")
for Q in (1e8, 1e9, 1e10, 310e9):
    for c0 in (C0_BASE, C0_PLANT):
        print(f"{Q:.0e} {c0} {1-(5/c0)**(1/math.log2(Q/Q0_BASE)):.3f}")
print("q0 sens $5: ", [(q0, lr, f"{curve(C0_BASE,0,5,lr,q0)[1]:.3g}") for q0 in (1e3,1e6) for lr in (0.1,0.2)])
print("methods: price, doublings to $5 at 10/15/20 %, Q from 1.9 Mt")
for m, p in [("biomass storage",61),("biochar",136),("BECCS",220),("weathering",352),("alkalinity",395),("DAC",516),("ocean removal",1331)]:
    print(m, p, [(round(curve(p,0,5,l,1.9e6)[0],1), f"{curve(p,0,5,l,1.9e6)[1]:.2g}") for l in (0.1,0.15,0.2)])
print("other starting points: C0, doublings to $5 and Q from 10,000 t, at 10/15/20 %")
for m, p in [("mineralization price",392),("Keith high",232),("Keith low, no storage",94),("Sievert liquid",670),("tailings model",19),("slag model",10)]:
    print(m, p, [(round(curve(p,0,5,l,1e4)[0],1), f"{curve(p,0,5,l,1e4)[1]:.2g}") for l in (0.1,0.15,0.2)])
print("PV 100-fold: 1975-2012,", round(132.3757 / 1.1107162), "x,", round(pv_n100, 1), "doublings,", round(37 / pv_n100, 2), "y each; LR 1976-2010", round(pv_lr2010, 3))
print("DAC at 20 % and PV pace:", round(2026 + curve(C0_BASE, 0, 5, 0.2, Q0_BASE)[0] * 37 / pv_n100))
print("thermo floor passes $5 below $/kWh", round((5 * NET - STORE_2005 - LEVY) / (W_MIN + W_COMP), 4), "| with storage 2.05:", round((5 * NET - STORE_NOW - LEVY) / (W_MIN + W_COMP), 4))
print("free power, 10 Mt/y, 2005 storage:", round((COMP_10MT + STORE_2005 + LEVY) / NET, 2), "| NETL best site + levy only:", round((STORE_NETL + LEVY) / NET, 2))
print("free power, 10 Mt/y, storage 2.05, capital charge 5 %:", round((COMP_10MT * (0.05 + 0.04) / (0.075 + 0.04) + STORE_NOW + LEVY) / NET, 2))
print("DAC CO2 captured, rough sum t:", 2400 + 675 + 2000)
