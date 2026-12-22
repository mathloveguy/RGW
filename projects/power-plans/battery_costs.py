"""What US utilities paid for large batteries, and how much energy the batteries lose, from FERC Form 1 schedule 414.

Usage: python battery_costs.py FERC1_XBRL_DUCKDB EIA_GENERATORS_PARQUET EIA923_STORAGE_PARQUET [OUTPUT_CSV]
Inputs, all in s3://pudl.catalyst.coop/nightly/: ferc1_xbrl.duckdb, out_eia__yearly_generators.parquet (EIA-860 power
and energy capacity) and core_eia923__monthly_energy_storage.parquet. Needs pandas, pyarrow and duckdb.
Left out: leased batteries, projects EIA lists as not yet operating, projects held through joint ventures, most batteries
under 20 MW, and three larger ones without a clear match in EIA-860 (Monroe, Warsaw and Dania Beach).
"""
import sys
import duckdb
import pandas as pd

# Name in the FERC filing (start of name), filer -> EIA plant ID and generator IDs. Matched by hand on owner, name and place.
MATCH = {
    ("C001132", "Seaside"): (67711, ["SESD1"]), ("C001132", "Constable"): (67712, ["CSTB1"]), ("C001132", "Coffee Creek"): (67698, ["CCRK1"]),
    ("C001184", "Roadrunner Reserve 1"): (67905, ["RDR1"]),
    ("C000041", "Cathode"): (65457, ["CATH1", "CATH2"]), ("C000041", "Separator"): (65456, ["SEPAR"]),
    ("C001030", "Manatee"): (60014, ["BMS"]), ("C001030", "Canoe"): (65866, ["BCO1"]), ("C001030", "Blackwater"): (65433, ["2"]),
    ("C001030", "Shirer Branch"): (65429, ["2"]), ("C001030", "Ten Mile Creek"): (65886, ["2"]), ("C001030", "Chipola"): (65422, ["2"]),
    ("C001030", "Kayak"): (65888, ["2"]), ("C001030", "Four Mile Creek"): (65927, ["2"]), ("C001030", "Sunshine Gateway"): (61763, ["2"]),
    ("C001030", "Echo River"): (62490, ["2"]),
    ("C000388", "Elkhorn"): (62564, ["ELKHO"]), ("C001610", "Reid Gardner"): (2324, ["RGES1"]), ("C001610", "Dry Lake"): (63933, ["DLES1"]),
    ("C000691", "Grant County"): (65007, ["BESS1"]), ("C000691", "Wood County"): (65011, ["BESS1"]),
    ("C000620", "Franklin"): (67183, ["FRBS"]), ("C000620", "Happy Valley"): (67573, ["HPVY"]), ("C000620", "Hemingway 1"): (66325, ["1"]),
    ("C000620", "Hemingway 2"): (66325, ["HGWP2"]), ("C000620", "Black Mesa"): (66326, ["1"]),
    ("C000135", "Knightdale"): (69023, ["KNBA1"]), ("C001553", "Mossy Branch"): (65018, ["BESS"]), ("C000290", "Allen"): (69171, ["ALBA1"]),
    ("C000116", "Lake Mabel"): (66128, ["BESS1"]), ("C000116", "Wimauma"): (61667, ["BESS1"]), ("C000415", "Slocum"): (67758, ["SLOES"]),
    ("C001436", "Red Rock"): (60467, ["RR40M"]), ("C001436", "Foothills"): (57997, ["FH38M"]), ("C001436", "Chino Valley"): (57560, ["CV19M"]),
    ("C001436", "Paloma"): (57562, ["PA17M"]), ("C001436", "Cotton Center"): (57561, ["CC17M"]), ("C001436", "Hyder II"): (58383, ["H214M"]),
    ("C001436", "Desert Star"): (59444, ["DS10M"]), ("C000196", "Dry Bridge"): (65044, ["DBES"]),
}
# Paris (Wisconsin) is shared by three utilities: add their shares.
PARIS = {"C001316", "C000500", "C002498"}

con = duckdb.connect(sys.argv[1], read_only=True)
d = con.sql("select * from energy_storage_operations_large_plants_414_duration").df().sort_values("publication_time")
keys = ["entity_id", "start_date", "end_date", "energy_storage_operations_axis"]
d = d.groupby(keys)[[c for c in d if c not in keys + ["filing_name", "publication_time"]]].last().reset_index()
d = d[(d.energy_storage_operations_axis != "total") & (d.end_date.astype(str).str[5:] == "12-31")]
d["year"] = d.end_date.astype(str).str[:4].astype(int)
d["name"] = d.energy_storage_project_name_large_plants.fillna(d.energy_storage_project_name).fillna(d.energy_storage_operations_axis)
parts = [f"project_plant_cost_{p}" for p in ("production", "transmission", "distribution")]
d["cost"] = d.project_plant_cost_large_plants.fillna(d[parts].sum(axis=1, min_count=1))
d["charged"] = d.energy_purchased_generated_received_for_storage
d["lost"] = d.energy_lost_during_conversion_storage_and_discharge_of_energy.fillna(
    d[[c for c in d if c.startswith("energy_lost_during_conversion_storage_discharge")]].sum(axis=1, min_count=1))

g = pd.read_parquet(sys.argv[2])
g = g[(pd.to_datetime(g.report_date).dt.year == 2025) & (g.prime_mover_code == "BA")]
g["online"] = pd.to_datetime(g.generator_operating_date)
g = g.set_index(["plant_id_eia", "generator_id"])[["plant_name_eia", "capacity_mw", "energy_storage_capacity_mwh", "online"]]

now = d[d.year == 2025]
rows = []
for (filer, start), (plant, units) in MATCH.items():
    f = now[(now.entity_id == filer) & now.name.str.startswith(start)]
    f = f[f.cost > 0]
    assert len(f) == 1, (filer, start, len(f))
    e = g.loc[[(plant, u) for u in units]]
    same = "".join(e.plant_name_eia.iloc[0].lower().split())
    assert "".join(start.lower().split())[:6] in same or start.startswith("Hemingway"), (start, same)
    rows.append((start, filer, f.cost.iloc[0], f.charged.iloc[0], f.lost.iloc[0], e))
f = now[now.entity_id.isin(PARIS) & now.name.str.startswith("Paris")]
assert len(f) == 3
rows.append(("Paris", "three owners", f.cost.sum(), f.charged.sum(), f.lost.sum(), g.loc[[(65967, "PSLR2")]]))
t = pd.DataFrame([(n, u, e.plant_name_eia.iloc[0], e.online.max().strftime("%Y-%m"), e.capacity_mw.sum(), e.energy_storage_capacity_mwh.sum(), c, i, l)
                  for n, u, c, i, l, e in rows],
                 columns=["filed_name", "ferc_filer", "eia_name", "online", "mw", "mwh", "cost", "charged_mwh", "lost_mwh"])
t["hours"] = t.mwh / t.mw
t["cost_per_kwh"], t["cost_per_kw"] = t.cost / t.mwh / 1000, t.cost / t.mw / 1000
t["year"] = t.online.str[:4].astype(int)
print(t.sort_values("online")[["filed_name", "ferc_filer", "eia_name", "online", "mw", "mwh", "hours", "cost_per_kwh", "cost_per_kw"]].round(1).to_string(index=False))
big = t[(t.mw >= 20) & (t.hours >= 2.9)]
s = big.groupby("year").agg(plants=("mw", "size"), mw=("mw", "sum"), mwh=("mwh", "sum"), cost=("cost", "sum"), low=("cost_per_kwh", "min"), median=("cost_per_kwh", "median"), high=("cost_per_kwh", "max"))
s["average"] = s.cost / s.mwh / 1000
print("\nbatteries of 20 MW or more and about 3 to 4 hours, $/kWh by year online\n" + s.drop(columns="cost").round(0).to_string())

recent = big[big.year >= 2024]
for label, q in (("4-hour batteries online 2024-25", recent[recent.hours > 3.9]), ("Florida Power & Light, 3 hours, December 2025", recent[recent.ferc_filer == "C001030"]),
                 ("Idaho Power's own", t[t.ferc_filer == "C000620"])):
    print(f"{label}: {len(q)} plants, {q.mw.sum():,.0f} MW, ${q.cost.sum() / q.mwh.sum() / 1000:.0f}/kWh ({q.cost_per_kwh.min():.0f} to {q.cost_per_kwh.max():.0f}), ${q.cost.sum() / q.mw.sum() / 1000:,.0f}/kW ({q.cost_per_kw.min():,.0f} to {q.cost_per_kw.max():,.0f})")
print()

r = d[(d.charged > 1000) & (d.lost > 0) & (d.lost < d.charged)]
for y, q in r.groupby("year"):
    eff = 1 - q.lost / q.charged
    print(f"{y}: {len(q)} batteries, energy returned {1 - q.lost.sum() / q.charged.sum():.1%} overall, median {eff.median():.1%}, middle half {eff.quantile(.25):.1%} to {eff.quantile(.75):.1%}, {q.charged.sum() / 1e6:.2f} TWh charged")

e = pd.read_parquet(sys.argv[3])
e = e[(e.prime_mover_code == "BA") & (e.energy_source_code == "MWH")]
e = e.groupby(["plant_id_eia", pd.to_datetime(e.report_date).dt.year])[["fuel_consumed_units", "gross_generation_mwh"]].sum()
e = e[(e.fuel_consumed_units > 1000) & (e.gross_generation_mwh / e.fuel_consumed_units).between(0.3, 1)].loc[(slice(None), 2025), :]
print(f"EIA-923, 2025: {len(e)} batteries, energy returned {e.gross_generation_mwh.sum() / e.fuel_consumed_units.sum():.1%}, median {(e.gross_generation_mwh / e.fuel_consumed_units).median():.1%}, {e.fuel_consumed_units.sum() / 1e6:.1f} TWh charged")
if len(sys.argv) > 4:
    t.sort_values(["online", "eia_name"]).round({"hours": 2, "cost_per_kwh": 0, "cost_per_kw": 0}).to_csv(sys.argv[4], index=False)
