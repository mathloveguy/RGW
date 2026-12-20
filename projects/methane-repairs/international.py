#!/usr/bin/env python3
"""International / non-U.S. Tanager persistence, concentration, and registry audit.

Tests whether the U.S. findings in RECORDS.md and ABATEMENT.md generalize outside the
United States, using:
  1. Carbon Mapper public global Tanager-1 CH4 plume catalog (plume-csv; Data by Carbon
     Mapper, non-commercial terms) — global, U.S. vs non-U.S., regional, and
     leave-one-country-out checks on the Coal + Landfill recurring post-d0 flux share.
  2. Exact rotated STAC swath polygons (l2b-ch4-mfa-v3..v3g, cloud < 25%, d0 <= 2026-08-31,
     end <= 2026-11-11 — matching triage.py and records.py) across 21 compact non-U.S.
     benchmark boxes spanning Australia, Poland, China, Russia, Kazakhstan, India, Brazil,
     Spain, Mexico, Argentina, South Africa, Turkmenistan, Algeria, and Venezuela.
  3. Climate TRACE v6 public asset registries (CC BY 4.0) for coal-mining (Underground vs
     Surface) and solid-waste-disposal (Dumpsite vs Controlled Dumpsite vs Sanitary Landfill)
     with 20-trial shifted-coordinate controls (50 km coal, 5.5 km landfill).

Outputs aggregate statistics only (zero coordinates, operator names, or facility names).
Invoke with `python3 -B projects/methane-repairs/international.py --data-dir <CACHE_DIR>`.
"""

import argparse
import csv
import json
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import requests
from scipy.stats import fisher_exact

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import recurrence as rec  # noqa: E402

GLOBAL_PLUMES_URL = (
    "https://api.carbonmapper.org/api/v1/catalog/plume-csv"
    "?plume_gas=CH4&instrument=tan&limit=50000"
)
STAC_SEARCH_URL = "https://api.carbonmapper.org/api/v1/stac/search"
STAC_COLS = (
    "l2b-ch4-mfa-v3", "l2b-ch4-mfa-v3a", "l2b-ch4-mfa-v3b", "l2b-ch4-mfa-v3c",
    "l2b-ch4-mfa-v3d", "l2b-ch4-mfa-v3e", "l2b-ch4-mfa-v3f", "l2b-ch4-mfa-v3g",
)
CT_ASSETS_URL = "https://api.climatetrace.org/v6/assets"

# 21 compact non-U.S. regional boxes: [west, south, east, north] -> primary label
INTL_BOXES = {
    "aus_bowen":     ([147.3, -24.5, 149.8, -20.5], "Coal Mining (1B1a)", "AUS"),
    "aus_nsw":       ([150.0, -34.8, 152.0, -31.8], "Coal Mining (1B1a)", "AUS"),
    "aus_melb":      ([144.3, -38.3, 145.6, -37.2], "Solid Waste (6A)", "AUS"),
    "pol_silesia":   ([18.0, 49.7, 20.0, 50.6],     "Coal Mining (1B1a)", "POL"),
    "chn_shanxi":    ([111.5, 35.2, 114.5, 39.2],   "Coal Mining (1B1a)", "CHN"),
    "rus_kuzbass":   ([85.5, 53.0, 89.0, 55.5],     "Coal Mining (1B1a)", "RUS"),
    "kaz_karaganda": ([72.0, 49.4, 74.5, 50.5],     "Coal Mining (1B1a)", "KAZ"),
    "ind_delhi":     ([76.7, 28.1, 77.7, 29.0],     "Solid Waste (6A)", "IND"),
    "ind_mumbai":    ([72.6, 18.7, 73.5, 19.5],     "Solid Waste (6A)", "IND"),
    "bra_sp":        ([-47.2, -24.0, -45.8, -22.8], "Solid Waste (6A)", "BRA"),
    "bra_rio":       ([-44.0, -23.1, -42.8, -22.2], "Solid Waste (6A)", "BRA"),
    "esp_madrid":    ([-4.3, 39.8, -3.0, 40.9],     "Solid Waste (6A)", "ESP"),
    "mex_cdmx":      ([-99.6, 19.0, -98.6, 20.0],   "Solid Waste (6A)", "MEX"),
    "arg_baires":    ([-59.0, -35.1, -57.9, -34.2], "Solid Waste (6A)", "ARG"),
    "zaf_gauteng":   ([27.5, -26.7, 28.6, -25.6],   "Solid Waste (6A)", "ZAF"),
    "tkm_west":      ([52.5, 38.0, 55.5, 41.0],     "Oil & Gas (1B2)", "TKM"),
    "dza_hassi":     ([5.0, 31.0, 7.2, 32.8],       "Oil & Gas (1B2)", "DZA"),
    "kaz_mangystau": ([51.0, 43.0, 54.0, 46.5],     "Oil & Gas (1B2)", "KAZ"),
    "ven_east":      ([-65.0, 8.3, -62.5, 10.6],    "Oil & Gas (1B2)", "VEN"),
    "ind_assam":     ([94.5, 26.8, 96.5, 28.0],     "Oil & Gas (1B2)", "IND"),
    "ind_gujarat":   ([71.5, 21.0, 73.8, 24.0],     "Oil & Gas (1B2)", "IND"),
}

FAC_RADIUS_M = {
    "Coal Mining (1B1a)": 15000.0,
    "Solid Waste (6A)": 2000.0,
    "Oil & Gas (1B2)": 500.0,
}

CT_QUERIES = [
    ("AUS", "coal-mining"), ("POL", "coal-mining"), ("CHN", "coal-mining"),
    ("RUS", "coal-mining"), ("KAZ", "coal-mining"), ("ZAF", "coal-mining"),
    ("IND", "solid-waste-disposal"), ("BRA", "solid-waste-disposal"),
    ("ESP", "solid-waste-disposal"), ("MEX", "solid-waste-disposal"),
    ("ARG", "solid-waste-disposal"), ("ZAF", "solid-waste-disposal"),
    ("AUS", "solid-waste-disposal"),
]

US_RECORDS_REF = {
    "1B1a_150m": 41 / 61,
    "6A_150m": 71 / 321,
    "6A_2km": 84 / 107,
    "1B2_150m": 111 / 922,
    "1B2_permian_150m": 81 / 700,
    "1B2_permian_2km": 89 / 489,
}

EU27 = {
    "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia",
    "Czech Republic", "Denmark", "Estonia", "Finland", "France", "Germany",
    "Greece", "Hungary", "Ireland", "Italy", "Latvia", "Lithuania",
    "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal", "Romania",
    "Slovakia", "Slovenia", "Spain", "Sweden",
}
LATAM = {
    "Brazil", "Mexico", "Argentina", "Venezuela", "Chile", "Peru", "Colombia",
    "Ecuador", "Bolivia", "Paraguay", "Uruguay", "Cuba", "Dominican Republic",
    "Guatemala", "Honduras", "El Salvador", "Nicaragua", "Costa Rica", "Panama",
    "Trinidad and Tobago",
}
MENA = {
    "Algeria", "Iran", "Egypt", "Syria", "Iraq", "Saudi Arabia", "Libya",
    "Oman", "Kuwait", "United Arab Emirates", "Qatar", "Bahrain", "Yemen",
    "Jordan", "Israel", "Tunisia", "Morocco", "Lebanon", "Türkiye",
}
SOUTH_ASIA = {"India", "Pakistan", "Bangladesh", "Sri Lanka", "Nepal"}
CASPIAN_EX_TKM = {"Russia", "Kazakhstan", "Uzbekistan", "Azerbaijan", "Ukraine"}


def hav_km(la1: float, lo1: float, la2: float, lo2: float) -> float:
    r = 6371.0088
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = math.radians(la2 - la1), math.radians(lo2 - lo1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1.0 + z * z / n
    ctr = (p + z * z / (2.0 * n)) / den
    hw = (z / den) * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n))
    return (max(0.0, ctr - hw), min(1.0, ctr + hw))


def region_of(country: str) -> str:
    if country == "United States":
        return "United States"
    if country == "People's Republic of China":
        return "China"
    if country == "Turkmenistan":
        return "Turkmenistan"
    if country in CASPIAN_EX_TKM:
        return "Russia & Caspian (ex-TKM)"
    if country in SOUTH_ASIA:
        return "South Asia"
    if country in LATAM:
        return "Latin America"
    if country == "Australia":
        return "Australia"
    if country in EU27:
        return "EU-27"
    if country in MENA:
        return "MENA (incl. Türkiye)"
    if country == "South Africa":
        return "South Africa"
    return "Rest of World"


def fetch_missing(data_dir: Path):
    data_dir.mkdir(parents=True, exist_ok=True)
    hdr = {"User-Agent": "Mozilla/5.0"}

    gp = data_dir / "cm_tan_global_plumes.csv"
    if not gp.exists():
        r = requests.get(GLOBAL_PLUMES_URL, headers=hdr, timeout=120)
        r.raise_for_status()
        gp.write_bytes(r.content)

    stac_dir = data_dir / "intl_stac"
    stac_dir.mkdir(parents=True, exist_ok=True)
    for name, (bbox, _, _) in INTL_BOXES.items():
        dest = stac_dir / f"{name}_scenes.json"
        if dest.exists():
            continue
        feats = []
        for col in STAC_COLS:
            url = STAC_SEARCH_URL
            body = {"collections": [col], "bbox": bbox, "datetime": "2024-08-01/2026-11-30", "limit": 100}
            method = "POST"
            while url:
                r = requests.post(url, json=body, timeout=60) if method == "POST" else requests.get(url, timeout=60)
                r.raise_for_status()
                j = r.json()
                for f in j.get("features", []):
                    if str(f.get("properties", {}).get("platform", "")).startswith("tan"):
                        feats.append({
                            "id": f["id"],
                            "collection": f.get("collection", col),
                            "geometry": f["geometry"],
                            "properties": {
                                "datetime": f["properties"].get("datetime"),
                                "platform": f["properties"].get("platform"),
                                "cm:scene:cloud_cover_pct": f["properties"].get("cm:scene:cloud_cover_pct"),
                                "cm:pod": f["properties"].get("cm:pod"),
                                "updated": f["properties"].get("updated"),
                            },
                        })
                nxts = [lk for lk in j.get("links", []) if lk.get("rel") == "next"]
                if nxts:
                    url = nxts[0]["href"]
                    method = nxts[0].get("method", "GET").upper()
                    body = nxts[0].get("body") if method == "POST" else None
                else:
                    url = None
        dest.write_text(json.dumps({"features": feats}))

    ct_dir = data_dir / "climatetrace"
    ct_dir.mkdir(parents=True, exist_ok=True)
    for cc, sub in CT_QUERIES:
        dest = ct_dir / f"{cc}_{sub}.json"
        if dest.exists():
            continue
        all_a, offset = [], 0
        while True:
            r = requests.get(
                CT_ASSETS_URL,
                params={"countries": cc, "subsectors": sub, "limit": 1000, "offset": offset},
                timeout=30,
            )
            r.raise_for_status()
            b = r.json().get("assets", [])
            all_a.extend(
                {
                    "Id": a.get("Id"),
                    "AssetType": a.get("AssetType"),
                    "Centroid": a.get("Centroid"),
                    "Country": a.get("Country"),
                    "Sector": a.get("Sector"),
                }
                for a in b
            )
            if len(b) < 1000 or offset >= 5000:
                break
            offset += 1000
        dest.write_text(json.dumps(all_a))


def cluster_points(rows: list[dict], radius_m: float, impute_map=None) -> list[dict]:
    """Greedy deterministic spatial clustering within sector (daily max emission)."""
    by_sec = defaultdict(list)
    for r in rows:
        sec = r["ipcc_sector"] or "Unclassified"
        d = r["datetime"][:10]
        q_raw = float(r["emission_auto"]) if r["emission_auto"] else 0.0
        q = q_raw if q_raw > 0.0 else (impute_map.get(sec, 0.0) if impute_map else 0.0)
        by_sec[sec].append((d, float(r["plume_latitude"]), float(r["plume_longitude"]), q, r["country"], r["plume_id"]))

    clusters = []
    cell = max(0.05, radius_m / 111000.0 * 1.5)
    for sec, pts in sorted(by_sec.items()):
        pts.sort()
        srcs = []
        grid = defaultdict(list)
        for d, lat, lon, q, cn, pid in pts:
            gx, gy = int(math.floor(lon / cell)), int(math.floor(lat / cell))
            dxm = max(1, int(math.ceil(1.0 / max(0.15, math.cos(math.radians(lat))))))
            near = []
            for dx in range(-dxm, dxm + 1):
                for dy in (-1, 0, 1):
                    for idx in grid.get((gx + dx, gy + dy), ()):
                        dm = hav_km(lat, lon, srcs[idx]["lat"], srcs[idx]["lon"]) * 1000.0
                        if dm <= radius_m:
                            near.append((dm, idx))
            if not near:
                idx = len(srcs)
                srcs.append({
                    "sec": sec, "country": cn, "lat": lat, "lon": lon,
                    "em_by_day": defaultdict(float), "pids": [],
                })
                grid[(gx, gy)].append(idx)
            else:
                idx = min(near)[1]
            srcs[idx]["em_by_day"][d] = max(srcs[idx]["em_by_day"][d], q)
            srcs[idx]["pids"].append(pid)
        clusters.extend(srcs)
    return clusters


def hier_cluster(rows: list[dict], fac_rad_map: dict, default_rad: float = 500.0, impute_map=None) -> list[dict]:
    """Two-stage hierarchical clustering: 150 m (daily max) -> facility radius (daily sum)."""
    pts150 = cluster_points(rows, 150.0, impute_map=impute_map)
    by_sec = defaultdict(list)
    for p in pts150:
        by_sec[p["sec"]].append(p)

    facs = []
    for sec, plist in sorted(by_sec.items()):
        rad_m = fac_rad_map.get(sec, default_rad)
        cell = max(0.05, rad_m / 111000.0 * 1.5)
        plist.sort(key=lambda x: (min(x["em_by_day"]), x["lat"], x["lon"]))
        groups = []
        grid = defaultdict(list)
        for p in plist:
            gx, gy = int(math.floor(p["lon"] / cell)), int(math.floor(p["lat"] / cell))
            dxm = max(1, int(math.ceil(1.0 / max(0.15, math.cos(math.radians(p["lat"]))))))
            near = []
            for dx in range(-dxm, dxm + 1):
                for dy in (-1, 0, 1):
                    for idx in grid.get((gx + dx, gy + dy), ()):
                        dm = hav_km(p["lat"], p["lon"], groups[idx]["lat"], groups[idx]["lon"]) * 1000.0
                        if dm <= rad_m:
                            near.append((dm, idx))
            if not near:
                idx = len(groups)
                groups.append({
                    "sec": sec, "country": p["country"], "lat": p["lat"], "lon": p["lon"],
                    "em_by_day": defaultdict(float), "n150": 0,
                })
                grid[(gx, gy)].append(idx)
            else:
                idx = min(near)[1]
            groups[idx]["n150"] += 1
            for d, q in p["em_by_day"].items():
                groups[idx]["em_by_day"][d] += q
        facs.extend(groups)
    return facs


def flux_summary(clusters: list[dict]) -> dict:
    post = defaultdict(float)
    tot = defaultdict(float)
    n_rec = Counter()
    n_all = Counter()
    n_det_days_rec = defaultdict(list)
    for c in clusters:
        days = sorted(c["em_by_day"])
        s = c["sec"]
        n_all[s] += 1
        d0 = days[0]
        for d in days:
            q = c["em_by_day"][d] / 1000.0  # kg/h -> t/h
            tot[s] += q
            if d > d0:
                post[s] += q
        if len(days) >= 2:
            n_rec[s] += 1
            n_det_days_rec[s].append(len(days))
    post_sum = sum(post.values())
    tot_sum = sum(tot.values())
    cl_post = post["Coal Mining (1B1a)"] + post["Solid Waste (6A)"]
    return {
        "post_sum": post_sum,
        "tot_sum": tot_sum,
        "post": dict(post),
        "tot": dict(tot),
        "n_all": dict(n_all),
        "n_rec": dict(n_rec),
        "cl_share": 100.0 * cl_post / post_sum if post_sum > 0 else 0.0,
        "coal_share": 100.0 * post["Coal Mining (1B1a)"] / post_sum if post_sum > 0 else 0.0,
        "lf_share": 100.0 * post["Solid Waste (6A)"] / post_sum if post_sum > 0 else 0.0,
        "og_share": 100.0 * post["Oil & Gas (1B2)"] / post_sum if post_sum > 0 else 0.0,
        "med_days_rec": {s: float(np.median(v)) for s, v in n_det_days_rec.items() if v},
    }


def load_scenes(stac_path: Path, end: date = date(2026, 11, 11)) -> list[tuple]:
    feats = rec.latest(json.loads(stac_path.read_text())["features"])
    scenes = []
    for f in feats:
        p = f["properties"]
        if not str(p.get("platform", "")).startswith("tan"):
            continue
        dt_str = (p.get("datetime") or "")[:10]
        if not dt_str:
            continue
        sd = date.fromisoformat(dt_str)
        if sd > end:
            continue
        rs = rec.rings(f["geometry"])
        if not rs:
            continue
        xs = [x for r in rs for x, _ in r]
        ys = [y for r in rs for _, y in r]
        cl = p.get("cm:scene:cloud_cover_pct")
        pod = (p.get("cm:pod") or {}).get("0.5")
        scenes.append((sd, 100.0 if cl is None else float(cl), pod, rs, (min(xs), min(ys), max(xs), max(ys))))
    return scenes


def score_clusters_exact(clusters: list[dict], scenes: list[tuple], cloud_below: float = 25.0,
                         last_first: date = date(2026, 8, 31), impute_val: float = 0.0) -> list[dict]:
    """Score clusters against exact rotated STAC swath polygons.

    Note: for facility-level clusters containing multiple 150 m points, pass a list of
    component points via `c['pts']` so a pass covering ANY component counts (matching
    RECORDS.md's facility-level coverage rule), or evaluate centroid directly for 150 m.
    """
    scored = []
    for c in clusters:
        det_dates = sorted(date.fromisoformat(d) for d in c["em_by_day"])
        d0 = det_dates[0]
        if d0 > last_first:
            continue
        pts = c.get("pts", [(c["lat"], c["lon"])])
        best, pod = {}, {}
        for sd, cl, p50, rs, (x0, y0, x1, y1) in scenes:
            covered = False
            for lat, lon in pts:
                if x0 <= lon <= x1 and y0 <= lat <= y1 and any(rec.inside(lon, lat, r) for r in rs):
                    covered = True
                    break
            if covered and cl < best.get(sd, 101.0):
                best[sd] = cl
                pod[sd] = p50
        clear = sorted(sd for sd, cl in best.items() if cl < cloud_below)
        later = [sd for sd in clear if sd > d0]
        if not later:
            continue
        em_map = {date.fromisoformat(d): q for d, q in c["em_by_day"].items()}
        em_imp = {d: (q if q > 0.0 else impute_val) for d, q in em_map.items()}
        det_set = set(det_dates)
        next_d = later[0]
        hit_next = next_d in det_set
        scored.append({
            "sec": c["sec"], "country": c["country"], "lat": c["lat"], "lon": c["lon"],
            "d0": d0, "next_d": next_d, "gap_d": (next_d - d0).days,
            "pod_next": pod.get(next_d), "hit_next": hit_next,
            "hit_any": any(d in det_set for d in later),
            "hits_all": sum(d in det_set for d in later),
            "n_later": len(later),
            "q_next_zero": em_map.get(next_d, 0.0) if hit_next else 0.0,
            "q_next_imp": em_imp.get(next_d, 0.0) if hit_next else 0.0,
            "q0_zero": em_map.get(d0, 0.0),
            "q0_imp": em_imp.get(d0, 0.0),
            "n_pts": len(pts),
        })
    return scored


def group_150m_to_fac(pts150: list[dict], radius_m: float) -> list[dict]:
    """Group 150 m clusters to facility clusters, preserving component (lat, lon) points."""
    pts_sorted = sorted(pts150, key=lambda x: (min(x["em_by_day"]), x["lat"], x["lon"]))
    groups = []
    for p in pts_sorted:
        near = [
            (hav_km(p["lat"], p["lon"], g["lat"], g["lon"]) * 1000.0, i)
            for i, g in enumerate(groups)
            if p["sec"] == g["sec"]
        ]
        near = [x for x in near if x[0] <= radius_m]
        if not near:
            groups.append({
                "sec": p["sec"], "country": p["country"], "lat": p["lat"], "lon": p["lon"],
                "em_by_day": defaultdict(float), "pts": [],
            })
            g = groups[-1]
        else:
            g = groups[min(near)[1]]
        g["pts"].append((p["lat"], p["lon"]))
        for d, q in p["em_by_day"].items():
            g["em_by_day"][d] += q
    return groups


def stats_line(rows: list[dict]) -> dict:
    n = len(rows)
    if n == 0:
        return {"n": 0}
    k = sum(r["hit_next"] for r in rows)
    ka = sum(r["hit_any"] for r in rows)
    h_all = sum(r["hits_all"] for r in rows)
    n_all = sum(r["n_later"] for r in rows)
    rate = k / n
    lo, hi = wilson_ci(k, n)
    bf = 1.0 / (1.0 - rate) if rate < 1.0 else float("inf")
    pods = [r["pod_next"] for r in rows if r["pod_next"] is not None]
    return {
        "n": n, "k": k, "rate": 100.0 * rate, "lo": 100.0 * lo, "hi": 100.0 * hi,
        "bf": bf, "any_rate": 100.0 * ka / n, "k_any": ka,
        "all_k": h_all, "all_n": n_all, "all_rate": 100.0 * h_all / max(1, n_all),
        "med_gap": float(np.median([r["gap_d"] for r in rows])),
        "med_pod": float(np.median(pods)) if pods else 0.0,
        "eq_zero": float(np.mean([r["q_next_zero"] for r in rows])),
        "eq_imp": float(np.mean([r["q_next_imp"] for r in rows])),
        "tot_q_zero_th": sum(r["q_next_zero"] for r in rows) / 1000.0,
        "tot_q_imp_th": sum(r["q_next_imp"] for r in rows) / 1000.0,
    }


def load_ct_assets(ct_dir: Path, cc: str, sub: str) -> list[tuple]:
    p = ct_dir / f"{cc}_{sub}.json"
    if not p.exists():
        return []
    out = []
    for a in json.loads(p.read_text()):
        c = (a.get("Centroid") or {}).get("Geometry")
        if not c or len(c) != 2:
            continue
        lon, lat = float(c[0]), float(c[1])
        out.append((lat, lon, (a.get("AssetType") or "Unknown").strip() or "Unknown"))
    return out


def match_nearest(lat: float, lon: float, assets: list[tuple], max_km: float):
    best = None
    for ala, alo, at in assets:
        d = hav_km(lat, lon, ala, alo)
        if d <= max_km and (best is None or d < best[0]):
            best = (d, at)
    return best


def shifted_control_rate(pts: list[tuple], assets: list[tuple], max_km: float,
                         shift_km: float, trials: int = 20, seed: int = 42) -> float:
    rng = random.Random(seed)
    hits, tot = 0, 0
    for _ in range(trials):
        for lat, lon in pts:
            ang = rng.uniform(0.0, 2.0 * math.pi)
            dla = (shift_km * math.sin(ang)) / 111.32
            dlo = (shift_km * math.cos(ang)) / (111.32 * max(0.15, math.cos(math.radians(lat))))
            if match_nearest(lat + dla, lon + dlo, assets, max_km) is not None:
                hits += 1
            tot += 1
    return 100.0 * hits / max(1, tot)


def run_unit_checks():
    assert abs(hav_km(0.0, 0.0, 0.0, 1.0) - 111.195) < 0.1
    assert abs(hav_km(35.0, -100.0, 35.0, -100.0)) < 1e-12
    lo, hi = wilson_ci(0, 10)
    assert lo == 0.0 and 0.25 < hi < 0.30
    lo, hi = wilson_ci(41, 61)
    assert 0.54 < lo < 0.56 and 0.77 < hi < 0.79


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", required=True, help="cache directory")
    ap.add_argument("--fetch", action="store_true", help="download missing public datasets")
    args = ap.parse_args()
    data_dir = Path(args.data_dir)
    if args.fetch:
        fetch_missing(data_dir)

    run_unit_checks()

    gp = data_dir / "cm_tan_global_plumes.csv"
    with open(gp, encoding="utf-8") as f:
        all_rows = list(csv.DictReader(f))
    pids = [r["plume_id"] for r in all_rows]
    assert len(pids) == len(set(pids)), "Duplicate plume_id detected!"
    dates = [r["datetime"][:10] for r in all_rows]
    countries = set(r["country"] for r in all_rows)

    print("=== 1. Global Tanager-1 Catalog Integrity & Missingness ===")
    print(f"Total unique plumes: {len(all_rows)} | Countries: {len(countries)} | Dates: {min(dates)} .. {max(dates)}")
    us_rows = [r for r in all_rows if r["country"] == "United States"]
    nonus_rows = [r for r in all_rows if r["country"] != "United States"]
    ref_rows = [r for r in all_rows if r["datetime"][:10] <= "2026-11-16"]
    print(f"U.S.: {len(us_rows)} | Non-U.S.: {len(nonus_rows)} | <=2026-11-16 snapshot: {len(ref_rows)} (RECORDS.md ref: 19,918)")

    # Sector-median positive emission_auto for imputation (separate global & US check)
    sec_med = {}
    for sec in ("Coal Mining (1B1a)", "Solid Waste (6A)", "Oil & Gas (1B2)"):
        vals_g = [float(r["emission_auto"]) for r in all_rows if r["ipcc_sector"] == sec and r["emission_auto"] and float(r["emission_auto"]) > 0]
        vals_u = [float(r["emission_auto"]) for r in us_rows if r["ipcc_sector"] == sec and r["emission_auto"] and float(r["emission_auto"]) > 0]
        vals_n = [float(r["emission_auto"]) for r in nonus_rows if r["ipcc_sector"] == sec and r["emission_auto"] and float(r["emission_auto"]) > 0]
        miss_u = sum(1 for r in us_rows if r["ipcc_sector"] == sec and (not r["emission_auto"] or float(r["emission_auto"]) <= 0))
        miss_n = sum(1 for r in nonus_rows if r["ipcc_sector"] == sec and (not r["emission_auto"] or float(r["emission_auto"]) <= 0))
        tot_u = sum(1 for r in us_rows if r["ipcc_sector"] == sec)
        tot_n = sum(1 for r in nonus_rows if r["ipcc_sector"] == sec)
        sec_med[sec] = float(np.median(vals_g))
        print(f"  {sec:20s}: global med={sec_med[sec]:6.1f} kg/h (US={np.median(vals_u):6.1f}, non-US={np.median(vals_n):6.1f}) | "
              f"blank/zero: US={miss_u}/{tot_u} ({100*miss_u/tot_u:.1f}%), non-US={miss_n}/{tot_n} ({100*miss_n/tot_n:.1f}%)")

    print("\n=== 2. Global vs U.S. vs Non-U.S. Recurring post-d0 Flux (Raw Catalog) ===")
    for lbl, subset in [
        ("Global (all, <=2026-11-19)", all_rows),
        ("Global (<=2026-11-16 ref)", ref_rows),
        ("U.S. only", us_rows),
        ("Non-U.S. only", nonus_rows),
        ("Non-U.S. ex-Turkmenistan", [r for r in nonus_rows if r["country"] != "Turkmenistan"]),
        ("Global ex-Turkmenistan", [r for r in all_rows if r["country"] != "Turkmenistan"]),
        ("Global ex-China", [r for r in all_rows if r["country"] != "People's Republic of China"]),
        ("Global ex-U.S. & ex-TKM", [r for r in nonus_rows if r["country"] != "Turkmenistan"]),
        ("Global ex-TKM & ex-China", [r for r in all_rows if r["country"] not in ("Turkmenistan", "People's Republic of China")]),
    ]:
        s150_z = flux_summary(cluster_points(subset, 150.0))
        s150_i = flux_summary(cluster_points(subset, 150.0, impute_map=sec_med))
        sfac_z = flux_summary(hier_cluster(subset, FAC_RADIUS_M))
        sfac_i = flux_summary(hier_cluster(subset, FAC_RADIUS_M, impute_map=sec_med))
        print(f"  {lbl:28s} | 150m post-d0={s150_z['post_sum']:8.1f} t/h C+L={s150_z['cl_share']:5.1f}% (imp {s150_i['cl_share']:5.1f}%) | "
              f"Fac C+L={sfac_z['cl_share']:5.1f}% (imp {sfac_i['cl_share']:5.1f}%) | "
              f"Coal={s150_z['coal_share']:4.1f}% LF={s150_z['lf_share']:4.1f}% O&G={s150_z['og_share']:4.1f}%")

    print("\n=== 3. Leave-One-Country-Out Check (Top 10 Countries, 150 m & Facility, Zero-Fill) ===")
    top_countries = [c for c, _ in Counter(r["country"] for r in all_rows).most_common(12)]
    for cn in top_countries:
        sub = [r for r in all_rows if r["country"] != cn]
        s150 = flux_summary(cluster_points(sub, 150.0))
        sfac = flux_summary(hier_cluster(sub, FAC_RADIUS_M))
        print(f"  ex-{cn:28s}: 150m C+L={s150['cl_share']:5.1f}% (Coal={s150['coal_share']:4.1f}%, LF={s150['lf_share']:4.1f}%, OG={s150['og_share']:4.1f}%) | Fac C+L={sfac['cl_share']:5.1f}%")

    print("\n=== 4. Regional Breakdown of Raw Catalog (150 m, Zero-Fill) ===")
    by_reg = defaultdict(list)
    for r in all_rows:
        by_reg[region_of(r["country"])].append(r)
    for reg, rlist in sorted(by_reg.items(), key=lambda x: -len(x[1])):
        s150 = flux_summary(cluster_points(rlist, 150.0))
        sfac = flux_summary(hier_cluster(rlist, FAC_RADIUS_M))
        md = s150["med_days_rec"]
        print(f"  {reg:26s} | n={len(rlist):4d} | post-d0={s150['post_sum']:7.1f} t/h | "
              f"150m: C={s150['coal_share']:5.1f}% L={s150['lf_share']:5.1f}% O={s150['og_share']:5.1f}% (C+L={s150['cl_share']:5.1f}%) | "
              f"Fac C+L={sfac['cl_share']:5.1f}% | med_d(rec)={md.get('Coal Mining (1B1a)',0):.0f}/{md.get('Solid Waste (6A)',0):.0f}/{md.get('Oil & Gas (1B2)',0):.0f}")

    # Revisit-bias check: compare global 150m post-d0 per recurring cluster by sector
    print("\n=== 5. Revisit-Bias Diagnostic (Global 150 m Clusters, <=2026-11-19) ===")
    g150 = cluster_points(all_rows, 150.0)
    for sec in ("Coal Mining (1B1a)", "Solid Waste (6A)", "Oil & Gas (1B2)"):
        sub_all = [c for c in g150 if c["sec"] == sec]
        sub_rec = [c for c in sub_all if len(c["em_by_day"]) >= 2]
        tot_q = sum(sum(c["em_by_day"].values()) for c in sub_all) / 1000.0
        post_q = sum(sum(q for d, q in c["em_by_day"].items() if d > min(c["em_by_day"])) for c in sub_all) / 1000.0
        d_counts = [len(c["em_by_day"]) for c in sub_all]
        d_rec = [len(c["em_by_day"]) for c in sub_rec]
        print(f"  {sec:20s}: all={len(sub_all):4d}, rec={len(sub_rec):4d} ({100*len(sub_rec)/len(sub_all):.1f}%) | "
              f"mean det_d(all)={np.mean(d_counts):.2f} (rec={np.mean(d_rec):.2f}, p90={np.percentile(d_counts,90):.0f}) | "
              f"post/tot={100*post_q/tot_q:.1f}% | post_q/rec_src={1000*post_q/len(sub_rec):.0f} kg/h")

    # Section 6: Exact STAC Swath-Polygon Scoring across 21 Non-U.S. Benchmark Boxes
    print("\n=== 6. Exact STAC Swath-Polygon Scoring (21 Non-U.S. Boxes, cloud<25%, d0<=2026-08-31, end<=2026-11-11) ===")
    stac_dir = data_dir / "intl_stac"
    end_dt = date(2026, 11, 11)
    box_results = []
    # Keep track of deduplicated plumes across boxes per sector
    pooled_150 = []
    pooled_fac = []
    pooled_og_2km = []
    seen_box_sec_pid = set()
    all_150_for_ct = []
    scored_150_for_ct = []

    for name, (bbox, prim_sec, cc) in INTL_BOXES.items():
        w, s, e, n = bbox
        scenes = load_scenes(stac_dir / f"{name}_scenes.json", end=end_dt)
        box_plumes = [
            r for r in all_rows
            if r["ipcc_sector"] == prim_sec
            and r["datetime"][:10] <= "2026-11-11"
            and w <= float(r["plume_longitude"]) <= e
            and s <= float(r["plume_latitude"]) <= n
            and (name, r["plume_id"]) not in seen_box_sec_pid
        ]
        for r in box_plumes:
            seen_box_sec_pid.add((name, r["plume_id"]))
        if not box_plumes:
            continue
        c150 = cluster_points(box_plumes, 150.0)
        for c in c150:
            all_150_for_ct.append((name, cc, prim_sec, c["lat"], c["lon"]))
        fac_r = FAC_RADIUS_M[prim_sec]
        cfac = group_150m_to_fac(c150, fac_r)
        sc150 = score_clusters_exact(c150, scenes, impute_val=sec_med[prim_sec])
        scfac = score_clusters_exact(cfac, scenes, impute_val=sec_med[prim_sec])
        for r in sc150:
            r["box"] = name
            r["cc"] = cc
            scored_150_for_ct.append(r)
        for r in scfac:
            r["box"] = name
            r["cc"] = cc
        pooled_150.extend(sc150)
        pooled_fac.extend(scfac)
        if prim_sec == "Oil & Gas (1B2)":
            c2k = group_150m_to_fac(c150, 2000.0)
            sc2k = score_clusters_exact(c2k, scenes, impute_val=sec_med[prim_sec])
            for r in sc2k:
                r["box"] = name
                r["cc"] = cc
            pooled_og_2km.extend(sc2k)
        st150 = stats_line(sc150)
        stfac = stats_line(scfac)
        n_cl_sc = sum(1 for sc in scenes if sc[1] < 25.0)
        box_results.append((name, cc, prim_sec, len(box_plumes), len(scenes), n_cl_sc, fac_r, st150, stfac))
        if st150["n"] > 0:
            print(
                f"  {name:14s} ({cc} {prim_sec[:4]:4s}, sc={n_cl_sc:3d}) | "
                f"150m: {st150['k']:3d}/{st150['n']:3d} ({st150['rate']:5.1f}%, [{st150['lo']:4.1f}-{st150['hi']:4.1f}], "
                f"gap={st150['med_gap']:3.0f}d, POD={st150['med_pod']:3.0f}, all={st150['all_rate']:4.1f}%) | "
                f"{int(fac_r):5d}m: {stfac['k']:2d}/{stfac['n']:2d} ({stfac['rate']:5.1f}%, all={stfac['all_rate']:4.1f}%)"
            )
        else:
            print(f"  {name:14s} ({cc} {prim_sec[:4]:4s}, sc={n_cl_sc:3d}) | 150m: 0 scored")

    print("\n=== 7. Pooled Non-U.S. Exact-STAC Summary by Sector (150 m vs Facility Scale) ===")
    tot_eq_z_150 = sum(r["q_next_zero"] for r in pooled_150) / 1000.0
    tot_eq_i_150 = sum(r["q_next_imp"] for r in pooled_150) / 1000.0
    tot_eq_z_fac = sum(r["q_next_zero"] for r in pooled_fac) / 1000.0
    tot_eq_i_fac = sum(r["q_next_imp"] for r in pooled_fac) / 1000.0
    for sec in ("Coal Mining (1B1a)", "Solid Waste (6A)", "Oil & Gas (1B2)"):
        s150 = stats_line([r for r in pooled_150 if r["sec"] == sec])
        sfac = stats_line([r for r in pooled_fac if r["sec"] == sec])
        print(
            f"  {sec:20s} | 150m: {s150['k']:3d}/{s150['n']:3d} ({s150['rate']:5.1f}%, 95% [{s150['lo']:4.1f}-{s150['hi']:4.1f}], "
            f"BF<={s150['bf']:4.2f}x, any={s150['any_rate']:4.1f}%, all={s150['all_k']}/{s150['all_n']}={s150['all_rate']:4.1f}%, "
            f"gap={s150['med_gap']:.0f}d, POD={s150['med_pod']:.0f}) | "
            f"E[q_next]={s150['eq_zero']:6.1f}/{s150['eq_imp']:6.1f} kg/h | "
            f"flux={s150['tot_q_zero_th']:6.2f} t/h ({100*s150['tot_q_zero_th']/tot_eq_z_150:4.1f}% z / {100*s150['tot_q_imp_th']/tot_eq_i_150:4.1f}% i)"
        )
        print(
            f"    -> Fac ({int(FAC_RADIUS_M[sec]):5d}m) : {sfac['k']:3d}/{sfac['n']:3d} ({sfac['rate']:5.1f}%, 95% [{sfac['lo']:4.1f}-{sfac['hi']:4.1f}], "
            f"BF<={sfac['bf']:4.2f}x, any={sfac['any_rate']:4.1f}%, all={sfac['all_k']}/{sfac['all_n']}={sfac['all_rate']:4.1f}%, "
            f"jump={sfac['rate']-s150['rate']:+5.1f} pp) | "
            f"flux={sfac['tot_q_zero_th']:6.2f} t/h ({100*sfac['tot_q_zero_th']/tot_eq_z_fac:4.1f}% z / {100*sfac['tot_q_imp_th']/tot_eq_i_fac:4.1f}% i)"
        )
    s2k_og = stats_line(pooled_og_2km)
    print(f"  O&G 2,000 m control  | 2000m: {s2k_og['k']:3d}/{s2k_og['n']:3d} ({s2k_og['rate']:5.1f}%, 95% [{s2k_og['lo']:4.1f}-{s2k_og['hi']:4.1f}], all={s2k_og['all_rate']:4.1f}%)")

    # Pooled ex-Turkmenistan exact-STAC flux share + O&G persistence
    ext_150 = [r for r in pooled_150 if r["box"] != "tkm_west"]
    ext_tot_z = sum(r["q_next_zero"] for r in ext_150) / 1000.0
    ext_tot_i = sum(r["q_next_imp"] for r in ext_150) / 1000.0
    ext_cl_z = sum(r["q_next_zero"] for r in ext_150 if r["sec"] in ("Coal Mining (1B1a)", "Solid Waste (6A)")) / 1000.0
    ext_cl_i = sum(r["q_next_imp"] for r in ext_150 if r["sec"] in ("Coal Mining (1B1a)", "Solid Waste (6A)")) / 1000.0
    s_og_ext = stats_line([r for r in ext_150 if r["sec"] == "Oil & Gas (1B2)"])
    s_tkm = stats_line([r for r in pooled_150 if r["box"] == "tkm_west"])
    s_tkm_f = stats_line([r for r in pooled_fac if r["box"] == "tkm_west"])
    print(f"\n  Pooled Non-U.S. exact-STAC 150m total={tot_eq_z_150:.2f} t/h (imp {tot_eq_i_150:.2f}) | "
          f"Coal+LF={100*sum(r['q_next_zero'] for r in pooled_150 if r['sec']!='Oil & Gas (1B2)')/1000/tot_eq_z_150:.1f}% z / "
          f"{100*sum(r['q_next_imp'] for r in pooled_150 if r['sec']!='Oil & Gas (1B2)')/1000/tot_eq_i_150:.1f}% i")
    print(f"  Ex-Turkmenistan 150m total={ext_tot_z:.2f} t/h (imp {ext_tot_i:.2f}) | "
          f"Coal+LF={100*ext_cl_z/ext_tot_z:.1f}% z / {100*ext_cl_i/ext_tot_i:.1f}% i | "
          f"O&G ex-TKM={s_og_ext['k']}/{s_og_ext['n']} ({s_og_ext['rate']:.1f}%, 95% [{s_og_ext['lo']:.1f}-{s_og_ext['hi']:.1f}], E[q]={s_og_ext['eq_zero']:.1f} kg/h)")
    print(f"  Turkmenistan west O&G: 150m={s_tkm['k']}/{s_tkm['n']} ({s_tkm['rate']:.1f}%, 95% [{s_tkm['lo']:.1f}-{s_tkm['hi']:.1f}], "
          f"E[q]={s_tkm['eq_zero']:.1f} kg/h, gap={s_tkm['med_gap']:.0f}d, POD={s_tkm['med_pod']:.0f}) | 500m={s_tkm_f['k']}/{s_tkm_f['n']} ({s_tkm_f['rate']:.1f}%)")
    # Fisher test: TKM O&G vs non-TKM non-US O&G & vs US 1B2 (111/922)
    p_tkm_us = fisher_exact([[s_tkm["k"], s_tkm["n"] - s_tkm["k"]], [111, 922 - 111]])[1]
    p_ext_us = fisher_exact([[s_og_ext["k"], s_og_ext["n"] - s_og_ext["k"]], [111, 922 - 111]])[1]
    s_coal = stats_line([r for r in pooled_150 if r["sec"] == "Coal Mining (1B1a)"])
    s_lf = stats_line([r for r in pooled_150 if r["sec"] == "Solid Waste (6A)"])
    p_coal_og = fisher_exact([[s_coal["k"], s_coal["n"] - s_coal["k"]], [s_og_ext["k"], s_og_ext["n"] - s_og_ext["k"]]])[1]
    p_lf_og = fisher_exact([[s_lf["k"], s_lf["n"] - s_lf["k"]], [s_og_ext["k"], s_og_ext["n"] - s_og_ext["k"]]])[1]
    print(f"  Fisher p: TKM vs US 1B2={p_tkm_us:.2e} | Non-US O&G ex-TKM vs US 1B2={p_ext_us:.2e} | "
          f"Coal vs ex-TKM O&G={p_coal_og:.2e} | LF vs ex-TKM O&G={p_lf_og:.2e}")

    # Gap-matched O&G check: compare non-US Coal, LF, TKM, and ex-TKM O&G for gaps <= 30d and > 30d
    print("\n=== 8. Inter-Pass Gap Stratification (150 m Next Clear Pass) ===")
    for lbl, subset in [
        ("Coal (1B1a)", [r for r in pooled_150 if r["sec"] == "Coal Mining (1B1a)"]),
        ("Landfills (6A)", [r for r in pooled_150 if r["sec"] == "Solid Waste (6A)"]),
        ("O&G TKM west", [r for r in pooled_150 if r["box"] == "tkm_west"]),
        ("O&G ex-TKM", [r for r in ext_150 if r["sec"] == "Oil & Gas (1B2)"]),
    ]:
        parts = []
        for glbl, lo_d, hi_d in [("<=14d", 0, 14), ("15-60d", 15, 60), (">60d", 61, 10000)]:
            g = [r for r in subset if lo_d <= r["gap_d"] <= hi_d]
            k = sum(r["hit_next"] for r in g)
            parts.append(f"{glbl}:{k}/{len(g)}({100*k/len(g):.1f}%)" if g else f"{glbl}:0/0")
        print(f"  {lbl:16s}: " + " | ".join(parts))

    # Section 9: Climate TRACE v6 Registry Matching + Shifted-Coordinate Controls
    print("\n=== 9. Climate TRACE v6 Registry Matching & Shifted-Coordinate Controls (20 trials) ===")
    ct_dir = data_dir / "climatetrace"
    # Coal (<=15 km, 50 km shifted control)
    print("  -- Coal Mining (<=15 km vs 50 km shifted control) --")
    coal_at_sc = defaultdict(list)
    for cc in ("AUS", "POL", "CHN", "RUS", "KAZ"):
        assets = load_ct_assets(ct_dir, cc, "coal-mining")
        pts = [(lat, lon) for _, c0, sec, lat, lon in all_150_for_ct if c0 == cc and sec == "Coal Mining (1B1a)"]
        if not pts or not assets:
            continue
        hits = 0
        at_cnt = Counter()
        for lat, lon in pts:
            m = match_nearest(lat, lon, assets, 15.0)
            if m is not None:
                hits += 1
                at_cnt[m[1]] += 1
        ctrl = shifted_control_rate(pts, assets, 15.0, 50.0, trials=20, seed=42)
        print(f"    {cc}: matched {hits}/{len(pts)} ({100*hits/len(pts):.1f}%) vs {ctrl:.1f}% ctrl | types={dict(at_cnt)}")
        # Scored persistence by AssetType
        for r in scored_150_for_ct:
            if r["cc"] == cc and r["sec"] == "Coal Mining (1B1a)":
                m = match_nearest(r["lat"], r["lon"], assets, 15.0)
                coal_at_sc[m[1] if m else "Unmatched"].append(r)
    for at, rs in sorted(coal_at_sc.items()):
        st = stats_line(rs)
        print(f"    [Scored coal] {at:24s}: {st['k']:3d}/{st['n']:3d} ({st['rate']:5.1f}%, all={st['all_rate']:4.1f}%)")
    if coal_at_sc["Underground"] and coal_at_sc["Surface"]:
        u, s_ = stats_line(coal_at_sc["Underground"]), stats_line(coal_at_sc["Surface"])
        p_us = fisher_exact([[u["k"], u["n"] - u["k"]], [s_["k"], s_["n"] - s_["k"]]])[1]
        print(f"    [Fisher UG vs Surface] p={p_us:.3e}")

    # Landfills (<=2 km, 5.5 km shifted control)
    print("  -- Solid Waste / Landfills (<=2 km vs 5.5 km shifted control) --")
    lf_at_sc = defaultdict(list)
    for cc in ("IND", "BRA", "ESP", "MEX", "ARG", "ZAF", "AUS"):
        assets = load_ct_assets(ct_dir, cc, "solid-waste-disposal")
        pts = [(lat, lon) for _, c0, sec, lat, lon in all_150_for_ct if c0 == cc and sec == "Solid Waste (6A)"]
        if not pts or not assets:
            continue
        hits = 0
        at_cnt = Counter()
        for lat, lon in pts:
            m = match_nearest(lat, lon, assets, 2.0)
            if m is not None:
                hits += 1
                at_cnt[m[1]] += 1
        ctrl = shifted_control_rate(pts, assets, 2.0, 5.5, trials=20, seed=42)
        print(f"    {cc}: matched {hits}/{len(pts)} ({100*hits/len(pts):.1f}%) vs {ctrl:.1f}% ctrl | types={dict(at_cnt)}")
        for r in scored_150_for_ct:
            if r["cc"] == cc and r["sec"] == "Solid Waste (6A)":
                m = match_nearest(r["lat"], r["lon"], assets, 2.0)
                lf_at_sc[m[1] if m else "Unmatched"].append(r)
    for at, rs in sorted(lf_at_sc.items()):
        st = stats_line(rs)
        print(f"    [Scored LF]   {at:24s}: {st['k']:3d}/{st['n']:3d} ({st['rate']:5.1f}%, all={st['all_rate']:4.1f}%)")

    # Facility-level check specifically on Climate TRACE-matched landfills (vs 2 km geographic cluster)
    print("  -- Climate TRACE Unique Matched-Facility Landfill Persistence (<=2 km, exact STAC) --")
    lf_fac_ct = []
    for name, (bbox, prim_sec, cc) in INTL_BOXES.items():
        if prim_sec != "Solid Waste (6A)":
            continue
        w, s, e, n = bbox
        assets = load_ct_assets(ct_dir, cc, "solid-waste-disposal")
        scenes = load_scenes(stac_dir / f"{name}_scenes.json", end=end_dt)
        box_plumes = [
            r for r in all_rows
            if r["ipcc_sector"] == "Solid Waste (6A)"
            and r["datetime"][:10] <= "2026-11-11"
            and w <= float(r["plume_longitude"]) <= e
            and s <= float(r["plume_latitude"]) <= n
        ]
        c150 = cluster_points(box_plumes, 150.0)
        by_asset = {}
        for c in c150:
            best = None
            for i, (ala, alo, at) in enumerate(assets):
                d = hav_km(c["lat"], c["lon"], ala, alo)
                if d <= 2.0 and (best is None or d < best[0]):
                    best = (d, i, ala, alo, at)
            if best is None:
                continue
            _, i, ala, alo, at = best
            if i not in by_asset:
                by_asset[i] = {"sec": "Solid Waste (6A)", "country": cc, "lat": ala, "lon": alo,
                               "em_by_day": defaultdict(float), "pts": [], "atype": at}
            by_asset[i]["pts"].append((c["lat"], c["lon"]))
            for d_str, q in c["em_by_day"].items():
                by_asset[i]["em_by_day"][d_str] += q
        for v in by_asset.values():
            one = score_clusters_exact([v], scenes, impute_val=sec_med["Solid Waste (6A)"])
            if one:
                one[0]["atype"] = v["atype"]
                lf_fac_ct.append(one[0])
    st_lfc = stats_line(lf_fac_ct)
    print(f"    All CT-matched non-U.S. LF facilities: {st_lfc['k']}/{st_lfc['n']} ({st_lfc['rate']:.1f}%, 95% [{st_lfc['lo']:.1f}-{st_lfc['hi']:.1f}], "
          f"BF<={st_lfc['bf']:.2f}x, any={st_lfc['any_rate']:.1f}%, all={st_lfc['all_k']}/{st_lfc['all_n']}={st_lfc['all_rate']:.1f}%)")
    for at in sorted(set(x["atype"] for x in lf_fac_ct)):
        st_sub = stats_line([x for x in lf_fac_ct if x["atype"] == at])
        print(f"      {at:22s}: {st_sub['k']:2d}/{st_sub['n']:2d} ({st_sub['rate']:5.1f}%, all={st_sub['all_rate']:4.1f}%)")

    # Section 10: Cross-check Coal facility-level persistence with Climate TRACE exact asset IDs
    print("  -- Climate TRACE Unique Matched-Facility Coal Persistence (<=15 km, exact STAC) --")
    coal_fac_ct = []
    for name, (bbox, prim_sec, cc) in INTL_BOXES.items():
        if prim_sec != "Coal Mining (1B1a)":
            continue
        w, s, e, n = bbox
        assets = load_ct_assets(ct_dir, cc, "coal-mining")
        scenes = load_scenes(stac_dir / f"{name}_scenes.json", end=end_dt)
        box_plumes = [
            r for r in all_rows
            if r["ipcc_sector"] == "Coal Mining (1B1a)"
            and r["datetime"][:10] <= "2026-11-11"
            and w <= float(r["plume_longitude"]) <= e
            and s <= float(r["plume_latitude"]) <= n
        ]
        c150 = cluster_points(box_plumes, 150.0)
        by_asset = {}
        for c in c150:
            best = None
            for i, (ala, alo, at) in enumerate(assets):
                d = hav_km(c["lat"], c["lon"], ala, alo)
                if d <= 15.0 and (best is None or d < best[0]):
                    best = (d, i, ala, alo, at)
            if best is None:
                continue
            _, i, ala, alo, at = best
            if i not in by_asset:
                by_asset[i] = {"sec": "Coal Mining (1B1a)", "country": cc, "lat": ala, "lon": alo,
                               "em_by_day": defaultdict(float), "pts": [], "atype": at}
            by_asset[i]["pts"].append((c["lat"], c["lon"]))
            for d_str, q in c["em_by_day"].items():
                by_asset[i]["em_by_day"][d_str] += q
        for v in by_asset.values():
            one = score_clusters_exact([v], scenes, impute_val=sec_med["Coal Mining (1B1a)"])
            if one:
                one[0]["atype"] = v["atype"]
                coal_fac_ct.append(one[0])
    st_cfc = stats_line(coal_fac_ct)
    print(f"    All CT-matched non-U.S. Coal mines: {st_cfc['k']}/{st_cfc['n']} ({st_cfc['rate']:.1f}%, 95% [{st_cfc['lo']:.1f}-{st_cfc['hi']:.1f}], "
          f"BF<={st_cfc['bf']:.2f}x, any={st_cfc['any_rate']:.1f}%, all={st_cfc['all_k']}/{st_cfc['all_n']}={st_cfc['all_rate']:.1f}%)")
    for at in sorted(set(x["atype"] for x in coal_fac_ct)):
        st_sub = stats_line([x for x in coal_fac_ct if x["atype"] == at])
        print(f"      {at:22s}: {st_sub['k']:2d}/{st_sub['n']:2d} ({st_sub['rate']:5.1f}%, all={st_sub['all_rate']:4.1f}%)")


if __name__ == "__main__":
    main()
