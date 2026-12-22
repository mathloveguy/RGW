"""Test PUDL-01..04 against PUDL's own published tables (no PUDL install needed).

Needs pandas and pyarrow. Downloads about 40 MB:
    python3 pudl_public_data_check.py [cache_dir]
The nightly tables change daily, so row counts will drift.
"""
import pathlib, sys, urllib.request
import numpy as np
import pandas as pd

URL = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/"
GPM_PER_CFS = 448.8311688
cache = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "pudl_cache")
cache.mkdir(exist_ok=True)


def table(name):
    path = cache / f"{name}.parquet"
    if not path.exists():
        urllib.request.urlretrieve(URL + path.name, path)
    return pd.read_parquet(path)


print("PUDL-01: cooling-water rates, 2009 annual value / 2010 monthly mean, same cooling system")
d = table("_core_eia923__monthly_cooling_system_information")
year = pd.to_datetime(d.report_date).dt.year
key = ["plant_id_eia", "cooling_id_eia"]
for k in ("consumption", "discharge", "withdrawal"):
    a = d[year == 2009].set_index(key)[f"annual_average_{k}_rate_gallons_per_minute"]
    m = d[year == 2010].groupby(key)[f"monthly_average_{k}_rate_gallons_per_minute"].mean()
    r = (a[a > 0] / m[m > 0]).dropna()
    s = r / GPM_PER_CFS
    print(f"  {k:12s} n={len(r):4d}  median ratio={r.median():7.2f}  after /{GPM_PER_CFS:.2f}: {s.median():.3f}"
          f"  within 2x of 448.83: {s.between(.5, 2).mean():.0%}  within 2x of 1: {r.between(.5, 2).mean():.0%}")
annual = [c for c in d if c.startswith("annual_average") and c.endswith("gallons_per_minute")]
hit = d[annual].notna().any(axis=1)
print(f"  affected rows: {hit.sum()} of {len(d)}, years {sorted(year[hit].unique().tolist())}")

print("PUDL-02: fuel_cost_per_mmbtu_source labels")
f = table("out_eia923__fuel_receipts_costs")
src, base = "fuel_cost_per_mmbtu_source", ["plant_id_eia", "fuel_type_code_pudl"]
f[src] = f[src].astype("object")
for name, freq in (("monthly", "M"), ("yearly", "Y")):
    t = table(f"out_eia923__{name}_fuel_receipts_costs")
    for x in (f, t):
        x["period"] = pd.to_datetime(x.report_date).dt.to_period(freq)
    n = f.dropna(subset=[src]).groupby(base + ["period"], observed=True)[src].nunique().rename("n")
    mixed = t[t[src].astype("object") == "mixed"].merge(n.reset_index(), on=base + ["period"], how="left")
    print(f"  {name}: labelled 'mixed' {len(mixed)}, of which only one real source {int((mixed.n == 1).sum())}"
          f", unmatched {int(mixed.n.isna().sum())}")

print("PUDL-03: nuclear rows where the discarded fuel_mmbtu_per_unit result would matter")
g = table("out_eia923__yearly_generation_fuel_combined")
nuc = g[g.energy_source_code == "NUC"]
print(f"  rows {len(nuc)}, with nonzero fuel_consumed_units {int((nuc.fuel_consumed_units.fillna(0) != 0).sum())}")

print("PUDL-04: energy-storage rows that report fuel but have no unit")
e = table("core_eia923__monthly_energy_storage")
bad = e[e.fuel_units.isna() & (e.fuel_consumed_units.fillna(0) != 0)]
print(f"  rows {len(bad)}, plants {sorted(bad.plant_id_eia.unique().tolist())}")
