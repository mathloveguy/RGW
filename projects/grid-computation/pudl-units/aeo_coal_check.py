"""Check zero coal prices and missing real prices taken from EIA's Annual Energy Outlook (AEO).

Usage: python aeo_coal_check.py AEO_DIR POWERGENOME_DATA_CLONE REEDS_CLONE PUDL_PARQUET

AEO_DIR holds 2025.zip and 2026.zip: EIA's bulk files as archived by PUDL at
https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/zenodo/eiaaeo/10.5281-zenodo.19535635/eiaaeo-YEAR.zip
PUDL_PARQUET is core_eiaaeo__yearly_projected_fuel_cost_in_electric_sector_by_type.parquet.
"""
import json
import sys
import zipfile
from collections import Counter

import pandas as pd

aeo, pg, reeds, pudl = sys.argv[1:5]
PRICE = "Energy Prices : Electric Power : Steam Coal, "
USE = "Energy Use : Electric Power : Steam Coal, "
MAIN = {2025: "reference", 2026: "baseline"}

tables = {}
print("1. EIA source files")
for year in (2025, 2026):
    z = zipfile.ZipFile(f"{aeo}/{year}.zip")
    rows, units = [], Counter()
    for line in z.open(next(n for n in z.namelist() if n.endswith(".txt"))):
        if b"Electric Power : Steam Coal" not in line and b"Electricity : Fuel Prices" not in line:
            continue
        d = json.loads(line)
        name = d.get("name", "")
        if "Electricity : Fuel Prices" in name:
            units[d["units"]] += 1
        kind = "price" if name.startswith(PRICE) else "use" if name.startswith(USE) else None
        if kind and not d["units"].startswith("nom"):
            division, case, _ = [x.strip() for x in name.split("Steam Coal, ")[1].rsplit(",", 2)]
            rows += [(division, case, int(y), kind, float(v)) for y, v in d["data"] if v is not None]
    t = pd.DataFrame(rows, columns=["division", "case", "year", "kind", "v"])
    t = t.pivot_table(index=["division", "case", "year"], columns="kind", values="v").dropna()
    tables[year] = t
    idle, used = t[t.use == 0], t[t.use > 0]
    odd = used[used.price == 0].reset_index()
    print(f"AEO{year}: {len(t)} division-case-years. No coal use: {len(idle)}, price $0 in {int(idle.price.eq(0).sum())} "
          f"and at most ${idle.price.max():.2f} in the rest. Coal use: {len(used)}, price $0 in {len(odd)} "
          f"({sorted(set(odd.division))}, {sorted(set(odd.year))}), otherwise at least ${used.price[used.price > 0].min():.2f}")
    print("   units of the regional 'Electricity : Fuel Prices' series:", dict(units))

print("\n2. PowerGenome-data")
f = pd.read_parquet(f"{pg}/data/fuel_prices.parquet").query("fuel == 'coal'")
geo = pd.read_csv(f"{pg}/data/reeds_zone_geography.csv")
f = f.merge(geo[["zone_set", "region", "cendiv"]], on=["zone_set", "region"])
units = pd.read_csv(f"{pg}/data/reeds_generators_transformed.csv", low_memory=False)
units = units[units.technology.str.contains("Coal") & ~units.status_code.isin(["U"])]
where = pd.read_csv(f"{pg}/data/plant_region_map.csv").query("zone_set == 'z90'")
units = units.merge(where[["plant_id", "region"]], on="plant_id")
for year, case in MAIN.items():
    g = f[(f.data_year == year) & (f.scenario == case) & (f.zone_set == "z90")]
    p = g.groupby(["cendiv", "year"]).price.first().unstack()
    print(f"AEO{year} {case}: coal price by division\n", p[[2025, 2030, 2038, 2039, 2040, 2045, 2050]].round(2).to_string())
    for y in (2030, 2040, 2045, 2050):
        zero = set(g[(g.year == y) & (g.price == 0)].region)
        alive = units[units.retirement_year > y]
        print(f"   {y}: {len(zero)} of {g.region.nunique()} regions at $0; coal capacity not yet past its listed "
              f"retirement year {alive.capacity_mw.sum()/1e3:.1f} GW, of which in $0 regions "
              f"{alive[alive.region.isin(zero)].capacity_mw.sum()/1e3:.1f} GW")

print("\n3. A repair, compared with the ReEDS files built from the same EIA series")


def repair(price, use):
    """Drop prices for years without coal use, carry the last real price forward, and
    give New England, which has almost no coal use, the Middle Atlantic price."""
    p = price.where((use > 0) & (price > 0)).ffill()
    p["New England"] = p["Middle Atlantic"]
    return p


for year, case in {2025: "Reference", 2026: "Counterfactual Baseline"}.items():
    t = tables[year].xs(case, level="case")
    fixed = repair(t.price.unstack(0), t.use.unstack(0)).rename(columns=lambda c: c.replace("Middle", "Mid").replace(" ", "_"))
    r = pd.read_csv(f"{reeds}/inputs/fuelprices/coal_AEO_{year}_{MAIN[year]}.csv").set_index("year")
    diff = (fixed - r.reindex(index=fixed.index, columns=fixed.columns)).abs()
    print(f"AEO{year}: largest difference by division", diff.max().round(4).to_dict())
    if year == 2025:
        print("   ReEDS New England minus South Atlantic, largest:", (r["New_England"] - r["South_Atlantic"]).loc[2024:].abs().max())

print("\n4. PUDL regional fuel costs")
d = pd.read_parquet(pudl)
print(d.groupby(["report_year", "real_cost_basis_year"])[["fuel_cost_per_mmbtu", "fuel_cost_real_per_mmbtu_eiaaeo"]].count().to_string())
c = d[d.fuel_type_eiaaeo == "coal"]
print("coal rows at $0:", c.fuel_cost_per_mmbtu.eq(0).groupby(c.report_year).agg(["sum", "size"]).to_dict("index"))
