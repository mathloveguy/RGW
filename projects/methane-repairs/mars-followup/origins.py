#!/usr/bin/env python3
"""Check two USA_S_202 scene associations. See ORIGINS.md for scope and terms."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import zipfile

MARS = "https://unepazeconomyadlsstorage.blob.core.windows.net/public/unep_methanedata_detected_plumes_csv.zip"
CM = "https://api.carbonmapper.org/api/v1/catalog/plumes/annotated"
CMR = "https://cmr.earthdata.nasa.gov/search/granules.umm_json"
SITE = "USA_S_202"
SCENES = [
    ("PB_0104", "20240627T160532_2417911_013", "16:00:00", "16:15:00"),
    ("PB_0248", "20250323T212330_2508214_007", "21:18:00", "21:28:00"),
]


def read(cache, name, url):
    path = cache.cache / name
    if path.is_symlink():
        raise ValueError(f"Unexpected symlink for {name}")
    if not path.exists():
        if not cache.fetch:
            raise ValueError(f"Missing {name}. Use --fetch to populate a private cache.")
        with urlopen(url, timeout=60) as response:
            data = response.read(20_000_001)
        if len(data) > 20_000_000:
            raise ValueError(f"Unexpected size for {name}")
        if name.endswith(".json"):
            json.loads(data)
        elif not zipfile.is_zipfile(io.BytesIO(data)):
            raise ValueError(f"Expected a ZIP file for {name}")
        with path.open("xb") as out:
            out.write(data)
    return path.read_bytes()


def records(cache, name, url, count):
    data = json.loads(read(cache, name, url))
    if len(data["items"]) != data[count]:
        raise ValueError(f"Incomplete catalogue page for {name}")
    return data["items"]


def point(row):
    return float(row["lon"]), float(row["lat"])


def origin(row):
    geom = row["geometry_json"]
    if geom["type"] != "Point" or row["gas"] != "CH4" or row["status"] != "published":
        raise ValueError("Expected a published methane plume origin")
    return geom["coordinates"]


def metres(p, q):
    x, y = map(math.radians, p)
    u, v = map(math.radians, q)
    h = math.sin((v-y)/2)**2 + math.cos(y)*math.cos(v)*math.sin((u-x)/2)**2
    return 12_742_017.6 * math.asin(math.sqrt(h))


def vertex_distance(p, granule):
    polygons = granule["SpatialExtent"]["HorizontalSpatialDomain"]["Geometry"]["GPolygons"]
    return min(metres(p, (v["Longitude"], v["Latitude"]))
               for poly in polygons for v in poly["Boundary"]["Points"])


def check_scene(cache, rows, name, scene, start, end):
    tile = "EMIT_L1B_RAD_001_" + scene
    peers = [r for r in rows if r["tile"] == tile]
    target, = [r for r in peers if r["source_id"] == SITE and r["plume_name"] == name]
    p = point(target)
    day = target["plume_date_utc"][:10]
    stamp, orbit, frame = scene.split("_")
    prefix = f"emi{stamp.lower()}p{orbit[-2:]}{frame}-"
    url = f"{CM}?instrument=emi&datetime={day}T{start}Z/{day}T{end}Z&plume_gas=CH4&limit=100"
    entries = records(cache, f"cm{day[-2:]}.json", url, "total_count")
    matches = [r for r in entries if r["plume_id"].startswith(prefix)]
    if not matches or any(r["scene_timestamp"] != target["plume_date_utc"]+"Z" for r in matches):
        raise ValueError(f"Missing or inconsistent Carbon Mapper records for {name}")

    candidates = sorted((metres(p, origin(r)), r["plume_id"], origin(r)) for r in matches)
    q = candidates[0][2]
    rivals = sorted((metres(q, point(r)), r["source_id"], r["plume_name"]) for r in peers)
    print(day, name, tile, f"(MARS rows {len(peers)}, Carbon Mapper origins {len(matches)})")
    print("  From MARS to Carbon Mapper, m", [(round(d), key) for d, key, _ in candidates[:2]])
    print("  From nearest Carbon Mapper to MARS, m", [(round(d), s, k) for d, s, k in rivals[:2]])

    url = (f"{CMR}?short_name=EMITL2BCH4PLM&version=002"
           f"&temporal={day}T00:00:00Z,{day}T23:59:59Z&page_size=100")
    entries = records(cache, f"cmr{day[-2:]}.json", url, "hits")
    complexes = [r["umm"] for r in entries if any(
        a["Name"] == "SOURCE_SCENES" and scene in str(a["Values"])
        for a in r["umm"]["AdditionalAttributes"])]
    vertices = sorted((vertex_distance(p, g), g["GranuleUR"]) for g in complexes)
    print("  NASA V002 day and scene counts", len(entries), len(complexes))
    print("  Nearest vertices by complex from MARS, m", [(round(d), k) for d, k in vertices[:2]])
    return p


def october(cache, p):
    # Reuse the original local query. Only 3 October observations enter the check.
    x, y = p
    box = (math.floor(10*x)/10-0.05, math.floor(10*y)/10-0.05,
           math.ceil(10*x)/10+0.05, math.ceil(10*y)/10+0.05)
    params = dict(plume_gas="CH4", datetime="2023-01-01T00:00:00Z/2026-12-21T00:00:00Z",
                  limit=300, bbox=[f"{v:.2f}" for v in box])
    items = records(cache, SITE+".cm.json", CM+"?"+urlencode(params, doseq=True), "bbox_count")
    event = [(metres(p, origin(r)), r["plume_id"]) for r in items
             if r["scene_timestamp"].startswith("2025-10-03T")]
    print("2025-10-03 local Carbon Mapper count", len(event))
    if event:
        d, key = min(event)
        print("  Nearest origin from MARS, m", round(d), key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True, help="private directory outside the project")
    parser.add_argument("--fetch", action="store_true", help="retrieve missing public inputs only")
    args = parser.parse_args()
    args.cache = args.cache.expanduser().resolve()
    if Path(__file__).resolve().parent in [args.cache, *args.cache.parents]:
        parser.error("Choose a private cache outside the script directory.")
    if args.fetch:
        args.cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    raw = read(args, "mars.zip", MARS)
    print("Data from UNEP IMEO and NASA EMIT. Data provided by Carbon Mapper, Inc.")
    print("MARS ZIP SHA-256", hashlib.sha256(raw).hexdigest())
    with zipfile.ZipFile(io.BytesIO(raw)) as z, z.open("unep_methanedata_detected_plumes.csv") as f:
        rows = list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))
    print(SITE, "MARS rows", sum(r["source_id"] == SITE for r in rows))
    points = {check_scene(args, rows, *scene) for scene in SCENES}
    if len(points) != 1:
        raise ValueError("The two MARS coordinates differ. Reassess the source association.")
    october(args, points.pop())


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as error:
        raise SystemExit(f"Check incomplete. {error}") from None
