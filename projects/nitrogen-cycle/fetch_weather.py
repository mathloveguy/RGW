"""Fetch/cache hourly Open-Meteo ERA5 solar & 100 m wind profiles for the 7
global industrial sites used across primary-iron, primary-cement, and
nitrogen-cycle, and write a verified SHA-256 weather manifest.

Stores raw JSON caches in workspace/agy/nitrogen_cycle/weather_cache/ (never
inside projects/) and writes projects/nitrogen-cycle/data/weather_manifest.csv.
Reuses /tmp/primary_cement_weather/<site>_2023.json when present to avoid
redundant downloads. Also fetches 5-year 2021-2025 (43,824 h) traces for
pilbara and sweden_se1 for multi-year drought validation.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "workspace" / "agy" / "nitrogen_cycle" / "weather_cache"
TMP_CEMENT_DIR = Path("/tmp/primary_cement_weather")
MANIFEST_PATH = Path(__file__).parent / "data" / "weather_manifest.csv"

SITES: dict[str, tuple[float, float]] = {
    "pilbara": (-21.18, 119.75),
    "odisha": (21.93, 85.40),
    "gujarat": (23.24, 69.67),
    "bahia": (-12.50, -42.50),
    "sweden_se1": (65.58, 22.15),
    "west_texas": (31.85, -102.37),
    "pohang": (36.02, 129.37),
}

MULTI_YEAR_SITES = ("pilbara", "sweden_se1")


def json_to_cf(data: dict) -> tuple[np.ndarray, np.ndarray, int]:
    """Convert Open-Meteo hourly JSON to (pv_cf, wind_cf, n_nulls) uniformly.

    Identical transfer functions across all 7 sites (zero per-site fudge factors):
      - PV: GHI / 1000 * 0.88 system PR, clipped to [0, 1]
      - Wind: IEC Class III 135 m hub (shear alpha=0.14 from 100 m),
        cut-in 2.5 m/s, rated 9.5 m/s, cut-out 25.0 m/s, 10% wake/avail loss.
    """
    ghi_raw = data["hourly"]["shortwave_radiation"]
    w100_raw = data["hourly"]["wind_speed_100m"]
    n_null = sum(1 for v in ghi_raw if v is None) + sum(1 for v in w100_raw if v is None)
    ghi = np.array([0.0 if v is None else float(v) for v in ghi_raw], dtype=np.float64)
    w100 = np.array([0.0 if v is None else float(v) for v in w100_raw], dtype=np.float64)
    pv = np.clip((ghi / 1000.0) * 0.88, 0.0, 1.0)
    v = w100 * (135.0 / 100.0) ** 0.14
    wd = np.zeros_like(v)
    ramp = (v >= 2.5) & (v < 9.5)
    wd[ramp] = ((v[ramp] - 2.5) / (9.5 - 2.5)) ** 3
    rated = (v >= 9.5) & (v <= 25.0)
    wd[rated] = 1.0
    wd *= 0.90
    return pv, wd, n_null


def _fetch(lat: float, lon: float, start_date: str, end_date: str, dst: Path) -> None:
    url = (
        f"https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={lat}&longitude={lon}&start_date={start_date}&end_date={end_date}"
        f"&hourly=shortwave_radiation,wind_speed_100m&wind_speed_unit=ms&timezone=UTC"
    )
    with urllib.request.urlopen(url, timeout=60) as resp:
        raw = resp.read()
    dst.write_bytes(raw)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def run_all() -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    # 1. Single-year 2023 profiles for all 7 sites
    for site, (lat, lon) in SITES.items():
        dst = CACHE_DIR / f"{site}_2023.json"
        if not dst.exists():
            src_tmp = TMP_CEMENT_DIR / f"{site}_2023.json"
            if src_tmp.exists():
                shutil.copy2(src_tmp, dst)
                print(f"[CACHE] Reused {src_tmp} -> {dst.name}")
            else:
                _fetch(lat, lon, "2023-01-01", "2023-12-31", dst)
                print(f"[FETCH] Downloaded {dst.name}")
        data = json.loads(dst.read_text())
        pv, wd, n_null = json_to_cf(data)
        sha = _sha256(dst)
        rows.append({
            "site": site,
            "window": "2023",
            "lat": lat,
            "lon": lon,
            "hours": len(pv),
            "nulls": n_null,
            "mean_pv_cf": round(float(np.mean(pv)), 4),
            "mean_wind_cf": round(float(np.mean(wd)), 4),
            "sha256": sha,
            "file": dst.name,
        })
        print(f"  {site:10s} 2023: {len(pv)} h, nulls={n_null}, PV_CF={np.mean(pv):.3f}, WD_CF={np.mean(wd):.3f}")

    # 2. 5-year 2021-2025 profiles for Pilbara and Sweden SE1 (multi-year drought validation)
    for site in MULTI_YEAR_SITES:
        lat, lon = SITES[site]
        dst = CACHE_DIR / f"{site}_2021_2025.json"
        if not dst.exists():
            _fetch(lat, lon, "2021-01-01", "2025-12-31", dst)
            print(f"[FETCH] Downloaded {dst.name}")
        data = json.loads(dst.read_text())
        pv, wd, n_null = json_to_cf(data)
        sha = _sha256(dst)
        rows.append({
            "site": site,
            "window": "2021_2025",
            "lat": lat,
            "lon": lon,
            "hours": len(pv),
            "nulls": n_null,
            "mean_pv_cf": round(float(np.mean(pv)), 4),
            "mean_wind_cf": round(float(np.mean(wd)), 4),
            "sha256": sha,
            "file": dst.name,
        })
        print(f"  {site:10s} 21-25: {len(pv)} h, nulls={n_null}, PV_CF={np.mean(pv):.3f}, WD_CF={np.mean(wd):.3f}")

    with MANIFEST_PATH.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {MANIFEST_PATH} ({len(rows)} entries)")


if __name__ == "__main__":
    run_all()
