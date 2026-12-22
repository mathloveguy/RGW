"""What US utilities paid for the wind and solar plants they own, from 2025 FERC Form 1 filings.

Usage: python renewable_costs.py PUDL_TABLE_DIR ATB_2025_PARQUET [OUTPUT_CSV]
PUDL_TABLE_DIR holds out_ferc1__yearly_steam_plants_sched402.parquet and out_ferc1__yearly_small_plants_sched410.parquet.
The ATB file is ATB/electricity/parquet/2025/v2.0.0/ATBe.parquet in s3://oedi-data-lake.
"""
import pathlib
import re
import sys
import pandas as pd

here = pathlib.Path(__file__).resolve().parent
tables, atb = pathlib.Path(sys.argv[1]), pd.read_parquet(sys.argv[2])
# US GDP price index, 2017 = 100 (FRED A191RD3A086NBEA, as published in gschivley/PowerGenome-data).
INDEX = {2020: 105.647, 2021: 111.468, 2022: 119.576, 2023: 123.448, 2024: 126.116, 2025: 128.979}

p = pd.read_csv(here.parent / "grid-computation/pudl-units/ferc_renewables_2025.csv")
p = p[p.plant_type.isin(["photovoltaic", "wind"]) & (p.capex_total > 0) & (p.capacity_mw > 0)].copy()
p["year"] = pd.to_numeric(p.construction_year, errors="coerce")
p["cost_per_kw"] = p.capex_total / p.capacity_mw / 1000
p["om_per_kw"] = p.opex_production_total / p.capacity_mw / 1000
p["capacity_factor"] = p.net_generation_mwh / p.capacity_mw / 8760
new = p[p.year.between(2020, 2025)]


def summary(d):
    g = d.groupby("year").agg(plants=("cost_per_kw", "size"), mw=("capacity_mw", "sum"), total=("capex_total", "sum"),
                              low=("cost_per_kw", lambda x: x.quantile(.25)), median=("cost_per_kw", "median"),
                              high=("cost_per_kw", lambda x: x.quantile(.75)))
    g["average"] = g.total / g.mw / 1000
    g["average_2025_dollars"] = g.average * INDEX[2025] / pd.Series(INDEX)
    return g.drop(columns="total").round(0).astype(int)


fpl = new.utility_name_ferc1.str.contains("Florida Power & Light")
for kind in ("photovoltaic", "wind"):
    print(f"\n{kind}, $/kW by year built (nominal)\n{summary(new[new.plant_type == kind]).to_string()}")
print(f"\nphotovoltaic without Florida Power & Light\n{summary(new[(new.plant_type == 'photovoltaic') & ~fpl]).to_string()}")

print("\nNREL 2025 ATB total capital cost, Moderate, converted to dollars of the year built")
a = atb[(atb.core_metric_case == "R&D") & (atb.scenario == "Moderate") & (atb.core_metric_parameter == "CAPEX")]
for tech, kind in (("UtilityPV", "photovoltaic"), ("LandbasedWind", "wind")):
    v = a[a.technology == tech].groupby(["core_metric_variable", "techdetail"]).value.first().unstack()
    mine = summary(new[new.plant_type == kind]).average
    for y in (2023, 2024, 2025):
        lo, hi = v.loc[y].min() * INDEX[y] / INDEX[2023], v.loc[y].max() * INDEX[y] / INDEX[2023]
        print(f"  {kind} {y}: NREL {lo:,.0f} to {hi:,.0f}; filed average {mine[y]:,}; filed/NREL {mine[y] / hi:.2f} to {mine[y] / lo:.2f}")

w = new[(new.plant_type == "wind") & (new.year >= 2024)]
print(f"\nwind built 2024-25: {len(w)} plants, {w.capacity_mw.sum():,.0f} MW, average {w.capex_total.sum() / w.capacity_mw.sum() / 1000:,.0f}, "
      f"without the most expensive {w[w.cost_per_kw < w.cost_per_kw.max()].pipe(lambda d: d.capex_total.sum() / d.capacity_mw.sum() / 1000):,.0f}")

near = new[new.plant_name_ferc1.isin(["Rock Creek I", "Rock Creek II", "Clearwater", "Beaver Creek"]) & (new.plant_type == "wind") & (new.year >= 2024)]
print("\nnew wind plants of northwestern utilities\n" + near[["utility_name_ferc1", "plant_name_ferc1", "year", "capacity_mw", "cost_per_kw"]].round(0).to_string(index=False))
average = near.capex_total.sum() / near.capacity_mw.sum() / 1000
print(f"average {average:,.0f}; Idaho Power 2025 plan assumes 2,690 before transmission (2026 dollars): {2690 / (average * 1.023) - 1:.0%} higher after 2.3% inflation")

# The same plants one year earlier, from PUDL's published 2024 tables.
simple = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"wind|solar|farm|project|energy|center|centre|facility|park|plant|generating|station|pv", "", str(s).lower()))
steam = pd.read_parquet(tables / "out_ferc1__yearly_steam_plants_sched402.parquet", columns=["report_year", "utility_id_ferc1_xbrl", "plant_name_ferc1", "capacity_mw", "capex_total"])
before = {(u, simple(n)): (m, c) for y, u, n, m, c in steam.itertuples(index=False) if y == 2024}
pairs = [(r, *before[k]) for r in p[p.year <= 2023].itertuples() if (k := (r.utility_id_ferc1_xbrl, simple(r.plant_name_ferc1))) in before]
pairs = [(r, m, c) for r, m, c in pairs if pd.notna(c) and c and c > 0 and pd.notna(m)]
ratio = pd.Series([r.capex_total / c for r, m, c in pairs])
print(f"\nplants built by 2023 found in the 2024 filings: {len(ratio)}; 2025 cost / 2024 cost median {ratio.median():.4f}, "
      f"within 5%: {(abs(ratio - 1) < .05).sum()}")

ran = p[(p.year <= 2024) & (p.om_per_kw > 5) & (p.net_generation_mwh > 0)]
g = ran.groupby("plant_type").agg(plants=("om_per_kw", "size"), om=("om_per_kw", "median"), cf=("capacity_factor", "median"))
print("\nyearly production expenses, $/kW, plants reporting more than $5\n" + g.round(3).to_string())

gas = pd.read_parquet(tables / "out_ferc1__yearly_steam_plants_sched402.parquet")
gas = gas[(gas.report_year == 2025) & gas.plant_type.isin(["combined_cycle", "combustion_turbine"])].copy()
gas["year"] = pd.to_numeric(gas.construction_year, errors="coerce")
gas = gas[(gas.year >= 2020) & (gas.capex_total > 0)]
gas["cost_per_kw"] = gas.capex_total / gas.capacity_mw / 1000
print("\ngas plants built since 2020\n" + gas.sort_values(["plant_type", "year"])[["utility_name_ferc1", "plant_name_ferc1", "plant_type", "year", "capacity_mw", "cost_per_kw"]].round(0).to_string(index=False))

if len(sys.argv) > 3:
    cols = ["utility_name_ferc1", "plant_name_ferc1", "plant_type", "year", "capacity_mw", "capex_total", "cost_per_kw", "capacity_factor"]
    new[new.year >= 2023][cols].astype({"year": int}).sort_values(["plant_type", "year", "cost_per_kw"]).round({"cost_per_kw": 0, "capacity_factor": 3}).to_csv(sys.argv[3], index=False)
