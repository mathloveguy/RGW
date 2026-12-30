#!/usr/bin/env python3
"""Blind rebuild: cost per net tonne CO2 for a microbial soil-weathering product.
Standard library only. Run from this folder: python3 -B replication.py
Writes results.csv, comparison.csv, ledger.csv and checked.csv. The reconciled column was added
after the study was opened; the frozen inputs above it were not changed.
Never writes frozen.csv. Units: 2025 USD, hectare, year.
Tags: S source opened, D derived, A assumed, U unverified."""
import csv

SOIL_T_HA = 1.33 * 3050.0          # S: bulk density 1.33 g/cm3, 0.305 m (Timmermann 2025) -> t soil/ha
CO2_PER_CACO3 = 44.0 / 100.09      # D: one CO2 retained per CaCO3 made from silicate cations

# case order: documented_worst, central, best_defensible
CASES = ["documented_worst", "central", "best_defensible"]
INPUTS = [  # name, worst, central, best, tag, note
    ("gain_tco2_ha", 0.05, 0.30, 1.50, "A", "extra stored CO2 from silicate; see README"),
    ("net_loss_factor", 0.70, 0.85, 0.95, "A", "strong-acid weathering, river and ocean degassing"),
    ("process_tco2_ha", 0.004, 0.003, 0.002, "A", "inoculant, spraying share, sample transport"),
    ("product", 22.0, 15.0, 5.0, "U", "biological seed treatment about 9 USD/acre; inoculant 2-4 USD/acre (search summaries)"),
    ("application", 2.0, 1.0, 0.0, "A", "applied with seed"),
    ("agronomy_sales", 15.0, 6.0, 2.0, "A", "enrolment, support, records"),
    ("points_per_ha", 0.35, 0.15, 0.06, "A", "Gold Standard needs >=4 points per stratum (S); trial used 47 on 847 ha (S) = 0.055"),
    ("timepoints", 2, 2, 2, "S", "Gold Standard 15.3.4"),
    ("lab_per_sample", 40.0, 20.0, 11.0, "S", "NDSU list: CCE 8 + pH 3 (S); more analytes in higher cases (A)"),
    ("collect_per_sample", 40.0, 20.0, 8.0, "A", "composite of 5-20 cores at fixed coordinates"),
    ("modelling_data", 2.0, 1.0, 0.3, "A", "data system"),
    ("programme_fixed_usd_yr", 1.5e6, 1.5e6, 2.0e6, "A", "verification body, staff, overhead, insurance"),
    ("development_capital_usd", 38e6, 38e6, 10e6, "A", "central uses 38 M USD raised by the developer to 2023 (U, search summary)"),
    ("programme_ha", 2.0e4, 2.0e5, 2.0e6, "A", "worst = 50,000 acres enrolled in 2023 (U)"),
    ("farmer_payment", 25.0, 10.0, 0.0, "A", "developer says it pays farmers; no published rate"),
    ("fee_per_t", 0.27, 0.27, 0.27, "S", "Gold Standard: issuance 0.25 + retirement 0.02 per credit"),
]
CHARGE = 0.075  # yearly capital charge
BUFFER = 0.20   # S: Gold Standard buffer share; shown separately, not in the headline


def params(i):
    return {row[0]: row[1 + i] for row in INPUTS}


def per_ha(p):
    lines = {
        "product": p["product"],
        "application": p["application"],
        "agronomy_sales": p["agronomy_sales"],
        "soil_sampling_lab": p["points_per_ha"] * p["timepoints"] * (p["lab_per_sample"] + p["collect_per_sample"]),
        "modelling_data": p["modelling_data"],
        "verification_overhead": p["programme_fixed_usd_yr"] / p["programme_ha"],
        "development_capital": CHARGE * p["development_capital_usd"] / p["programme_ha"],
        "farmer_payment": p["farmer_payment"],
    }
    return lines


def evaluate(p):
    lines = per_ha(p)
    total = sum(lines.values())
    net = p["gain_tco2_ha"] * p["net_loss_factor"] - p["process_tco2_ha"]
    cost = total / net + p["fee_per_t"]
    need_net = total / (5.0 - p["fee_per_t"])
    need_gain = (need_net + p["process_tco2_ha"]) / p["net_loss_factor"]
    return lines, total, net, cost, need_gain


def fmt(x):
    return f"{x:.4g}"


def main():
    rows = [["quantity", "unit"] + CASES]
    res = [evaluate(params(i)) for i in range(3)]
    for name, *vals, tag, note in INPUTS:
        rows.append(["input:" + name, tag] + [fmt(v) for v in vals])
    for k in res[0][0]:
        rows.append(["cost:" + k, "USD/ha/yr"] + [fmt(r[0][k]) for r in res])
    rows.append(["total_cost", "USD/ha/yr"] + [fmt(r[1]) for r in res])
    rows.append(["net_removal", "tCO2/ha/yr"] + [fmt(r[2]) for r in res])
    rows.append(["cost_per_net_t", "USD/t"] + [fmt(r[3]) for r in res])
    rows.append(["cost_per_net_t_after_20pct_buffer", "USD/t"] + [fmt(r[1] / (r[2] * (1 - BUFFER)) + 0.27) for r in res])
    rows.append(["gross_gain_needed_for_5usd", "tCO2/ha/yr"] + [fmt(r[4]) for r in res])
    # claimed and documented effects (D from S values)
    d = [("field_claim_gross", 0.57 - 0.15), ("field_control_own_change", 0.15), ("field_treated_change", 0.57)]
    for n, pct in d:
        rows.append(["evidence:" + n, "tCO2/ha/yr", "", fmt(pct / 100 * SOIL_T_HA * CO2_PER_CACO3), ""])
    se = (0.17 ** 2 + 0.10 ** 2) ** 0.5
    rows.append(["evidence:field_diff_t_statistic_point_level", "-", "", fmt((0.57 - 0.15) / se), ""])
    rows.append(["evidence:mesocosm1_63_days", "tCO2/ha", "", fmt(0.39 * 44 / 12), ""])
    rows.append(["evidence:mesocosm2_63_days_low_high", "tCO2/ha", fmt(0.20e-3 * SOIL_T_HA), "", fmt(0.36e-3 * SOIL_T_HA)])
    # natural silicate weathering, global land mean: 2 t C/km2/yr, 63 percent silicate (U)
    rows.append(["evidence:natural_silicate_flux_global_mean", "tCO2/ha/yr", "", fmt(2 * 0.63 / 100 * 44 / 12), ""])
    rows.append(["supply:feldspar_stock_top30cm_low_high", "t/ha", fmt(SOIL_T_HA * 0.177), "", fmt(SOIL_T_HA * 0.275)])
    rows.append(["scale:programme", "MtCO2/yr"] + [fmt(params(i)["programme_ha"] * res[i][2] / 1e6) for i in range(3)])
    rows.append(["scale:world_600Mha_eligible", "MtCO2/yr"] + [fmt(600e6 * res[i][2] / 1e6) for i in range(3)])
    # one-at-a-time swing at central
    c = params(1)
    for name, *vals, tag, note in INPUTS:
        lo = evaluate({**c, name: vals[0]})[3]
        hi = evaluate({**c, name: vals[2]})[3]
        rows.append(["swing_at_central:" + name, "USD/t", fmt(lo), fmt(res[1][3]), fmt(hi)])
    with open("results.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    return res


# ---- added after the freeze: reconciliation with routes/microbial -------------
ACRE_HA = 0.40469
PAY_FULL = 10 / ACRE_HA + 0.1 * 3 / ACRE_HA   # S: 10 USD treated, 3 USD untreated acre; 10 % control area (A)
PAY_MIN = 3 / ACRE_HA                         # S price, A use: access payment only
PRODUCT = 9.10 / ACRE_HA                      # U here / S in study: biological seed blend
RECON = [{"farmer_payment": PAY_FULL, "product": PRODUCT},
         {"farmer_payment": PAY_FULL, "product": PRODUCT, "gain_tco2_ha": 0.5},
         {"farmer_payment": PAY_MIN}]


def reconciled(i, **extra):
    return evaluate({**params(i), **RECON[i], **extra})


# ---- added by the independent check: neither the frozen nor the reconciled inputs changed ----
SAMPLE_USD = 55.0                             # N: ../../mrv unit prices, core 15 + visit 400/20 + assay 20
COLUMN_GAIN = 0.39 * 44 / 12                  # S: Timmermann 2025, first columns, 63 days counted as a year
CHECK_IN = {1: {"farmer_payment": PAY_FULL, "product": PRODUCT, "gain_tco2_ha": 0.5},
            2: {"farmer_payment": PAY_MIN, "gain_tco2_ha": COLUMN_GAIN}}


def checked(i, sample=SAMPLE_USD, **extra):
    return evaluate({**params(i), **CHECK_IN[i], "lab_per_sample": sample, "collect_per_sample": 0.0, **extra})


def write_checked():
    b, c = checked(2), checked(1)
    area = 3.14159265 * 0.05 ** 2 / 1e4       # ha: Lawrence 2026 column, 10 cm wide, 2.18 kg dry soil (S)
    soil = 2.18e-3 / area                     # t/ha actually in the column
    rows = [["quantity", "value", "unit", "note"],
        ["documented", "no removal shown", "", "no significant soil carbonate change in Yang 2026 or, in bulk, Lawrence 2026"],
        ["central, conditional on gain 0.5", fmt(c[3]), "USD/net t", "gain assumed; 84 kt/yr programme"],
        ["central prices, 2 Mha programme", fmt(checked(1, programme_ha=2e6)[3]), "USD/net t", "about 0.84 Mt/yr"],
        ["best, protocol sampling", fmt(b[3]), "USD/net t", "gain 1.43; 0.06 points/ha, 2 visits, 55 USD/sample"],
        ["best, sampling at 19 USD/sample", fmt(checked(2, 19.0)[3]), "USD/net t", "the rebuild's price"],
        ["best, 10 USD per treated acre", fmt(checked(2, farmer_payment=PAY_FULL)[3]), "USD/net t", "the published payment"],
        ["best, gain 2.47", fmt(checked(2, gain_tco2_ha=2.47)[3]), "USD/net t", "company range, not measured"],
        ["best, after 20% buffer", fmt(b[1] / (b[2] * (1 - BUFFER)) + 0.27), "USD/credit", "Gold Standard buffer"],
        ["best, cost per hectare", fmt(b[1]), "USD/ha/yr", ""],
        ["central, cost per hectare", fmt(c[1]), "USD/ha/yr", ""],
        ["gain needed for 5 USD, central", fmt(c[4]), "tCO2/ha/yr", ""],
        ["gain needed for 5 USD, best", fmt(b[4]), "tCO2/ha/yr", ""],
        ["best sampling, per net t", fmt(per_ha({**params(2), "lab_per_sample": SAMPLE_USD, "collect_per_sample": 0.0})["soil_sampling_lab"] / b[2]), "USD/net t", ""],
        ["column soil mass", fmt(soil), "t/ha", "Lawrence 2026; the 1.14 assumes 4,056"],
        ["column gain by column area, low", fmt(0.20e-3 * soil), "tCO2/ha in 63 days", ""],
        ["column gain by column area, middle", fmt(0.28e-3 * soil), "tCO2/ha in 63 days", "study: 1.14"],
        ["column gain by column area, high", fmt(0.36e-3 * soil), "tCO2/ha in 63 days", ""],
        ["column spore dose over field dose", fmt(3.9e6 / area / (37 * 5.0e10)), "ratio per area", "3.9e6 spores/column; 37 mL/ha at 5e10/mL"],
        ["first columns, weathering difference t", fmt((13.24 - 1.96) / (4.34 ** 2 + 4.31 ** 2) ** 0.5), "-", "if the errors are standard errors; 2.23 needed at 10 df"]]
    with open("checked.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def write_comparison(res):
    rec = [reconciled(i) for i in range(3)]
    at = lambda i, g: reconciled(i, gain_tco2_ha=g)[3]
    items = [  # item, study, frozen, reconciled, better supported
        ("cost documented_worst USD/net t", 197, res[0][3], rec[0][3], "definitions differ: study holds gain at 0.5; neither is a true worst"),
        ("cost central USD/net t", 62, res[1][3], rec[1][3], "gain not established; prices: study better"),
        ("cost best USD/net t", 8.3, res[2][3], rec[2][3], "study: farmer payment sourced"),
        ("gain central tCO2/ha/yr", 1.14, 0.30, 0.50, "neither; study anchor is one seller column preprint"),
        ("gain best tCO2/ha/yr", 2.47, 1.50, 1.50, "neither; judgment"),
        ("cost/ha central at own gain (study: implied)", 62 * 1.14 * 0.85, res[1][1], rec[1][1], "study for product and farmer payment"),
        ("cost/ha best at own gain (study: implied)", 8.3 * 2.47 * 0.95, res[2][1], rec[2][1], "study for farmer payment"),
        ("gain for 5 USD central", 21, res[1][4], rec[1][4], "study"),
        ("gain for 5 USD best", 4.8, res[2][4], rec[2][4], "study"),
        ("central prices at gain 1.14", 62, evaluate({**params(1), "gain_tco2_ha": 1.14})[3], at(1, 1.14), "close"),
        ("best prices at gain 2.47", 8.3, evaluate({**params(2), "gain_tco2_ha": 2.47})[3], at(2, 2.47), "study"),
        ("field difference tCO2/ha", 7.5, 7.49, 7.49, "agree"),
        ("field t, point level", 2.1, 2.13, 2.13, "agree"),
        ("natural silicate flux tCO2/ha/yr", 0.040, 0.046, 0.040, "study: opened source (catalytic note)"),
    ]
    with open("comparison.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["item", "study", "frozen", "reconciled", "differs_from_study_over_25pct", "better_supported"])
        for name, s, fr, rc, why in items:
            w.writerow([name, fmt(s), fmt(fr), fmt(rc), "yes" if abs(fr / s - 1) > 0.25 else "no", why])


def write_ledger(res):
    head = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
            "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,"
            "items_missing,binding_constraint,source_keys,tag").split(",")
    inc = "product; application; agronomy; sampling and lab; data; verification and overhead; development capital; farmer payment; registry fees; life-cycle and acid losses"
    mis = "proof that the effect or the silicate source is real; uncertainty deduction; 20% buffer; yield-loss liability"
    with open("ledger.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        for label, results, ps in (("frozen", res, [params(i) for i in range(3)]),
                                   ("reconciled", [reconciled(i) for i in range(3)], [{**params(i), **RECON[i]} for i in range(3)]),
                                   ("checked", [None, checked(1), checked(2)], [None] + [{**params(i), **CHECK_IN[i]} for i in (1, 2)])):
            for i, r in enumerate(results):
                if r is None:      # documented: no removal shown, so no cost row
                    continue
                nf = ps[i]["net_loss_factor"]
                miss = mis if r[3] > 5 else "PAPER CASE; " + mis
                w.writerow(["replication/microbial", f"{label} {CASES[i]}, gain {ps[i]['gain_tco2_ha']:g} tCO2/ha/yr",
                            "AI desk model; assumed uptake", 2025, fmt(r[3] * r[2] / ps[i]["gain_tco2_ha"]),
                            fmt(r[2] / ps[i]["gain_tco2_ha"]), fmt(r[3]), "", "unproven; A by argument if silicate-sourced; otherwise not removal",
                            fmt(ps[i]["programme_ha"] * r[2] / 1e6), inc, miss, "true net uptake per hectare",
                            "timmermann2025; goldstandard2026; gs_fees; ndsu2023", "A on S"])


if __name__ == "__main__":
    out = main()
    write_comparison(out)
    write_ledger(out)
    write_checked()
    for i, r in enumerate(out):
        print(CASES[i], fmt(r[1]), fmt(r[2]), fmt(r[3]), fmt(r[4]))
