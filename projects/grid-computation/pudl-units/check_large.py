"""Two unit changes that come from the source data, in PUDL tables too large for scan.py.

    python3 check_large.py [cache_dir]     (needs pandas and pyarrow; downloads 46 MB and reads
                                            part of a 546 MB table remotely, about 75 seconds)
"""
import pathlib, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import pyarrow.fs as fs
import pyarrow.parquet as pq

cache = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "pudl_cache")
cache.mkdir(exist_ok=True)
path = cache / "core_eia923__monthly_generation_fuel.parquet"
if not path.exists():
    urllib.request.urlretrieve("https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/" + path.name, path)
d = pd.read_parquet(path, columns=["report_date", "energy_source_code", "fuel_consumed_mmbtu", "net_generation_mwh"])
d["year"] = pd.to_datetime(d.report_date).dt.year
d = d[(d.net_generation_mwh > 0) & d.year.between(2019, 2024)]
s = d.groupby(["energy_source_code", "year"], observed=True)[["fuel_consumed_mmbtu", "net_generation_mwh"]].sum()
print("EIA-923 heat input per MWh of net generation, MMBtu")
print((s.fuel_consumed_mmbtu / s.net_generation_mwh).unstack().loc[["SUN", "WND", "WAT", "GEO", "NG", "BIT"]].round(2))


def table():
    s3 = fs.S3FileSystem(anonymous=True, region="us-west-2")
    return pq.ParquetFile(s3.open_input_file("pudl.catalyst.coop/nightly/core_epamats__hourly_emissions.parquet"), pre_buffer=True)


keys = ["plant_id_epa", "emissions_unit_id_epa", "year"]
values = ["gross_load_mw", "heat_content_mmbtu", "operating_time_hours", "hcl_output_rate_lb_per_mwh",
          "hcl_input_rate_lb_per_mmbtu", "hcl_mass_lbs"]
t = table()
column = t.schema_arrow.names.index("hcl_mass_lbs")
stats = [(i, t.metadata.row_group(i)) for i in range(t.metadata.num_row_groups)]
groups = [i for i, g in stats if g.column(column).statistics is None or g.column(column).statistics.null_count < g.num_rows]
with ThreadPoolExecutor(12) as pool:
    d = pd.concat(pool.map(lambda i: table().read_row_group(i, columns=keys + values).to_pandas(), groups))
d[values] = d[values].astype(float)
d = d[d.hcl_mass_lbs > 0]
mwh = d.gross_load_mw * d.operating_time_hours
per_gwh = (d.hcl_mass_lbs / (d.hcl_output_rate_lb_per_mwh * mwh)).between(.0008, .0012)
per_tbtu = (d.hcl_mass_lbs / (d.hcl_input_rate_lb_per_mmbtu * d.heat_content_mmbtu)).between(.8e-6, 1.2e-6)
print(f"\nEPA MATS hydrogen chloride: {len(d):,} hourly rows with a mass, at {d.plant_id_epa.nunique()} plants")
print(f"   output rate 1,000 times too high for the mass: {per_gwh.sum():,}")
print(f"   input rate 1,000,000 times too high for the mass: {per_tbtu.sum():,}")
print(f"   either: {(per_gwh | per_tbtu).sum():,} rows at {d[per_gwh | per_tbtu].plant_id_epa.nunique()} plants")
x = d[per_tbtu]
print(f"   median input rate in those rows: {x.hcl_input_rate_lb_per_mmbtu.median():,.0f} 'lb per MMBtu' as labelled, "
      f"{(x.hcl_mass_lbs / x.heat_content_mmbtu).median():.5f} from the mass")
