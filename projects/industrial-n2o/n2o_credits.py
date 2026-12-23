"""US nitric and adipic acid plants: reported N2O against carbon credits issued for cutting it.

python n2o_credits.py CACHE_DIR [n2o_plants.csv]

Reads facility emissions that companies reported to EPA for 2011-2023, by process, from EPA's public StEWI files (subpart V is nitric acid,
E is adipic acid), and credits by year of reduction from CarbonPlan's OffsetsDB, which copies the public registries. About 10 MB on first use.
Needs pandas and pyarrow. N2O is converted to CO2e at 265 (AR5, 100 years). Credits stay in the CO2e tonnes the registry issued.
"""
import io
import os
import sys
import urllib.request
import zipfile

import pandas as pd

cache = sys.argv[1]
os.makedirs(cache, exist_ok=True)
STEWI = "https://dmap-data-commons-ord.s3.amazonaws.com/stewi"
OFFSETS = "https://carbonplan-offsets-db.s3.us-west-2.amazonaws.com/production/latest/offsets-db.csv.zip"
GWP = 265
PROJECTS = {  # registry project: EPA facility ID and process, matched by name and location
    "CAR639": (1002830, "V"), "CAR766": (1002275, "V"), "CAR768": (1004183, "V"), "CAR811": (1005502, "V"), "CAR839": (1003489, "V"), "CAR1027": (1005502, "V"),
    "CAR1335": (1002170, "V"), "CAR1624": (1004962, "V"), "CAR2060": (1006100, "V"), "CAR1480": (1004962, "E")}
CF = [1002301, 1004183, 1002275, 1006005, 1005788]  # CF Industries sites, including Terra International (Oklahoma)


def fetch(url):
    path = os.path.join(cache, url.split("/", 3)[-1].replace("/", "_"))
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)
    return path


flows, sites = [], None
for year in range(2011, 2024):
    version = "v1.2.0_d850466" if year >= 2022 else "v1.1.0_084a311"
    flows.append(pd.read_parquet(fetch(f"{STEWI}/flowbyprocess/GHGRP_{year}_{version}.parquet")).assign(year=year))
    s = pd.read_parquet(fetch(f"{STEWI}/facility/GHGRP_{year}_{version}.parquet"))[["FacilityID", "FacilityName", "City", "State"]]
    s.index = s.FacilityID.astype(int)
    sites = s if sites is None else s.combine_first(sites)
d = pd.concat(flows)
d["FacilityID"] = d.FacilityID.astype(int)
d["t"] = d.FlowAmount / 1000
n2o = d[(d.FlowName == "Nitrous Oxide") & d.Process.isin(["V", "E"])].pivot_table(index=["Process", "FacilityID"], columns="year", values="t", aggfunc="sum")

z = zipfile.ZipFile(io.BytesIO(open(fetch(OFFSETS), "rb").read()))
c = pd.read_csv(z.open("credits.csv"), usecols=["project_id", "quantity", "transaction_type", "transaction_date", "vintage"])
c = c[(c.transaction_type == "issuance") & c.project_id.isin(PROJECTS)].copy()
c["FacilityID"] = c.project_id.map(lambda p: PROJECTS[p][0])
c["Process"] = c.project_id.map(lambda p: PROJECTS[p][1])
credits = c.pivot_table(index=["Process", "FacilityID"], columns="vintage", values="quantity", aggfunc="sum")

out = n2o.stack().rename("n2o_t").to_frame().join(credits.rename_axis(columns="year").stack().rename("credits_tco2e"), how="outer").reset_index()
out["process"] = out.Process.map({"V": "nitric acid", "E": "adipic acid"})
for k in ["FacilityName", "City", "State"]:
    out[k] = out.FacilityID.map(sites[k])
if len(sys.argv) > 2:
    out[["process", "FacilityID", "FacilityName", "City", "State", "year", "n2o_t", "credits_tco2e"]].round(1).to_csv(sys.argv[2], index=False)

pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 100, "display.max_colwidth", 60)
v = n2o.loc["V"]
total = n2o.groupby(level=0).sum() * GWP / 1e6
print("Reported N2O, Mt CO2e\n", total.round(2).to_string())
print("\nCredits by year of reduction, Mt CO2e\n", (credits.groupby(level=0).sum() / 1e6).round(2).to_string())
print("\nBy project\n", (c.pivot_table(index="project_id", columns="vintage", values="quantity", aggfunc="sum") / 1e6).round(2).to_string())
y = 2023
print(f"\n{y}: reported {total[y].sum():.2f} Mt; credited reductions {credits[y].sum() / 1e6:.2f} Mt, of which nitric {credits.loc['V', y].sum() / 1e6:.2f}; "
      f"without them {100 * credits[y].sum() / 1e6 / total[y].sum():.0f}% higher; CF Industries' share of nitric {v.loc[CF, y].sum() / v[y].sum():.0%} ({v.loc[CF, y].sum() * GWP / 1e6:.2f} Mt)")
top = v[y].sort_values(ascending=False).head(12)
print("\nLargest nitric acid sources, 2023, Mt CO2e\n", pd.DataFrame({"site": sites.FacilityName.reindex(top.index), "state": sites.State.reindex(top.index), "mt": (top * GWP / 1e6).round(2), "2022": (v.loc[top.index, 2022] * GWP / 1e6).round(2)}).to_string())

g = d[(d.FlowName == "Carbon Dioxide") & (d.Process == "G")].pivot_table(index="FacilityID", columns="year", values="t", aggfunc="sum")
after = list(range(2014, 2024))
a, b = v.loc[1002275, [2011, 2012]].mean(), v.loc[1002275, after]
print(f"\nVerdigris: N2O {a:.0f} t a year in 2011-12, {b.mean():.0f} in 2014-23 ({b.mean() / a - 1:+.0%}), lowest and highest year {b.min():.0f}-{b.max():.0f}, {(b > v.loc[1002275, [2011, 2012]].max()).sum()} of 10 years above 2011-12;"
      f" ammonia-plant CO2 {g.loc[1002275, [2011, 2012]].mean() / 1e3:.0f} and {g.loc[1002275, after].mean() / 1e3:.0f} kt")
never = [i for i in v.index if i not in {f for f, p in PROJECTS.values() if p == "V"} and v.loc[i].notna().all()]
print(f"{len(never)} plants that never had credits: {v.loc[never, [2011, 2012]].sum().mean():.0f} t a year in 2011-12, {v.loc[never, after].sum().mean():.0f} in 2014-23")
big = [i for i in n2o.loc["V"].index if i not in {f for f, p in PROJECTS.values() if p == "V"} and v.loc[i, [2011, 2012]].mean() >= 400]
change = (v.loc[big, after].mean(axis=1) / v.loc[big, [2011, 2012]].mean(axis=1) - 1).sort_values()
print(f"Same change at the {len(big)} never-credited plants above 400 t a year: median {change.median():+.0%}, largest {change.max():+.0%}")
for f, name in [(1003489, "Geismar"), (1006100, "Louisiana, Missouri"), (1002170, "Coffeyville")]:
    print(name, v.loc[f].round(0).astype(int).to_dict(), "credits", credits.loc[("V", f)].dropna().round(0).astype(int).to_dict())
