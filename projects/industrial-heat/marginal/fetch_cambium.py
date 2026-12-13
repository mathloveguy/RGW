"""Fetch public hourly Cambium 2023 series used by storage.py.

The endpoint and parameters are the ones REopt.jl uses for Cambium (src/core/
electric_utility.jl, function cambium_profile). One representative coordinate
selects each of the 18 GEA regions; the API returns the region it matched.
Only the hourly values are kept, so the cache can be rebuilt and compared
with the SHA-256 digests in cambium_manifest.csv.

Run from the repository root:
    python3 projects/industrial-heat/marginal/fetch_cambium.py --cache /some/cache/dir
Other scenarios use their API names, e.g. --scenario "High renewable energy
cost" --years 2030 2035 --metrics energy_cost_enduse srmer_co2e lrmer_co2e.
"""
import argparse
import csv
import hashlib
import json
import ssl
import time
from concurrent.futures import ThreadPoolExecutor
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

URL = "https://scenarioviewer.nlr.gov/api/get-levelized/"
PROJECT = "0f92fe57-3365-428a-8fe8-0afc326b3b43"  # Cambium 2023
REGIONS = {  # GEA region: (latitude, longitude) of a city inside it
    "CAISO": (36.74, -119.79), "ERCOT": (32.78, -96.80),
    "FRCC": (28.54, -81.38), "ISONE": (42.36, -71.06),
    "MISO Central": (39.77, -86.16), "MISO North": (44.98, -93.27),
    "MISO South": (30.45, -91.15), "NYISO": (42.65, -73.75),
    "Northern Grid East": (43.62, -116.20),
    "Northern Grid South": (40.76, -111.89),
    "Northern Grid West": (47.61, -122.33), "PJM East": (39.95, -75.17),
    "PJM West": (41.88, -87.63), "SERTP": (33.75, -84.39),
    "SPP North": (41.26, -95.94), "SPP South": (35.47, -97.52),
    "West Connect North": (39.74, -104.99),
    "West Connect South": (33.45, -112.07),
}
YEARS = (2025, 2030, 2035)
METRICS = ("energy_cost_enduse", "srmer_co2e", "lrmer_co2e", "aer_load_co2e")
MID = "Mid-case"


def manifest(scenario=MID):
    tail = "" if scenario == MID else "_" + slug(scenario)
    return Path(__file__).with_name(f"cambium_manifest{tail}.csv")


def slug(scenario):
    return "".join(c if c.isalnum() else "_" for c in scenario).strip("_")


def context():
    """Use certifi's CA bundle when present (python.org builds lack one)."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def key(region, year, metric, scenario=MID):
    head = "" if scenario == MID else slug(scenario) + "__"
    return f"{head}{region.replace(' ', '_')}_{year}_{metric}.json"


def digest(values):
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def fetch(region, year, metric, scenario=MID):
    lat, lon = REGIONS[region]
    query = {
        "project_uuid": PROJECT, "scenario": scenario,
        "location_type": "GEA Regions 2023",
        "latitude": f"{lat:.3f}", "longitude": f"{lon:.3f}",
        "start_year": str(year), "lifetime": "1", "discount_rate": "0.0",
        "time_type": "hourly", "metric_col": metric,
        # The 2012 weather year is shared by prices and emissions, so no
        # smoothing keeps the two series aligned hour by hour.
        "smoothing_method": "none", "gwp": "100yrAR6",
        "grid_level": "enduse", "ems_mass_units": "kg",
    }
    for attempt in range(6):  # back off politely if rate limited
        try:
            with urllib.request.urlopen(
                    URL + "?" + urllib.parse.urlencode(query), timeout=120,
                    context=context()) as r:
                message = json.load(r)["message"]
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            time.sleep(30 * (attempt + 1))
    if (message["location"] != region or message["scenario"] != scenario
            or len(message["values"]) != 8760):
        raise ValueError(f"unexpected reply for {region} {year} {metric}")
    return [float(v) for v in message["values"]]


def load(cache, region, year, metric, scenario=MID):
    path = Path(cache) / key(region, year, metric, scenario)
    values = json.loads(path.read_text())
    if len(values) != 8760:
        raise ValueError("cached series must have 8760 hours")
    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", required=True)
    parser.add_argument("--delay", type=float, default=0.3)
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--scenario", default=MID)
    parser.add_argument("--years", nargs="*", type=int, default=list(YEARS))
    parser.add_argument("--metrics", nargs="*", default=list(METRICS))
    args = parser.parse_args()
    cache = Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)
    jobs = [(r, y, m) for r in REGIONS for y in args.years for m in args.metrics]

    def get(job):
        path = cache / key(*job, args.scenario)
        if not path.exists():
            part = path.with_suffix(".part")
            part.write_text(json.dumps(fetch(*job, args.scenario)))
            part.replace(path)
            time.sleep(args.delay)

    with ThreadPoolExecutor(args.threads) as pool:
        list(pool.map(get, jobs))
    # Merge into the existing manifest so a partial fetch keeps the other rows.
    out = manifest(args.scenario)
    known = {}
    if out.exists():
        with out.open(newline="") as f:
            for r in csv.DictReader(f):
                known[(r["region"], r["year"], r["metric"])] = r["sha256_of_json_values"]
    changed = 0
    for job in jobs:
        k = (job[0], str(job[1]), job[2])
        new = digest(load(cache, *job, args.scenario))
        if k in known and known[k] != new:
            print(f"digest differs from the manifest: {k}")
            changed += 1
        known[k] = new
    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("region", "year", "metric", "sha256_of_json_values"))
        w.writerows((*k, v) for k, v in known.items())
    print(f"{len(jobs)} series in {cache}; {changed} digests changed; "
          f"{len(known)} rows in {out.name}")


if __name__ == "__main__":
    main()
