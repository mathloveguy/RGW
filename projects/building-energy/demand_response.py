"""Which US utilities pay for demand response but report no use at their yearly peak?

python demand_response.py [demand_response.csv]

Reads PUDL's public copy of EIA-861 (final data through 2025) from S3. "Potential" is the cut available at the utility's
peak hour if everything were called; "actual" is the cut made in that hour. Needs pandas and pyarrow.
"""
import os
import sys

import pandas as pd
import pyarrow.fs as pafs
import pyarrow.parquet as pq

fs = pafs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=os.environ.get("HTTPS_PROXY"))
d = pq.read_table("pudl.catalyst.coop/nightly/core_eia861__yearly_demand_response.parquet", filesystem=fs).to_pandas()
d["year"] = pd.to_datetime(d.report_date).dt.year
d["cost"] = d.customer_incentives_cost.fillna(0) + d.other_costs.fillna(0)
d = d.rename(columns={"potential_peak_demand_savings_mw": "potential", "actual_peak_demand_savings_mw": "actual"})
u = d.groupby(["utility_id_eia", "year"]).agg(utility=("utility_name_eia", "last"), potential=("potential", "sum"), actual=("actual", "sum"),
                                              cost=("cost", "sum"), entries=("actual", "count")).reset_index()

total = u.groupby("year")[["potential", "actual", "cost"]].sum()
total["share_used"], total["cost"] = total.actual / total.potential, total.cost / 1e6
print("National, MW and $ million\n", total.round(2).to_string())

r = u[u.year.between(2019, 2025)].groupby("utility_id_eia").agg(
    utility=("utility", "last"), years=("year", "nunique"), potential_mw_2025=("potential", "last"), actual_mw_2025=("actual", "last"),
    highest_actual_mw_2019_2025=("actual", "max"), cost_musd_2025=("cost", "last"), years_blank=("entries", lambda s: int((s == 0).sum())))
r = r[(r.years == 7) & (r.potential_mw_2025 >= 100)].sort_values("potential_mw_2025", ascending=False)
r["cost_musd_2025"] /= 1e6
r["usd_per_kw_year"] = r.cost_musd_2025 * 1000 / r.potential_mw_2025
print(f"\n{len(r)} utilities with 100 MW or more in 2025 and seven years of reports")
r.drop(columns="years").round(1).to_csv(sys.argv[1] if len(sys.argv) > 1 else "demand_response.csv")
zero = r[r.highest_actual_mw_2019_2025 == 0]
print(zero.round(1).to_string())
print(f"No use in any year: {len(zero)} utilities, {zero.potential_mw_2025.sum():,.0f} MW ({zero.potential_mw_2025.sum() / total.potential[2025]:.0%}), "
      f"${zero.cost_musd_2025.sum():,.0f} million ({zero.cost_musd_2025.sum() / total.cost[2025]:.0%})")
now = u[(u.year == 2025) & (u.potential > 0)]
print(f"No use in 2025, any size: {(now.actual == 0).sum()} of {len(now)}, {now[now.actual == 0].potential.sum():,.0f} MW, ${now[now.actual == 0].cost.sum() / 1e6:,.0f} million")
same = u[u.year >= 2019].pivot(index="utility", columns="year", values="actual").dropna()
print("Same nonzero figure in all seven years:", ", ".join(same.index[(same.nunique(axis=1) == 1) & (same[2025] > 50)]))
