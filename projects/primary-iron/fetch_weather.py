#!/usr/bin/env python3
"""
Download and verify 5-year (2021-01-01 to 2025-12-31, 43,824 hours) real ERA5
hourly solar & wind weather records from Open-Meteo Archive API for 7 global
ironmaking/renewable coordinates.

Raw JSON caches are stored outside the git deliverable folder at:
  workspace/agy/primary_iron/weather_cache/<site>.json
SHA-256 hashes and exact row counts are recorded in manifest.json.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Dict, List

SITES: List[Dict] = [
    {"id": "pilbara",    "region": "Australia-Pilbara",     "lat": -22.30, "lon": 118.60, "role": "ore+RE"},
    {"id": "odisha",     "region": "India-Odisha",          "lat":  21.90, "lon":  85.40, "role": "ore"},
    {"id": "gujarat",    "region": "India-Gujarat-Kutch",   "lat":  23.20, "lon":  69.70, "role": "RE"},
    {"id": "bahia",      "region": "Brazil-Bahia",          "lat": -10.00, "lon": -41.00, "role": "RE+ore_hub"},
    {"id": "sweden_se1", "region": "Sweden-SE1-Lulea",      "lat":  65.83, "lon":  21.69, "role": "ore+RE"},
    {"id": "west_texas", "region": "US-West-Texas-Permian", "lat":  31.80, "lon": -102.40, "role": "RE+salt"},
    {"id": "pohang",     "region": "Korea-Pohang",          "lat":  36.02, "lon":  129.37, "role": "importer"},
]

START_DATE = "2021-01-01"
END_DATE = "2025-12-31"
EXPECTED_HOURS = (365 * 5 + 1) * 24  # 2024 is leap year => 43,824 hours

CACHE_DIR = (
    Path(__file__).resolve().parents[2]
    / "workspace"
    / "agy"
    / "primary_iron"
    / "weather_cache"
)


def fetch_site(site: Dict) -> Dict:
    out_path = CACHE_DIR / f"{site['id']}.json"
    if out_path.exists() and out_path.stat().st_size > 100_000:
        data = json.loads(out_path.read_text(encoding="utf-8"))
        n = len(data["hourly"]["time"])
        if n == EXPECTED_HOURS:
            raw = out_path.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            print(f"  [CACHE HIT] {site['id']:12s}: {n} hrs, sha256={sha[:12]}...")
            return {"id": site["id"], "hours": n, "sha256": sha, "bytes": len(raw), "cached": True}

    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={site['lat']}&longitude={site['lon']}"
        f"&start_date={START_DATE}&end_date={END_DATE}"
        "&hourly=shortwave_radiation,direct_radiation,diffuse_radiation,wind_speed_100m,temperature_2m"
        "&wind_speed_unit=ms&timezone=UTC"
    )
    last_err = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "RGW-primary-iron/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
            data = json.loads(raw.decode("utf-8"))
            hourly = data["hourly"]
            n = len(hourly["time"])
            assert n == EXPECTED_HOURS, f"{site['id']} got {n} hours, expected {EXPECTED_HOURS}"
            for var in ("shortwave_radiation", "direct_radiation", "diffuse_radiation", "wind_speed_100m", "temperature_2m"):
                vals = hourly[var]
                nulls = sum(1 for v in vals if v is None)
                assert nulls == 0, f"{site['id']} {var} has {nulls} nulls"
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(raw)
            sha = hashlib.sha256(raw).hexdigest()
            print(f"  [FETCHED]   {site['id']:12s}: {n} hrs, {len(raw)/1e6:.2f} MB, sha256={sha[:12]}...")
            return {"id": site["id"], "hours": n, "sha256": sha, "bytes": len(raw), "cached": False, "url": url}
        except Exception as e:
            last_err = e
            print(f"  [RETRY {attempt+1}] {site['id']}: {e}", file=sys.stderr)
            time.sleep(2.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {site['id']}: {last_err}")


def main() -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {"start_date": START_DATE, "end_date": END_DATE, "expected_hours": EXPECTED_HOURS, "sites": []}
    print(f"Fetching 5-year ERA5 hourly data ({EXPECTED_HOURS} hrs/site) into {CACHE_DIR} ...")
    for site in SITES:
        info = fetch_site(site)
        info.update({"region": site["region"], "lat": site["lat"], "lon": site["lon"], "role": site["role"]})
        manifest["sites"].append(info)
        time.sleep(0.5)
    (CACHE_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Done. Manifest saved with {len(manifest['sites'])} verified sites.")


if __name__ == "__main__":
    main()
