"""Known gas leaks waiting for repair at US distribution utilities, from PHMSA annual reports (form F 7100.1-1).

Usage: python utility_leaks.py PUDL_TABLE_DIR [OUTPUT_CSV]
PUDL_TABLE_DIR holds these files from s3://pudl.catalyst.coop/nightly/ (the leading underscore is part of the name):
_core_phmsagas__yearly_distribution_{misc,leaks,by_material}.parquet and core_phmsagas__yearly_distribution_operators.parquet.
Needs pandas and pyarrow. State totals come from the reports cited in README.md.
"""
import sys
from pathlib import Path
import pandas as pd

STATE = {("MA", 2023): (10652, 630), ("MA", 2024): (9077, 606), ("NY", 2023): (6149, 30), ("NY", 2024): (3765, 28)}  # all, without Grade/Type 3
here = Path(sys.argv[1])
read = lambda name: pd.read_parquet(here / f"{name}.parquet").assign(year=lambda d: pd.to_datetime(d.report_date).dt.year).query("year >= 2010")
misc, leaks, pipe = (read(f"_core_phmsagas__yearly_distribution_{n}") for n in ("misc", "leaks", "by_material"))
names = read("core_phmsagas__yearly_distribution_operators")[["report_id", "year", "operator_name_phmsa"]]

leaks["n"] = leaks.mains.fillna(0) + leaks.services.astype(float).fillna(0)
sums = leaks[leaks.leak_source != "total"].pivot_table(index=["report_id", "year"], columns="leak_severity", values="n", aggfunc="sum", observed=True)
equipment = leaks[(leaks.leak_source == "equipment_failure") & (leaks.leak_severity == "all_leaks")].groupby(["report_id", "year"]).n.sum().rename("equipment_leaks_repaired")
miles = pipe[pipe.material == "total"].groupby(["report_id", "year"]).mains_miles.sum()
d = misc[["report_id", "year", "operator_id_phmsa", "operating_state", "all_known_leaks_scheduled_for_repair"]].merge(names, on=["report_id", "year"])
d = d.join(sums, on=["report_id", "year"]).join(equipment, on=["report_id", "year"]).join(miles, on=["report_id", "year"])
d = d.rename(columns={"all_known_leaks_scheduled_for_repair": "waiting", "all_leaks": "repaired", "hazardous_leaks": "hazardous_repaired", "operating_state": "state", "operator_name_phmsa": "utility"})
d["waiting"] = d.waiting.astype(float)
keys = ["operator_id_phmsa", "state", "year"]
d = d.groupby(keys).agg(utility=("utility", "last"), **{c: (c, "sum") for c in ("waiting", "repaired", "hazardous_repaired", "equipment_leaks_repaired", "mains_miles")}).reset_index()

print("US totals\n" + d.groupby("year")[["waiting", "repaired", "hazardous_repaired", "mains_miles"]].sum().round(0).to_string())
missing = 0
for (state, year), (total, urgent) in STATE.items():
    federal = d[(d.state == state) & (d.year == year)].waiting.sum()
    print(f"{state} {year}: state count {total:,}, without the lowest grade {urgent:,}, federal form {federal:,.0f} ({federal / total:.1%})")
    missing += (total - federal) * (year == 2024)
us = d[d.year == 2024].waiting.sum()
share = d[(d.year == 2024) & d.state.isin(["MA", "NY"])].mains_miles.sum() / d[d.year == 2024].mains_miles.sum()
print(f"2024: adding the {missing:,.0f} missing leaks in two states with {share:.1%} of main miles raises the US count {us:,.0f} by {missing / us:.1%}")

w = d.pivot_table(index=["operator_id_phmsa", "state"], columns="year", values=["waiting", "repaired"])
mean = lambda col, years: w[col][years].mean(axis=1)
t = pd.DataFrame({"waiting_2016_18": mean("waiting", [2016, 2017, 2018]), "waiting_2025": w["waiting"][2025],
                  "repaired_2016_18": mean("repaired", [2016, 2017, 2018]), "repaired_2023_25": mean("repaired", [2023, 2024, 2025])})
t["repair_change"] = t.repaired_2023_25 / t.repaired_2016_18 - 1
last = d[d.year == 2025].set_index(["operator_id_phmsa", "state"])
t = t.join(last[["utility", "mains_miles"]])
t["waiting_per_mile"] = t.waiting_2025 / t.mains_miles
print("\nutilities with 1,000 or more leaks waiting in 2025\n" + t[t.waiting_2025 >= 1000].sort_values("waiting_per_mile", ascending=False).round(2).to_string(index=False))
if len(sys.argv) > 2:
    keep = t[(t.waiting_2025 >= 1000)].index.union(last[last.index.get_level_values("state").isin(["MA", "NY"]) & (last.mains_miles > 1000)].index)
    out = d.set_index(["operator_id_phmsa", "state"]).loc[lambda q: q.index.isin(keep)].reset_index()
    out.sort_values(["state", "operator_id_phmsa", "year"]).round({"mains_miles": 0}).to_csv(sys.argv[2], index=False, float_format="%.0f")
