"""Compare one dated public repair account with public scene footprints.

Data by Carbon Mapper®. Non-commercial use. Raw files and locations stay local.
Usage: python3 june.py cm_tan_global_plumes.csv CACHE [--fetch]
"""
import argparse
import hashlib
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

from footprints import earth, plumes
from recurrence import inside

DAY = "2025-06-09"
REPAIR = date(2025, 6, 13)
URL = "https://api.carbonmapper.org/api/v1/stac/search"


def search(collection, target):
    x, y = target
    box = [round(u, 3) for u in (x - .03, y - .03, x + .03, y + .03)]
    body = dict(collections=[collection], bbox=box, datetime="2016-01-01/2026-11-30",
                limit=100)
    # These virtual collections fit on one page each in the study snapshot.
    cmd = ["curl", "-fsS", "--max-time", "75", "-H", "Content-Type: application/json",
           "--data", json.dumps(body), URL]
    result = json.loads(subprocess.check_output(cmd))
    if any(l.get("rel") == "next" for l in result["links"]):
        raise ValueError("Catalog has grown. Inspect pagination before repeating this calculation.")
    return result["features"]


def cache(folder, anchor, xy):
    folder.mkdir(parents=True, exist_ok=True)
    for collection in ("l2b-ch4", "l4a-ch4"):
        path = folder / (collection + ".json")
        if not path.exists():
            path.write_text(json.dumps(search(collection, xy)))
    png = folder / "plume.png"
    url = anchor["plume_png"]
    if not png.exists() and urlsplit(url).hostname == "api.carbonmapper.org":
        subprocess.run(["curl", "-fsSL", "--max-time", "40", "--proto", "=https",
                        "--proto-redir", "=https", url, "-o", str(png)], check=True)


def covers(geom, xy):
    if geom["type"] not in ("Polygon", "MultiPolygon"):
        raise ValueError("Unexpected footprint")
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return any(inside(*xy, exterior) and not any(inside(*xy, h) for h in holes)
               for exterior, *holes in polys)


def xyz(row):
    return earth(row["plume_latitude"], row["plume_longitude"])


def by_id(folder, layer):
    rows = json.loads((folder / (layer + "-ch4.json")).read_text())
    keyed = {f["id"]: f for f in rows}
    if len(keyed) != len(rows):
        raise ValueError("Ambiguous versions, verify the virtual collection")
    return keyed


def analyze(folder, anchor, xy, csv_rows):
    scenes = by_id(folder, "l2b")
    releases = by_id(folder, "l4a")
    print(len(scenes), "scene footprints,", len(releases), "plumes in query")
    origin = xyz(anchor)
    tanager = {r["plume_id"]: xyz(r) for r in csv_rows
               if math.dist(origin, xyz(r)) <= 500}
    crosscheck = {}
    by_scene = defaultdict(list)
    dated = []
    for pid, item in releases.items():
        p = item["properties"]
        sid = p["cm:scene_id"]
        if sid not in scenes:
            raise ValueError("Missing scene join")
        when = p["datetime"][:10]
        if when != scenes[sid]["properties"]["datetime"][:10]:
            raise ValueError("Acquisition date mismatch")
        loc = earth(p["cm:plume_latitude"], p["cm:plume_longitude"])
        distance = math.dist(origin, loc)
        if p.get("cm:plume:sector") != "6A" or distance > 500:
            continue
        if p["platform"].startswith("tan"):
            crosscheck[pid] = loc
        by_scene[sid].append(distance)
        dated.append((when, loc))

    if set(tanager) != set(crosscheck) or any(
        math.dist(v, crosscheck[k]) > .1 for k, v in tanager.items()
    ):
        raise ValueError("Check version drift between L4A, Tanager CSV and footprints")
    print(len(tanager), "Tanager plume origins matched within 0.1 m")
    used = set()
    print("UTC date | days from repair | sensor | scene cloud % | origin distances, m")
    counts = defaultdict(list)
    for sid, item in sorted(scenes.items(), key=lambda pair: pair[1]["properties"]["datetime"]):
        p = item["properties"]
        if not covers(item["geometry"], xy):
            continue
        d = date.fromisoformat(p["datetime"][:10])
        sensor = p["platform"].split("-")[0]
        days = (d - REPAIR).days
        cloud = p["cm:scene:cloud_cover_pct"]
        distances = by_scene.get(sid, [])
        if distances:
            used.add(sid)
        if days > 0:
            counts[sensor].append((d, cloud, min(distances, default=math.inf)))
        if d >= date(2024, 10, 1):
            print(d, days, sensor, cloud, sorted(round(u) for u in distances), sep=" | ")
    if used != set(by_scene):
        raise ValueError("Found nearby origins in a scene excluding the reference point")
    for sensor, vals in sorted(counts.items()):
        for cap in (25, 101):
            bundle = {d for d, c, _ in vals if c is not None and c < cap}
            hits = [len({d for d, _, m in vals if d in bundle and m <= r})
                    for r in (100, 150, 250, 500)]
            print(sensor, "cloud <", cap, len(bundle), "dates. Hits at 100/150/250/500 m", hits)
    for d in sorted({t for t, _ in dated if t > REPAIR.isoformat()}):
        closest = min(math.dist(x, y) for t, x in dated if t == d
                      for earlier, y in dated if earlier < DAY)
        print(d, "min distance to a pre-June 9 origin, m", round(closest))
    # Omit reinsertion metadata, URLs and cached images from this data fingerprint.
    digest = sorted((k, v["properties"]["datetime"], v["properties"]["platform"],
                     v["properties"].get("cm:scene:cloud_cover_pct"),
                     covers(v["geometry"], xy)) for k, v in scenes.items())
    key = json.dumps([digest, sorted((d, [round(x, 2) for x in loc])
                                    for d, loc in dated)], separators=(",", ":"))
    print("Footprint and origin check", hashlib.sha256(key.encode("ascii")).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    rows = plumes(args.csv)
    hits = [r for r in rows if r["datetime"][:10] == DAY]
    if len(hits) != 1:
        raise ValueError("Date and sector no longer identify one candidate")
    hit = hits[0]
    point = float(hit["plume_longitude"]), float(hit["plume_latitude"])
    if args.fetch:
        cache(args.cache, hit, point)
    analyze(args.cache, hit, point, rows)
