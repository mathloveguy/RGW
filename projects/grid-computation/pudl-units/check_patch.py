"""Run PUDL's own transforms on the original RUS, EIA and FERC files. Use it with and without units.patch.

    PYTHONPATH=<pudl checkout>/src PUDL_INPUT=<dir> PUDL_OUTPUT=<dir> python check_patch.py

Needs PUDL's dependencies and Python 3.14. Downloads about 130 MB into PUDL_INPUT.
"""
import logging, os, pathlib, urllib.request, warnings, zipfile
import pandas as pd
from dbfread import DBF

warnings.filterwarnings("ignore")
import pudl.helpers
from pudl.extract import eia860 as eia_extract, rus7 as rus_extract
from pudl.transform import eia860, ferc1, rus7
from pudl.workspace.datastore import Datastore

logging.disable(logging.CRITICAL)
URL = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/zenodo/"
cache = pathlib.Path(os.environ["PUDL_INPUT"])
for folder, files in (("rus7/10.5281-zenodo.18793102", [f"rus7-{y}.zip" for y in range(2006, 2010)]),
                      ("eia860/10.5281-zenodo.22710654", ["eia860-2011.zip", "eia860-2012.zip"]),
                      ("ferc1/10.5281-zenodo.22172378", ["ferc1-2020.zip"])):
    (cache / folder).mkdir(parents=True, exist_ok=True)
    for f in ["datapackage.json", *files]:
        if not (cache / folder / f).exists():
            urllib.request.urlretrieve(f"{URL}{folder}/{f}", cache / folder / f)
store = Datastore(local_cache_path=cache)
call = lambda asset, *a: asset.op.compute_fn.decorated_fn(*a)
year = lambda d: d.report_date.dt.year

raw = rus_extract.Extractor(store).extract(year=[2006, 2007, 2008, 2009])
d = call(rus7._core_rus7__yearly_service_interruptions, raw["service_interruptions"])
d = d[(d.service_interruption_cause == "total") & (d.observation_period == "five_year_average") & (d.saidi_minutes > 0)]
print("PUDL-05 five-year average minutes, median:", d.groupby(year(d)).saidi_minutes.median().round(1).to_dict())

d = call(rus7._core_rus7__yearly_energy_purchased, raw["energy_purchased"])
r = d.purchased_energy_cost_total / d.purchased_mwh / d.average_energy_cost_dollars_per_mwh
print(f"PUDL-09 median $/MWh {d.average_energy_cost_dollars_per_mwh.median():.3g}, "
      f"cost / energy / published {r[(r > 0) & (r < 1e12)].median():.6g}")

raw = eia_extract.Extractor(store).extract(year=[2011, 2012])
eia860.pudl.helpers.add_fips_ids = lambda df, *a, **k: df  # county codes are not needed here
d = call(eia860._core_eia860__cooling_equipment, raw["cooling_equipment"], None)
print("PUDL-07 dry cooling, max:", d.groupby(year(d)).dry_cooling_fraction.max().to_dict())
d = call(eia860._core_eia860__generators_multifuel, *(raw[f"multifuel_{s}"] for s in ("existing", "proposed", "retired")))
d = d[d.max_oil_heat_input > 0]
print("PUDL-08 oil heat input, median:", d.groupby(year(d)).max_oil_heat_input.median().round(4).to_dict())

with zipfile.ZipFile(cache / "ferc1/10.5281-zenodo.22172378/ferc1-2020.zip") as z:
    z.extract("UPLOADERS/FORM1/working/F1_23.DBF", cache)
raw = pd.DataFrame(iter(DBF(cache / "UPLOADERS/FORM1/working/F1_23.DBF", load=True, ignore_missing_memofile=True,
                            encoding="latin1"))).drop(columns="_NullFlags")
names = ("acct_num depr_plnt_base est_avg_srvce_lf net_salvage apply_depr_rate mrtlty_crv_typ avg_remaining_lf").split()
raw.columns = ["respondent_id", "report_year", "spplmnt_num", "row_number", "row_seq", "row_prvlg", *names,
               *(n + "_f" for n in names), "report_prd"]
raw["sched_table_name"] = "f1_edcfu_epda"
# Asset lifetimes and PUDL's own utility IDs do not affect the dollar column, and need other inputs.
ferc1.convert_pnynmndtnhnmns_to_years = lambda df, col: df
t = ferc1.DepreciationFactorsTransformer()
t.assign_utility_id_ferc1 = lambda df, **k: df
out = t.transform_main(t.process_dbf(raw))
median = lambda x: x[x > 0].median()
print(f"PUDL-06 median entry in 2020: filed {median(raw.depr_plnt_base):,.0f} thousand dollars, "
      f"PUDL {median(out.depreciable_plant_base):,.2f} dollars")
