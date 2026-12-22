"""Did the generating units kept open by federal emergency order run when demand was highest?

python federal_orders.py CEMS OPERATIONS [OUTPUT_CSV]
Inputs from s3://pudl.catalyst.coop/nightly/: core_epacems__hourly_emissions.parquet and out_eia930__hourly_operations.parquet.
Several comma-separated local copies filtered to the plants and balancing areas below also work. Needs pandas and pyarrow.
Period: each unit's first full day under an order through 30 September 2026, the last day in the EPA data.
"""
import sys
import pandas as pd

END = pd.Timestamp("2026-10-01")
NORTHWEST = ["BPAT", "PACW", "PGE", "PSEI", "SCL", "TPWR", "AVA"]
FLORIDA = ["FPL", "FPC", "TEC", "FMPP", "JEA", "SEC"]
UNITS = [  # name, state, EIA plant, EPA unit, first full day, demand region, hours behind UTC
    ("Campbell 1", "MI", 1710, "1", "2025-06-01", ["MISO"], 5), ("Campbell 2", "MI", 1710, "2", "2025-06-01", ["MISO"], 5),
    ("Campbell 3", "MI", 1710, "3", "2025-06-01", ["MISO"], 5), ("Eddystone 3", "PA", 3161, "3", "2025-06-01", ["PJM"], 5),
    ("Eddystone 4", "PA", 3161, "4", "2025-06-01", ["PJM"], 5), ("Centralia 2", "WA", 3845, "BW22", "2025-12-17", NORTHWEST, 8),
    ("Schahfer 17", "IN", 6085, "17", "2025-12-24", ["MISO"], 6), ("Schahfer 18", "IN", 6085, "18", "2025-12-24", ["MISO"], 6),
    ("Culley 2", "IN", 1012, "2", "2025-12-24", ["MISO"], 6), ("Craig 1", "CO", 6021, "C1", "2025-12-31", ["PSCO"], 7),
    ("Stanton 1", "FL", 564, "1", "2026-06-05", FLORIDA, 5)]


def read(paths, column, values, columns):
    return pd.concat([pd.read_parquet(p, columns=columns, filters=[(column, "in", values)]) for p in paths.split(",")]).drop_duplicates(columns[:3])


cems = read(sys.argv[1], "plant_id_eia", sorted({u[2] for u in UNITS}),
            ["plant_id_eia", "emissions_unit_id_epa", "operating_datetime_utc", "operating_time_hours", "gross_load_mw", "co2_mass_tons"])
areas = sorted({a for u in UNITS for a in u[5]})
ops = read(sys.argv[2], "balancing_authority_code_eia", areas, ["datetime_utc", "balancing_authority_code_eia", "demand_imputed_pudl_mwh"])
demand = ops.pivot_table(index="datetime_utc", columns="balancing_authority_code_eia", values="demand_imputed_pudl_mwh", observed=True)
rows = []
for name, state, plant, unit, first, region, offset in UNITS:
    c = cems[(cems.plant_id_eia == plant) & (cems.emissions_unit_id_epa == unit)]
    c = c.set_index(pd.to_datetime(c.operating_datetime_utc)).sort_index()
    h = pd.DataFrame({"hours": c.operating_time_hours.fillna(0), "mwh": c.gross_load_mw.fillna(0) * c.operating_time_hours.fillna(0), "co2": c.co2_mass_tons.fillna(0) * 0.90718474})
    shift = pd.Timedelta(hours=offset)
    start, stop = pd.Timestamp(first) + shift, END + shift
    now = h[(h.index >= start) & (h.index < stop)]
    year = pd.DateOffset(years=1)
    before = h[(h.index >= start - year) & (h.index < stop - year)]
    before = before[before.index < start]  # no overlap with the order period
    d = demand[region].sum(axis=1, min_count=len(region)).loc[start:stop - pd.Timedelta(hours=1)]
    top = now.reindex(d.nlargest(100).index)
    w = d[(d.index >= pd.Timestamp("2025-12-01") + shift) & (d.index < pd.Timestamp("2026-03-01") + shift)]  # winter part of the order period
    cold = now.reindex(w.nlargest(100).index) if len(w) else None
    rows.append(dict(unit=name, state=state, first_day=first, hours_in_period=len(now), hours_on=int((now.hours > 0).sum()), gross_gwh=now.mwh.sum() / 1000, co2_kt=now.co2.sum() / 1000,
                     days_on=int((now.hours.groupby((now.index - shift).date).sum() > 0).sum()), top100_on=int((top.hours > 0).sum()), top100_mean_mw=top.mwh.mean(),
                     winter100_on=int((cold.hours > 0).sum()) if cold is not None else None, winter100_mean_mw=cold.mwh.mean() if cold is not None else None, max_mw=h.mwh.max(),
                     earlier_hours=len(before), earlier_mwh_per_hour=before.mwh.mean() if len(before) else None, mwh_per_hour=now.mwh.mean()))
r = pd.DataFrame(rows)
r["share_hours_on"] = r.hours_on / r.hours_in_period
r["output_vs_year_earlier"] = r.mwh_per_hour / r.earlier_mwh_per_hour
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(r.round(3).to_string(index=False))
print(f"\ntotal {r.gross_gwh.sum():,.0f} GWh gross, {r.co2_kt.sum() / 1000:.2f} Mt CO2; Campbell {r[r.unit.str.startswith('Campbell')].co2_kt.sum() / 1000:.2f} Mt")
if len(sys.argv) > 3:
    r.round(3).to_csv(sys.argv[3], index=False)
