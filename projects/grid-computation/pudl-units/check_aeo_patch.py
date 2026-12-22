"""Run PUDL's AEO fuel-cost extraction and transform on EIA's original 2023, 2025 and 2026 files.

    PYTHONPATH=<pudl checkout>/src PUDL_INPUT=<dir> PUDL_OUTPUT=<dir> python check_aeo_patch.py AEO_DIR [PUBLISHED_PARQUET]

AEO_DIR holds 2023.zip, 2025.zip and 2026.zip (see aeo_coal_check.py for the address).
Use it with and without aeo.patch. Needs PUDL's dependencies and Python 3.14.
"""
import io, logging, sys, warnings, zipfile
import pandas as pd

warnings.filterwarnings("ignore")
from pudl.extract.eiaaeo import AEOTaxonomy
from pudl.transform import eiaaeo

logging.disable(logging.CRITICAL)
raw = []
for year in (2023, 2025, 2026):
    with zipfile.ZipFile(f"{sys.argv[1]}/{year}.zip").open(f"AEO{year}.txt") as f:
        raw.append(AEOTaxonomy(io.TextIOWrapper(f)).get_table(54, report_year=year))
raw = pd.concat(raw, ignore_index=True)
asset = eiaaeo.core_eiaaeo__yearly_projected_fuel_cost_in_electric_sector_by_type
out = asset.op.compute_fn.decorated_fn(raw)
real, nominal = "fuel_cost_real_per_mmbtu_eiaaeo", "fuel_cost_per_mmbtu"
print(out.groupby(["report_year", "real_cost_basis_year"])[[nominal, real]].count().to_string())
base = out[(out.projection_year == out.real_cost_basis_year) & (out[nominal] > 0)]
print("nominal / real in the basis year:", (base[nominal] / base[real]).groupby(base.report_year).agg(["min", "max"]).round(4).to_dict("index"))
if len(sys.argv) > 2:
    keys = ["report_year", "electricity_market_module_region_eiaaeo", "model_case_eiaaeo", "projection_year", "fuel_type_eiaaeo"]
    pub = pd.read_parquet(sys.argv[2])
    for d in (pub, out):
        d[keys] = d[keys].astype(str)
    m = pub.merge(out, on=keys, how="outer", suffixes=("_pub", ""), indicator=True)
    print("rows", len(pub), len(out), m._merge.value_counts().to_dict(), "| largest nominal difference",
          (m[nominal] - m[nominal + "_pub"]).abs().max(), "| largest real difference in 2023",
          (m[real] - m[real + "_pub"])[m.report_year == "2023"].abs().max())
