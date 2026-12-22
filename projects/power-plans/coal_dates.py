"""Which US coal units changed their planned closing date in the past year? From EIA-860M, as compiled by PUDL.

Usage: python coal_dates.py CHANGELOG_PARQUET [FROM] [TO] [OUTPUT_CSV]   (defaults 2025-10-01 and 2026-10-01)
Input: s3://pudl.catalyst.coop/nightly/core_eia860m__changelog_generators.parquet. Needs pandas and pyarrow.
"""
import sys
import pandas as pd

COAL = {"BIT", "SUB", "LIG", "RC", "WC"}
start, end = (sys.argv[2:4] + ["2025-10-01", "2026-10-01"][len(sys.argv[2:4]):])
g = pd.read_parquet(sys.argv[1])
key = ["plant_id_eia", "generator_id"]
for c in ("report_date", "valid_until_date", "planned_generator_retirement_date", "generator_retirement_date"):
    g[c] = pd.to_datetime(g[c])


def snapshot(day):
    day = pd.Timestamp(day)
    s = g[(g.report_date <= day) & ((g.valid_until_date > day) | g.valid_until_date.isna())]
    return s.sort_values("report_date").drop_duplicates(key, keep="last").set_index(key)


a, b = snapshot(start), snapshot(end)
j = a[(a.operational_status == "existing") & a.energy_source_code_1.isin(COAL)]
j = j[["plant_name_eia", "utility_name_eia", "state", "capacity_mw", "planned_generator_retirement_date"]].join(
    b[["planned_generator_retirement_date", "operational_status"]].add_suffix("_now"))
old, new = j.planned_generator_retirement_date, j.planned_generator_retirement_date_now
j["change"] = "same"
j.loc[old.isna() & new.notna(), "change"] = "date added"
j.loc[old.notna() & new.isna(), "change"] = "date removed"
j.loc[new > old, "change"] = "later"
j.loc[new < old, "change"] = "earlier"
j.loc[j.operational_status_now == "retired", "change"] = "retired"
print(j.groupby("change").capacity_mw.agg(units="size", mw="sum").round(0).to_string())
out = j[(j.change != "same") | (new < pd.Timestamp(end) + pd.DateOffset(months=27))].reset_index()
out = out.rename(columns={"planned_generator_retirement_date": "planned_before", "planned_generator_retirement_date_now": "planned_now"}).drop(columns="operational_status_now")
for c in ("planned_before", "planned_now"):
    out[c] = out[c].dt.strftime("%Y-%m")
out = out.sort_values(["planned_now", "plant_name_eia", "generator_id"])
due = out[(out.planned_now <= "2026-12") & (out.change != "retired")]
print(f"\nplanned to close by December 2026: {len(due)} units, {due.capacity_mw.sum():,.0f} MW\n" + due[["plant_name_eia", "generator_id", "state", "capacity_mw", "planned_before", "planned_now"]].to_string(index=False))
if len(sys.argv) > 4:
    out.to_csv(sys.argv[4], index=False)
