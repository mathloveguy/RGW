"""Unit errors PUDL-05 to PUDL-10 in PUDL's published tables, tested against other columns or years.

    python3 check.py [cache_dir]     (needs pandas and pyarrow; downloads about 10 MB)
"""
import pathlib, sys, urllib.request
import pandas as pd

URL = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/"
cache = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "pudl_cache")
cache.mkdir(exist_ok=True)


def table(name):
    path = cache / f"{name}.parquet"
    if not path.exists():
        urllib.request.urlretrieve(URL + path.name, path)
    d = pd.read_parquet(path)
    d["year"] = d.report_year if "report_year" in d else pd.to_datetime(d.report_date).dt.year
    return d


print("PUDL-05 RUS Form 7 five-year average outage time, same cooperative, ratio to the year before")
d = table("core_rus7__yearly_service_interruptions")
print(f"   rows for 2006-2007: {int(d[d.year <= 2007].saidi_minutes.notna().sum())}")
t = d[(d.service_interruption_cause == "total") & (d.observation_period == "five_year_average") & (d.saidi_minutes > 0)]
t = t.pivot(index="borrower_id_rus", columns="year", values="saidi_minutes")
for y in (2007, 2008, 2009):
    r = (t[y] / t[y - 1]).dropna()
    print(f"   {y}/{y - 1}: n={len(r)}  median {r.median():.2f}  middle half {r.quantile(.25):.2f} to {r.quantile(.75):.2f}")

print("PUDL-06 FERC Form 1: electric plant in service / largest depreciable_plant_base entry, same utility and year")
f = table("core_ferc1__yearly_depreciation_factors_sched336")
e = table("core_ferc1__yearly_plant_in_service_sched204")
e = e[e.ferc_account_label.astype(str) == "electric_plant_in_service"]
key = ["utility_id_ferc1", "year"]
j = pd.concat([f.groupby(key).depreciable_plant_base.max().rename("base"),
               e.groupby(key).ending_balance.max().rename("plant")], axis=1).dropna().reset_index()
j = j[(j.base > 0) & (j.plant > 0)]
j["ratio"] = j.plant / j.base
for a, b in ((1994, 2020), (2021, 2025)):
    r = j[j.year.between(a, b)].ratio
    share = {f"{s:.0e}": f"{(r / s).between(.9, 2).mean():.0%}" for s in (1, 1e3, 1e6)}
    print(f"   {a}-{b}: n={len(r)}  median {r.median():,.0f}  share near each power of ten {share}")

for n, name, col in (("07", "_core_eia860__cooling_equipment", "dry_cooling_fraction"),
                     ("08", "core_eia860__scd_generators_multifuel", "max_oil_heat_input")):
    d = table(name)
    d = d[d[col] > 0]
    print(f"PUDL-{n} EIA-860 {col}")
    for a, b in ((2000, 2011), (2012, 2030)):
        x = d[d.year.between(a, b)]
        print(f"   {x.year.min()}-{x.year.max()}: n={len(x)}  median {x[col].median():.4f}  max {x[col].max():.4f}")

d = table("core_rus7__yearly_energy_purchased")
r = d.purchased_energy_cost_total / d.purchased_mwh / d.average_energy_cost_dollars_per_mwh
r = r[(r > 0) & (r < 1e12)]
print("PUDL-09 RUS Form 7: total cost / energy / average_energy_cost_dollars_per_mwh")
print(f"   n={len(r)}  median {r.median():,.0f}  5% to 95% {r.quantile(.05):,.0f} to {r.quantile(.95):,.0f}")

d = table("core_rus12__yearly_renewable_plants")
r = d.net_generation_mwh / (d.capacity_mw * 8760) / d.capacity_factor
r = r[(r > 0) & (r < 1e9)]
print("PUDL-10 RUS Form 12 renewable plants: generation / (capacity x 8,760 hours) / capacity_factor")
print(f"   n={len(r)}  median {r.median():.4f}  share within 5% of 0.01 {r.between(.0095, .0105).mean():.0%}")
