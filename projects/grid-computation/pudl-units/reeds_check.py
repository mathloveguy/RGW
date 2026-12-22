"""Compare ReEDS plant costs with NREL's 2024 Annual Technology Baseline (ATB), R&D case, 2022-2050.

Usage: python reeds_check.py REEDS_CLONE ATB_2024_PARQUET
The ATB file is ATB/electricity/parquet/2024/v4.0.0/ATBe.parquet in s3://oedi-data-lake.
"""
import sys
import pandas as pd

folder = sys.argv[1] + "/inputs/plant_characteristics/"
a = pd.read_parquet(sys.argv[2])
a = a[(a.core_metric_case == "R&D") & a.core_metric_parameter.isin(["OCC", "Fixed O&M", "Variable O&M", "Heat Rate"])]
a = a.assign(techdetail=a.techdetail.astype(object).fillna(""))
a = a.groupby(["technology", "techdetail", "scenario", "core_metric_parameter", "core_metric_variable"]).value.first()
COLS = {"capcost": "OCC", "Overnight Cap Cost $/kW": "OCC", "fom": "Fixed O&M", "Fixed O&M $/(kW-yr)": "Fixed O&M",
        "vom": "Variable O&M", "heatrate": "Heat Rate"}
F, H1, H2 = "NG 2-on-1 Combined Cycle (F-Frame)", "NG 1-on-1 Combined Cycle (H-Frame)", "NG 2-on-1 Combined Cycle (H-Frame)"
ALL = ("advanced", "moderate", "conservative")
CASES = [("upv", None, "UtilityPV", "Class1", ALL), ("ons-wind", "115hh_170rd", "LandbasedWind", "Class1", ALL),
         ("nuclear", "Nuclear", "Nuclear", "Nuclear - Large", ALL), ("nuclear-smr", "Nuclear-SMR", "Nuclear", "Nuclear - Small", ALL),
         ("csp", "csp2", "CSP", "Class2", ALL), ("biopower", "biopower", "Biopower", "Dedicated", ALL[1:2]),
         ("coal", "Coal-new", "Coal_FE", "Coal-new", ALL[1:2]), ("coal", "Coal-IGCC", "Coal_FE", "Coal-IGCC", ALL[1:2]),
         ("coal-ccs", "coal-CCS_mod", "Coal_FE", "Coal-95%-CCS", ALL),
         ("gas", "Gas-CC", "NaturalGas_FE", F, ALL[1:2]), ("gas", "Gas-CC_H_1x1", "NaturalGas_FE", H1, ALL[1:2]),
         ("gas", "Gas-CC_H_2x1", "NaturalGas_FE", H2, ALL[1:2]),
         ("gas", "Gas-CT", "NaturalGas_FE", "NG Combustion Turbine (F-Frame)", ALL[1:2]),
         ("gas-ccs", "Gas-CC-CCS_mod", "NaturalGas_FE", F + " 95% CCS", ALL),
         ("gas-ccs", "Gas-CC_H_1x1-CCS_mod", "NaturalGas_FE", H1 + " 95% CCS", ALL),
         ("gas-ccs", "Gas-CC_H_2x1-CCS_mod", "NaturalGas_FE", H2 + " 95% CCS", ALL)]
total = 0
for name, tech, technology, detail, scenarios in CASES:
    for s in scenarios:
        d = pd.read_csv(f"{folder}{name}_ATB_2024_{s}.csv")
        if tech:
            d = d[d[next(c for c in d if c in ("i", "type", "Turbine"))] == tech]
        d = d.set_index(next(c for c in d if c in ("t", "Year")))
        note = []
        for col, metric in COLS.items():
            key = (technology, detail, s.capitalize(), metric)
            if col not in d or key not in a.index:
                continue
            b = a.loc[key]
            j = pd.concat([d[col].astype(float), b], axis=1, join="inner").loc[2022:2050]
            gap = ((j.iloc[:, 0] - j.iloc[:, 1]).abs() / j.iloc[:, 1].abs().clip(lower=1e-9)).max()
            total += len(j)
            note.append(f"{metric} {gap:.1e} (n={len(j)})")
        print(f"{name}/{tech or name} {s}: largest relative gap:", "; ".join(note))
for s in ALL:
    d = pd.read_csv(f"{folder}battery_ATB_2024_{s}.csv").set_index("t")
    for metric, c in (("OCC", "capcost"), ("Fixed O&M", "fom")):
        gaps = []
        for h in (2, 4, 6, 8, 10):
            b = a.loc[("Utility-Scale Battery Storage", f"{h}Hr Battery Storage", s.capitalize(), metric)]
            ours = (d[c] + h * d[c + "_energy"]).reindex(b.index).loc[2022:2050].dropna()
            gaps.append((ours / b.loc[ours.index] - 1).abs().max()); total += len(ours)
        print(f"battery {s} {metric}: power + hours x energy, largest relative gap {max(gaps):.1e}")
print("values compared:", total)
