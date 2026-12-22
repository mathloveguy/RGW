"""Two errors in residential PV in NREL's 2025 ATB: swapped fixed O&M, and financing after the tax credit ends.

    python3 atb_check.py DIR     (needs pandas, numpy and pyarrow; downloads two 9 MB files to DIR)
"""
import pathlib, sys, urllib.request
import numpy as np
import pandas as pd

BASE = "https://oedi-data-lake.s3.amazonaws.com/ATB/electricity/parquet/2025"
KEY = ["core_metric_case", "crpyears", "techdetail", "core_metric_variable"]
OTHER = {"Moderate": "Conservative", "Conservative": "Moderate"}


def load(version):
    path = pathlib.Path(sys.argv[1]) / f"ATBe-2025-{version}.parquet"
    if not path.exists():
        urllib.request.urlretrieve(f"{BASE}/{version}/ATBe.parquet", path)
    return pd.read_parquet(path)


def table(data, technology):
    rows = data[(data.technology == technology) & (data.core_metric_variable >= 2025) & (data.scenario != "*")]
    return rows.pivot_table(index=KEY + ["scenario"], columns="core_metric_parameter", values="value", aggfunc="first").dropna(subset=["OCC", "Fixed O&M"])


for version in ("v1.0.0", "v2.0.0"):
    data = load(version)
    print(f"\n2025 edition, {version}: largest gap between fixed O&M in the Exp cases and the line through the R&D case")
    for technology in ("ResPV", "CommPV", "UtilityPV"):
        t = table(data, technology)
        kept, swapped = [], []
        for case in ("Exp", "Exp + TC"):
            for key, group in t.loc[case].groupby(level=KEY[1:]):
                rd = t.loc["R&D"].loc[key]
                line = np.polyfit(rd.OCC, rd["Fixed O&M"], 1)
                exp = group.droplevel(KEY[1:])
                for scenario, other in OTHER.items():
                    expected = np.polyval(line, exp.OCC[scenario])
                    kept.append(abs(expected / exp["Fixed O&M"][scenario] - 1))
                    swapped.append(abs(expected / exp["Fixed O&M"][other] - 1))
        print(f"   {technology:10s} as published {max(kept):8.2%}   with the two scenarios exchanged {max(swapped):8.2%}   ({len(kept):,} values)")

t = table(data, "ResPV").reset_index()
fix = t[KEY + ["scenario", "Fixed O&M"]].replace({"scenario": OTHER})
t = t.merge(fix, on=KEY + ["scenario"], suffixes=("", " fixed"))
t["LCOE fixed"] = t.LCOE + (t["Fixed O&M fixed"] - t["Fixed O&M"]) * 1000 / (t.CF * 8760)
t["LCOE error, %"] = (t.LCOE / t["LCOE fixed"] - 1) * 100
t = t[t.core_metric_case.eq("Exp") & t.scenario.isin(OTHER) & t.core_metric_variable.isin([2030, 2050])]
print("\nResidential PV, Exp case, 20-year recovery, resource class 5")
print(t[t.crpyears.eq(20) & t.techdetail.eq("Class5")][["scenario", "core_metric_variable", "OCC", "Fixed O&M", "Fixed O&M fixed", "LCOE", "LCOE fixed", "LCOE error, %"]].round(2).to_string(index=False))
print("\nRange of the LCOE error over all classes and recovery periods, %")
print(t.groupby(["scenario", "core_metric_variable"])["LCOE error, %"].agg(["min", "max"]).round(1).to_string())

data = load("v2.0.0")
pv = data[data.technology.isin(["ResPV", "CommPV"]) & data.core_metric_case.isin(["R&D", "R&D + TC"]) & (data.crpyears == 30)]
rates = pv[pv.core_metric_parameter.isin(["FCR", "Debt Fraction"])].groupby(["core_metric_parameter", "core_metric_case", "technology", "core_metric_variable"]).value.first().unstack([0, 1, 2])
years = [2024, 2025, 2026, 2029, 2030, 2033, 2034, 2035, 2036, 2040]
print("\nDebt share and fixed charge rate, 30-year recovery")
print(rates.loc[years].round(4).T.to_string())
wide = table(data, "ResPV").LCOE.unstack("core_metric_case")
gap = (wide["R&D + TC"] / wide["R&D"] - 1) * 100
print("\nResidential PV LCOE with tax credits compared with none, %")
print(gap.groupby("core_metric_variable").agg(["min", "max"]).loc[years[1:]].round(1).T.to_string())
res, com = table(data, "ResPV").loc["R&D + TC"], table(data, "CommPV").loc["R&D + TC"]
rate = com.FCR.groupby(["crpyears", "core_metric_variable"]).first().rename("commercial")
res = res.join(rate, on=["crpyears", "core_metric_variable"])
fixed = res.LCOE + (res.commercial - res.FCR) * res.CAPEX * 1000 / (res.CF * 8760)
print("\nResidential LCOE compared with the same case under commercial financing, %")
print(((res.LCOE / fixed - 1) * 100).groupby("core_metric_variable").agg(["min", "max"]).loc[2030:2036].round(1).T.to_string())

a, b = (load(v) for v in ("v1.0.0", "v2.0.0"))
pick = lambda d: d[(d.technology == "Nuclear") & (d.techdetail == "Nuclear - Large") & (d.core_metric_case == "R&D") & (d.core_metric_parameter == "CAPEX") & (d.core_metric_variable == 2030) & (d.crpyears == 60)].set_index("scenario").value.round(0)
print("\nLarge nuclear CAPEX in 2030, R&D case, $/kW")
print(pd.DataFrame({"v1.0.0": pick(a), "v2.0.0": pick(b)}).to_string())
