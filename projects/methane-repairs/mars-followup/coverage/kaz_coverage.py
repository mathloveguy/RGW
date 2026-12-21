"""Reconcile KAZ_S_136 plume acquisitions with public satellite footprints.

Use the 21 December 2026 MARS archive and a dedicated local metadata directory.
The directory contains geometries and should stay outside the repository.
Only aggregate rows go to stdout. Python standard library and curl.
"""

import argparse
import csv
import io
import json
import subprocess
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode
from zipfile import ZipFile

SOURCE = "KAZ_S_136"
ACTION = date(2025, 11, 26)
LATER = date(2026, 5, 21)
START = "2025-09-20T00:00:00Z"
END = "2026-11-20T23:59:59Z"
DLR = "https://geoservice.dlr.de/eoc/ogc/stac/v1/search"
NASA = "https://cmr.earthdata.nasa.gov/search/granules.json"
S2 = "https://earth-search.aws.element84.com/v1/search"


def query(url, params, path):
    if not path.exists():
        cmd = ["curl", "-q", "-fsSL", "--max-time", "60", url + "?" + urlencode(params)]
        raw = subprocess.check_output(cmd)
        json.loads(raw)
        path.write_bytes(raw)
    return json.loads(path.read_text())


def inside(x, y, ring):
    hits = sum(
        (v > y) != (b > y) and x < u + (y - v) * (a - u) / (b - v)
        for (u, v), (a, b) in zip(ring, ring[1:] + ring[:1])
    )
    return hits % 2


def stac_covers(x, y, feature):
    g = feature["geometry"]
    if g["type"] not in ("Polygon", "MultiPolygon"):
        raise ValueError("Unexpected STAC geometry")
    parts = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    return any(inside(x, y, p[0]) and not any(inside(x, y, h) for h in p[1:]) for p in parts)


def cmr_covers(x, y, record):
    for poly in record["polygons"]:
        if len(poly) != 1:
            raise ValueError("Review CMR footprint with multiple rings")
        numbers = [float(k) for k in poly[0].split()]
        # CMR supplies alternating latitude and longitude.
        if inside(x, y, list(zip(numbers[1::2], numbers[::2]))):
            return True
    return False


def mars(archive):
    with ZipFile(archive) as z:
        def read(name):
            with z.open("unep_methanedata_detected_" + name + ".csv") as f:
                return [
                    r for r in csv.DictReader(io.TextIOWrapper(f)) if r["source_id"] == SOURCE
                ]

        source, = read("sources")
        return source["lon"], source["lat"], read("plumes")


def enmap_key(tile):
    # Retain acquisition, timestamp and strip segment across processing levels.
    return tile.split("-DT")[1].split("_V")[0]


def emit_key(tile):
    return tuple(tile.split("_")[-3:])  # Timestamp, orbit, scene.


def acquisitions(x, y, folder):
    enmap = query(DLR, dict(collections="ENMAP_HSI_L2A", bbox=",".join((x, y, x, y)),
                            datetime=START + "/" + END, limit=100), folder / "enmap.json")
    emit = query(NASA, dict(short_name="EMITL2BCH4ENH", version="002", page_size=150,
                            point=x + "," + y, temporal=START + "," + END), folder / "emit.json")
    if enmap["numberMatched"] != len(enmap["features"]) or len(emit["feed"]["entry"]) >= 150:
        raise ValueError("Catalog exceeds one page. Review pagination before counting.")
    for f in enmap["features"]:
        if stac_covers(float(x), float(y), f):
            p = f["properties"]
            yield "EnMAP", p["start_datetime"][:10], enmap_key(f["id"]), p["eo:cloud_cover"]
    for r in emit["feed"]["entry"]:
        if cmr_covers(float(x), float(y), r):
            yield "EMIT", r["time_start"][:10], emit_key(r["title"]), r["cloud_cover"]


def sentinel(x, y, folder):
    # A small search box avoids a zero-area request. Retain exact footprint hits only.
    e = 0.0001
    bbox = ",".join(str(z) for z in (x - e, y - e, x + e, y + e))
    interval = f"{ACTION + timedelta(days=1)}T00:00:00Z/{LATER - timedelta(days=1)}T23:59:59Z"
    params = dict(collections="sentinel-2-c1-l2a", bbox=bbox, datetime=interval, limit=100)
    catalog = query(S2, params, folder / "s2box.json")
    if catalog["numberMatched"] != len(catalog["features"]):
        raise ValueError("Incomplete Sentinel-2 result")
    hits = [f["properties"] for f in catalog["features"] if stac_covers(x, y, f)]
    days = {p["datetime"][:10] for p in hits}
    lower_cloud = {p["datetime"][:10] for p in hits if p["eo:cloud_cover"] < 25}
    print("Sentinel-2", len(hits), "granules,", len(days), "days,",
          len(lower_cloud), "days with a tile under 25% cloud", file=sys.stderr)


def main(archive, folder):
    folder.mkdir(exist_ok=True, parents=True)
    x, y, plumes = mars(archive)
    clouds = defaultdict(list)
    matched = defaultdict(list)
    keys = set()
    for sensor, d, key, cloud in acquisitions(x, y, folder):
        clouds[d, sensor].append(str(cloud))
        keys.add((d, sensor, key))
    if len(plumes) != 4:
        raise ValueError("Changed MARS archive. Recheck the time window and acquisition keys.")
    for r in plumes:
        sensor = r["satellite"].split(" - ")[0]
        key = {"EMIT": emit_key, "EnMAP": enmap_key}[sensor](r["tile"])
        d = r["plume_date_utc"][:10]
        if (d, sensor, key) not in keys:
            raise ValueError("Missing positive control footprint or unexpected product")
        matched[d, sensor].append(r["ch4_fluxrate"])
    if min(date.fromisoformat(d) for d, _ in matched if date.fromisoformat(d) > ACTION) != LATER:
        raise ValueError("Review changed redetection date")
    sentinel(float(x), float(y), folder)
    print("Elapsed days", (LATER - ACTION).days, "matched plumes", len(plumes), file=sys.stderr)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["sensor", "date", "scene_count", "scene_cloud_pct", "mars_kg_h"])
    for (d, sensor), values in sorted(clouds.items()):
        writer.writerow([sensor, d, len(values), "|".join(values), "|".join(matched[d, sensor])])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    main(args.archive, args.folder)
