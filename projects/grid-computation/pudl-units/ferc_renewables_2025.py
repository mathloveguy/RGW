"""Large solar, wind and other renewable plants in 2025 FERC Form 1 filings that PUDL's plant tables leave out.

FERC moved these plants from schedule 402 to the new schedule 404 in 2025. PUDL extracts schedule 404 into its
raw FERC database but not into its core or output tables.

Usage: python ferc_renewables_2025.py FERC1_XBRL_DUCKDB PUDL_TABLE_DIR OUTPUT_CSV
Inputs: nightly/ferc1_xbrl.duckdb and the out_ferc1__yearly_{all,steam,small}_plants* parquet files in
s3://pudl.catalyst.coop. Needs pandas, pyarrow and duckdb.
"""
import re
import sys
import duckdb
import pandas as pd

db, tables, output = sys.argv[1:4]
con = duckdb.connect(db, read_only=True)
NAME = "renewable_generating_plant_statistics_large_plants_404_"


def latest(table, keys):
    """Combine a utility's filings: the newest reported value of each field wins."""
    d = con.sql(f"select * from {table}").df().sort_values("publication_time")
    values = [c for c in d if c not in ("entity_id", "filing_name", "publication_time", *keys)]
    return d.groupby(["entity_id", *keys], dropna=False)[values].last().reset_index()


flows = latest(NAME + "duration", ["start_date", "end_date", "renewable_plant_name_axis"])
flows = flows[(flows.start_date.astype(str) == "2025-01-01") & (flows.end_date.astype(str) == "2025-12-31")]
stocks = latest(NAME + "instant", ["date", "renewable_plant_name_axis"])
stocks = stocks[stocks.date.astype(str) == "2025-12-31"]
raw = flows.merge(stocks, on=["entity_id", "renewable_plant_name_axis"], how="outer")
raw = raw[raw.installed_capacity_of_plant.fillna(0).gt(0) | raw.net_generation_excluding_plant_use.fillna(0).ne(0)]


def plant_type(text):
    text = str(text).lower()
    for word, kind in (("solar", "photovoltaic"), ("photo", "photovoltaic"), ("pv", "photovoltaic"), ("wind", "wind"),
                       ("geothermal", "geothermal")):
        if word in text:
            return kind
    return "other"


everything = pd.read_parquet(f"{tables}/out_ferc1__yearly_all_plants.parquet")
ids = everything.dropna(subset="utility_id_ferc1_xbrl").drop_duplicates("utility_id_ferc1_xbrl")
ids = ids.set_index("utility_id_ferc1_xbrl")
new = pd.DataFrame({
    "report_year": 2025, "utility_id_ferc1_xbrl": raw.entity_id, "plant_name_ferc1": raw.plant_name.fillna(raw.renewable_plant_name_axis),
    "plant_kind_as_filed": raw.plant_kind, "construction_year": raw.year_plant_originally_constructed,
    "installation_year": raw.year_last_unit_of_plant_installed, "capacity_mw": raw.installed_capacity_of_plant,
    "peak_demand_mw": raw.net_peak_demand_on_plant, "net_generation_mwh": raw.net_generation_excluding_plant_use / 1000,
    "capex_land": raw.cost_of_land_and_land_rights_renewable_production,
    "capex_structures": raw.cost_of_structures_and_improvements_renewable_production,
    "asset_retirement_cost": raw.asset_retirement_costs_renewable_production, "capex_total": raw.cost_of_plant,
    "opex_production_total": raw.power_production_expenses_renewable})
kind = raw.plant_kind.map(plant_type)
new.insert(4, "plant_type", kind.where(kind != "other", new.plant_name_ferc1.map(plant_type)))
for c in ("utility_name_ferc1", "utility_id_pudl", "utility_id_ferc1"):
    new.insert(1, c, new.utility_id_ferc1_xbrl.map(ids[c]))
new = new.sort_values(["utility_name_ferc1", "plant_name_ferc1"])
new.to_csv(output, index=False)
print(f"{len(new)} plants, {new.capacity_mw.sum():,.0f} MW, {new.net_generation_mwh.sum() / 1e6:.1f} TWh, "
      f"{new.utility_id_ferc1_xbrl.nunique()} utilities, {new.utility_id_pudl.isna().sum()} without a PUDL utility")
print(new.groupby("plant_type").agg(plants=("capacity_mw", "size"), mw=("capacity_mw", "sum"), mwh=("net_generation_mwh", "sum")).round(0).to_string())

# What PUDL publishes, with and without these rows.
part = everything[everything.report_year.isin([2023, 2024, 2025]) & everything.plant_type.isin(["wind", "photovoltaic"])]
published = part.groupby(["plant_type", "report_year"]).capacity_mw.sum().unstack()
published["2025 with schedule 404"] = published[2025] + new.groupby("plant_type").capacity_mw.sum()
print("\nCapacity in out_ferc1__yearly_all_plants, MW\n" + published.round(0).to_string())

# Do the plants that vanished from PUDL's steam table reappear here?
simple = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"wind|solar|farm|project|energy|center|centre|facility|park|plant|generating|station|pv", "", str(s).lower()))
steam = pd.read_parquet(f"{tables}/out_ferc1__yearly_steam_plants_sched402.parquet")
gone = steam[(steam.report_year == 2024) & steam.plant_type.isin(["wind", "photovoltaic"])]
names = {(u, simple(n)): m for u, n, m in zip(new.utility_id_ferc1_xbrl, new.plant_name_ferc1, new.capacity_mw)}
match = [names.get((u, simple(n))) for u, n in zip(gone.utility_id_ferc1_xbrl, gone.plant_name_ferc1)]
gone = gone.assign(match=match)
both = gone.dropna(subset=["match", "capacity_mw"])
print(f"\n{len(gone)} large wind and solar plants in PUDL's 2024 steam table ({gone.capacity_mw.sum():,.0f} MW); "
      f"{len(both)} found by utility and name in schedule 404 ({both.capacity_mw.sum():,.0f} MW); "
      f"capacity within 5% for {((both.match / both.capacity_mw - 1).abs() < .05).sum()}")
print(f"2025 wind and solar rows in the steam table: {((steam.report_year == 2025) & steam.plant_type.isin(['wind', 'photovoltaic'])).sum()}")
