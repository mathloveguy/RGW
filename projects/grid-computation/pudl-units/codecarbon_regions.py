"""Compare CodeCarbon's Google Cloud table with Google's published regional grid intensities.

Usage: python codecarbon_regions.py CODECARBON_CLONE GOOGLE_DIR [OUTPUT_CSV]

GOOGLE_DIR holds 2023.csv, 2024.csv and 2025.csv from data/yearly in
https://github.com/GoogleCloudPlatform/region-carbon-info
With OUTPUT_CSV, also write the table refreshed to the 2025 edition.
"""
import sys
import pandas as pd

clone, google = sys.argv[1:3]
path = f"{clone}/codecarbon/data/cloud/impact.csv"
table = pd.read_csv(path, encoding="utf-8-sig", keep_default_na=False)
now = table.set_index("region").impact.astype(float)
editions = {}
for year in (2023, 2024, 2025):
    d = pd.read_csv(f"{google}/{year}.csv")
    col = next(c for c in d.columns if "intensity" in c.lower())
    editions[year] = pd.to_numeric(d.set_index(d.columns[0])[col], errors="coerce").dropna()

both = pd.DataFrame(editions).join(now.rename("codecarbon"), how="inner").dropna()
print(f"{len(both)} regions in both; equal to the rounded value of:",
      {y: int((both[y].round() == both.codecarbon).sum()) for y in editions})
print("Only in CodeCarbon:", sorted(set(now.index) - set(editions[2025].index)))
print("Only in Google's 2025 edition:", sorted(set(editions[2025].index) - set(now.index)))
for year in (2024, 2025):
    r = both.codecarbon / both[year]
    print(f"Against {year}: median ratio {r.median():.2f}, range {r.min():.2f} to {r.max():.2f}, "
          f"{int(((r - 1).abs() > .25).sum())} regions off by more than 25%")
both["ratio_2025"] = both.codecarbon / both[2025]
print(both.sort_values("ratio_2025").round(2).to_string())

if len(sys.argv) > 3:
    new = table.copy()
    new["region"] = new.region.replace({"me-cenrtal1": "me-central1"})
    new["impact"] = new.region.map(editions[2025]).round().astype(int)
    row = dict(table.iloc[0])
    extra = [("asia-southeast3", "Thailand", "THA", "Bangkok"), ("europe-north2", "Sweden", "SWE", "Stockholm"),
             ("northamerica-south1", "Mexico", "MEX", "Queretaro")]
    add = [{**row, "region": r, "country_name": c, "countryIsoCode": i, "city": t,
            "impact": int(round(editions[2025][r]))} for r, c, i, t in extra]
    new = pd.concat([new, pd.DataFrame(add)], ignore_index=True)
    new.to_csv(sys.argv[3], index=False, encoding="utf-8-sig", lineterminator="\n")
