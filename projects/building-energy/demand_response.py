"""Summarize EIA-861 peak savings, preserving incomplete state and BA coverage.

Run with no arguments for PUDL's public table or supply a local copy via --input.
An optional positional argument names the output CSV. Requires pandas and PyArrow.
"""

import argparse
import os

import pandas as pd
import pyarrow.fs as pafs
import pyarrow.parquet as pq

ROW = ["utility_id_eia", "year", "state", "balancing_authority_code_eia"]
SOURCE = "pudl.catalyst.coop/nightly/core_eia861__yearly_demand_response.parquet"


def load(path):
    if path:
        d = pd.read_parquet(path)
    else:
        fs = pafs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=os.environ.get("HTTPS_PROXY"))
        d = pq.read_table(SOURCE, filesystem=fs).to_pandas()
    d["year"] = pd.to_datetime(d.report_date).dt.year
    d["cost"] = d[["customer_incentives_cost", "other_costs"]].sum(axis=1, min_count=1)
    return d.rename(columns={"potential_peak_demand_savings_mw": "potential",
                             "actual_peak_demand_savings_mw": "actual"})


def published_rows(d):
    # Each workbook row reports one state and balancing authority. Dots in
    # unused customer classes can coexist with a numeric total on that row.
    return d.groupby(ROW, dropna=False, observed=True).actual.sum(min_count=1)


def annual(d):
    utilities = d.groupby(ROW[:2])
    u = utilities.agg(utility=("utility_name_eia", "last"), potential=("potential", "sum"))
    u["cost"] = utilities.cost.sum(min_count=1)
    components = d.groupby(ROW, dropna=False, observed=True)[["customer_incentives_cost", "other_costs"]]
    missing = components.count().eq(0).sum(axis=1)
    u["missing_cost_totals"] = missing.groupby(level=ROW[:2]).sum()
    by_utility = published_rows(d).groupby(level=ROW[:2])
    u["observed"] = by_utility.sum(min_count=1)
    u["coverage"] = "complete"
    u.loc[by_utility.count() < by_utility.size(), "coverage"] = "partial"
    u.loc[by_utility.count() == 0, "coverage"] = "absent"
    u["actual"] = u.observed.where(u.coverage == "complete")
    return u.reset_index()


def panel(u):
    history = u[u.year.between(2019, 2025)]
    recent = history[history.year == 2025].set_index("utility_id_eia")
    r = recent[["utility", "potential", "actual", "coverage", "cost", "missing_cost_totals"]].rename(
        columns={"potential": "potential_mw_2025", "actual": "actual_mw_2025",
                 "coverage": "coverage_2025", "cost": "cost_musd_2025",
                 "missing_cost_totals": "missing_cost_totals_2025"})
    years = history.groupby("utility_id_eia")
    r = r[(years.size().reindex(r.index) == 7) & (r.potential_mw_2025 >= 100)].copy()
    r["highest_actual_mw_2019_2025"] = years.actual.max()
    r["years_blank"] = years.coverage.agg(lambda x: (x == "absent").sum())
    r["years_partial"] = years.coverage.agg(lambda x: (x == "partial").sum())
    r["cost_musd_2025"] /= 1e6
    r["usd_per_kw_year"] = r.cost_musd_2025.where(r.missing_cost_totals_2025 == 0) * 1000 / r.potential_mw_2025
    return r.sort_values("potential_mw_2025", ascending=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default="demand_response.csv")
    parser.add_argument("--input", help="local PUDL parquet")
    args = parser.parse_args()
    u = annual(load(args.input))
    r = panel(u)
    r.round(1).to_csv(args.output)
    selected = u[u.year.between(2019, 2025) & u.utility_id_eia.isin(r.index)]
    print("Utility-year coverage", selected.coverage.value_counts().to_dict())
    top = selected.groupby("utility_id_eia")["observed"].max()
    screened = r.loc[top[top == 0].index]
    print("No positive numeric value found in 2019–25")
    print(screened.round(1).to_string())
    print("Complete seven-year zeros", len(screened.query("years_blank == years_partial == 0")))
    print("2025 potential MW and reported cost (million USD), among these utilities")
    print(screened.groupby("coverage_2025")[["potential_mw_2025", "cost_musd_2025"]].sum().round(3))
    print("2025 complete numeric zero for all rows in the 70-utility panel")
    print(r[r.actual_mw_2025 == 0][["utility", "potential_mw_2025", "cost_musd_2025"]].round(3))
    print("National reported totals (observed entries only)")
    print(u.groupby("year")[["potential", "observed", "cost"]].sum().round(2))


if __name__ == "__main__":
    main()
