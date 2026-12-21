"""Compare release dates at fixed first - detection points. Aggregate outputs only.

Data by Carbon Mapper®, non-commercial terms. New Mexico Oil Conservation
Division events via FracTracker. See README for scope and input versions.
"""

import argparse
import csv
import json
import math
import random
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path


def day_id(d):
    return date.fromisoformat(d[:10]).toordinal()


START, END = day_id("2024-08-01"), day_id("2026-06-29")
SCENE_END = day_id("2026-11-11")
OFFSETS = (-28, -21, -14, -7, 7, 14, 21, 28)


def features(folder, kind):
    """Use one version per feature, ranked v3 < v3a < ... < v3g."""
    data = json.loads((folder / f"permian_{kind}.json").read_text())
    best = {}
    for f in data["features"]:
        if f["id"] not in best or f["collection"] > best[f["id"]]["collection"]:
            best[f["id"]] = f
    for f in best.values():
        p = f["properties"]
        if p["platform"].startswith("tan") and day_id(p["datetime"]) <= SCENE_END:
            # Local calendar day equals UTC day at these daytime overpasses.
            assert p["datetime"].endswith("Z") and 7 <= int(p["datetime"][11:13]) < 24
            yield day_id(p["datetime"]), f["geometry"], p


def metres(a, b):
    return 111320 * math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0])))


def inside(point, ring):
    lat, lon = point
    crossings = 0
    for (x, y), (u, v) in zip(ring, ring[1:] + ring[:1]):
        if (y > lat) != (v > lat) and lon < x + (lat - y) * (u - x) / (v - y):
            crossings += 1
    return crossings % 2


def sources(folder):
    """Match records.py clustering before restricting to the NM box."""
    plumes = sorted(
        (d, (p["cm:plume_latitude"], p["cm:plume_longitude"]))
        for d, _, p in features(folder, "plumes") if p.get("cm:plume:sector") == "1B2"
    )
    groups = {}
    for day, point in plumes:
        anchor = min(groups, key=lambda x: metres(point, x), default=point)
        if metres(point, anchor) > 150:
            anchor = point
        groups.setdefault(anchor, set()).add(day)
    clear = []
    for d, geom, p in features(folder, "scenes"):
        cloud = p.get("cm:scene:cloud_cover_pct")
        if cloud is None or float(cloud) >= 25:
            continue
        assert geom["type"] in {"Polygon", "MultiPolygon"}
        polygons = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        for polygon in polygons:
            clear.append((d, polygon[0]))
    for point, days in groups.items():
        lat, lon = point
        first = min(days)
        if not (-104.6 <= lon <= -103.064 and 32 <= lat <= 33.2 and START <= first <= END):
            continue
        passes = {d for d, ring in clear if inside(point, ring)}
        later = sorted(d for d in passes if d > first)
        if later:
            yield dict(point=point, first=first, again=later[0] in days,
                       clear=first in passes, quiet=passes - days)


def incidents(path):
    seen = set()
    for r in json.loads(path.read_text()):
        point = (float(r["Latitude"]), float(r["Longitude"]))
        day = day_id(r["Incident_Date_String"])
        key = (r["Incident_ID"], day, *(round(x, 5) for x in point))
        if key in seen:
            raise ValueError("Review duplicate incident before resolving material or provenance")
        seen.add(key)
        if START <= day <= END:
            yield point, day, r["Spill_Material"], r["Dataset_Source"], r["Spill_Cause"]


def attach(group, releases):
    """Each filter is a set of days, even if several reports match a point."""
    # For one sensitivity assign each report to the closest eligible source
    # irrespective of date. A reported point can also match multiple anchors.
    nearest = {}
    for idx, s in enumerate(group):
        s["days"] = defaultdict(set)
        point = s["point"]
        for pos, d, material, dataset, cause in releases:
            if abs(pos[0] - point[0]) > 0.006 or abs(pos[1] - point[1]) > 0.007:
                continue
            dist = metres(point, pos)
            if dist > 500:
                continue
            s["days"]["all_500m"].add(d)
            if dist > 250:
                continue
            series = s["days"]
            series["all"].add(d)
            if material == "Carbon Dioxide":
                series["co2"].add(d)
                continue
            assert material in ("Natural Gas", "Flared Gas")
            # Reports at an identical coordinate have identical nearest anchors.
            if pos not in nearest:
                nearest[pos] = (dist, idx, set())
            best, _, dates = nearest[pos]
            if dist < best:
                nearest[pos] = (dist, idx, dates)
            dates.add(d)
            series["gas"].add(d)
            series["flared" if material == "Flared Gas" else "natural"].add(d)
            if dataset == "C129":
                series["gas_c129"].add(d)
            if cause in ("Repair and Maintenance", "Midstream Emergency Maintenance",
                         "Midstream Scheduled Maintenance"):
                series["gas_maintenance"].add(d)
            if dist <= 150:
                series["gas_150m"].add(d)
    for _, idx, dates in nearest.values():
        group[idx]["days"]["nearest"].update(dates)


def hit(days, center, width):
    return int(any(d in days for d in range(center - width, center + width + 1)))


def observed(group):
    for key in ("all", "gas", "flared", "natural", "co2", "gas_c129", "gas_maintenance", "all_500m"):
        matched = [s for s in group if hit(s["days"][key], s["first"], 3)]
        yield dict(series=key, sources=len(group), near=len(matched),
                   near_first_dates=len({s["first"] for s in matched}),
                   same_day=sum(s["first"] in s["days"][key] for s in group),
                   next_clear_repeat_near=sum(s["again"] for s in matched),
                   next_clear_repeat_other=sum(s["again"] for s in group) - sum(s["again"] for s in matched))


def compare(rows):
    # Keep all points with a shared first day together. The resampled statistic
    # is still a per-source mean, weighting each day by its source count.
    by_day = defaultdict(list)
    for d, a, b in rows:
        by_day[d].append(a - b)
    blocks = [(sum(x), len(x)) for x in by_day.values()]
    if len(blocks) < 2:
        raise ValueError('At least two distinct first dates needed for resampling')
    total = sum(x for x, _ in blocks)
    n = len(rows)
    leave_out = [(total - x) / (n - k) for x, k in blocks]
    rng = random.Random(20261221)
    draws = []
    for _ in range(10000):
        sample = rng.choices(blocks, k=len(blocks))
        draws.append(sum(x for x, _ in sample) / sum(k for _, k in sample))
    draws.sort()
    return dict(sources=n, first_dates=len(blocks), observed=sum(a for _, a, _ in rows),
                control_mean_count=round(sum(b for _, _, b in rows), 3),
                difference_pp=round(100 * total / n, 3),
                boot_lo_pp=round(100 * draws[249], 3), boot_hi_pp=round(100 * draws[9749], 3),
                omit_date_min_pp=round(100 * min(leave_out), 3),
                omit_date_max_pp=round(100 * max(leave_out), 3))


def shifted(group):
    margin = max(map(abs, OFFSETS)) + 3
    panel = [s for s in group if START + margin <= s["first"] <= END - margin]
    print("Balanced first dates", date.fromordinal(min(s["first"] for s in panel)),
          date.fromordinal(max(s["first"] for s in panel)))
    for key, w in (("gas", 3), ("gas", 0), ("flared", 3), ("flared", 0),
                   ("natural", 3), ("natural", 0), ("gas_c129", 3), ("gas_c129", 0),
                   ("gas_maintenance", 3), ("gas_150m", 3), ("nearest", 3), ("nearest", 0),
                   ("all", 3), ("all_500m", 3)):
        rows = []
        counts = Counter()
        for s in panel:
            days, d = s["days"][key], s["first"]
            obs = hit(days, d, w)
            ctrl = {k: hit(days, d + k, w) for k in OFFSETS}
            counts.update(ctrl)
            rows.append((d, obs, sum(ctrl.values()) / len(OFFSETS)))
        yield dict(series=key, half_window_days=w, **compare(rows),
                   **{f"shift_{k:+d}": counts[k] for k in OFFSETS})


def quiet(group):
    for period, w in (("all", 3), ("before", 3), ("after", 3), ("all", 0)):
        rows = []
        checks = 0
        for s in group:
            days, d = s["days"]["gas"], s["first"]
            if not s["clear"] or not START + 3 <= d <= END - 3:
                continue
            other = sorted(t for t in s["quiet"] if START + 3 <= t <= END - 3 and abs(t - d) >= 7
                           and (period == "all" or (period == "before") == (t < d)))
            if other:
                checks += len(other)
                rows.append((d, hit(days, d, w), sum(hit(days, t, w) for t in other) / len(other)))
        yield dict(period=period, half_window_days=w, quiet_passes=checks, **compare(rows))


def write(path, records):
    records = list(records)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, records[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stac", type=Path)
    p.add_argument("events", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    group = list(sources(args.stac))
    releases = list(incidents(args.events))
    print("Sources", len(group), "first dates", len({s["first"] for s in group}),
          date.fromordinal(min(s["first"] for s in group)),
          date.fromordinal(max(s["first"] for s in group)))
    print("Events", len(releases), date.fromordinal(min(x[1] for x in releases)),
          date.fromordinal(max(x[1] for x in releases)))
    print("Material", Counter(r[2] for r in releases))
    print("Provenance", Counter(r[3] for r in releases))
    attach(group, releases)
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out/"observed.csv", observed(group))
    write(args.out/"shifted.csv", shifted(group))
    write(args.out/"quiet.csv", quiet(group))


if __name__ == "__main__":
    main()
