"""Compare blind Tanager detections with public scene and plume records. See BLIND_TEST.md."""

import argparse
import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import quote

from dairy_digesters import STAC_COLS, haversine, in_polygon
from duration import CAR_T_CO2E, GWP, cp_upper, implied_days
from recurrence import latest

from tanager_public import PLUMES, download, require, search

RESULT = Path(__file__).with_suffix(".csv")
PURL = "https://purl.stanford.edu/qh001qt3946.json"
FILES = "https://stacks.stanford.edu/file/druid:qh001qt3946/"
NATURE = "https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-026-11115-0/MediaObjects/41586_2026_11115_MOESM{}_ESM.xlsx"
BOOKS = {
    4: "dc510a6b6532e5c36418dc0a2f1598305b40a8f8ef2723745ea522ef0f4a49b9",
    5: "cacc1656ea303c79f83ad88fd0c62d332bb62871ecb4a0d1cae9e9f6317027b2",
}


def sheet(path):
    # Fig. 1 has a summary block above the individual releases.
    with zipfile.ZipFile(path) as z:
        ss = [
            "".join(t.text or "" for t in s.findall(".//{*}t"))
            for s in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("{*}si")
        ]
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    for row in root.findall(".//{*}row"):
        values = {}
        for c in row.findall("{*}c"):
            v = c.findtext("{*}v")
            if v is not None:
                values[c.get("r").rstrip("0123456789")] = ss[int(v)] if c.get("t") == "s" else v
        yield values


def positives(folder, fetch):
    sheets = {}
    for i, pin in BOOKS.items():
        path = download(folder / f"sup{i}.xlsx", NATURE.format(i), fetch)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == pin, f"changed Nature source {i}")
        sheets[i] = list(sheet(path))
    counts = [
        [int(r[k]) for k in "CDEFGHIJK"]
        for r in sheets[5]
        if (r.get("A"), r.get("B")) == ("Carbon Mapper", "Tanager-1")
    ]
    require(counts == [[45, 31, 5, 0, 0, 5, 0, 0, 4]], "Fig. 2 outcomes")
    rows = [r for r in sheets[4] if (r.get("A"), r.get("B")) == ("Tanager-1", "CarbonMapper")]
    q = {r["C"]: float(r["D"]) for r in rows if r["E"] == "1"}
    require(len(rows) == len(q) == 31, "Fig. 1 positives")
    meta = json.loads(download(folder / "source.json", PURL, fetch).read_bytes())
    records = {}
    phases = Counter()
    for group in meta["structural"]["contains"]:
        for part in group["structural"]["contains"]:
            name = part["filename"]
            if not name.endswith("_TG1_summary.csv") or "Phase 0 " in name:
                continue
            require(not Path(name).is_absolute() and ".." not in Path(name).parts, "SDR path")
            path = download(folder / name, FILES + quote(name), fetch)
            digest = next(h["digest"] for h in part["hasMessageDigests"] if h["type"] == "sha1")
            require(
                path.stat().st_size == part["size"]
                and hashlib.sha1(path.read_bytes(), usedforsecurity=False).hexdigest() == digest,
                name,
            )
            with path.open(newline="") as file:
                (r,) = csv.DictReader(file)
            key = r["release_ID"]
            require(key not in records and name.endswith("/" + key + "_summary.csv"), key)
            records[key] = r
            if key in q:
                phases[int(re.search(r"Phase ([1-4]) ", name)[1])] += 1
    require(len(records) == 39 and phases == {1: 6, 2: 10, 3: 9, 4: 6}, "Table S5 phase totals")
    require(max(abs(q[k] - float(records[k]["ch4_kgh_mean"])) for k in q) < 1e-9, "meter check")
    (site,) = {(float(r["lat"]), float(r["lon"])) for r in records.values()}
    print(
        f"Stanford v{meta['version']}. {len(q)} detections, {min(q.values()):.3f} to {max(q.values()):.3f} kg/h"
    )
    return site, sorted((records[k] for k in q), key=lambda r: r["date"])


def compare(folder, fetch):
    (lat, lon), releases = positives(folder, fetch)

    def query(level, offset):
        box = [lon - offset, lat - offset, lon + offset, lat + offset]
        for initial in STAC_COLS:
            col = initial.replace("l2b", level)
            yield from search(folder / col, [col], box, "2025-01-01/2025-12-31", fetch)

    available = latest(query("l2b", 0.03))
    scenes = {}
    for f in available:
        require(f["geometry"]["type"] == "Polygon", "geometry")
        if in_polygon(lon, lat, f["geometry"]["coordinates"]):
            props = f["properties"]
            day = props["datetime"][:10]
            require(day not in scenes, "multiple scenes on " + day)
            scenes[day] = props
    print("Scene IDs, site covered", len(available), len(scenes))
    catalog = download(folder / "plumes.csv", PLUMES, fetch)
    print("Plume CSV SHA256", hashlib.sha256(catalog.read_bytes()).hexdigest())
    with catalog.open(newline="") as file:
        allrows = list(csv.DictReader(file))
    require(
        len(allrows) < 50000
        and all(r["gas"] == "CH4" and r["instrument"] == "tan" for r in allrows),
        "wrong or truncated CSV",
    )
    year = {r["plume_id"]: r for r in allrows if r["datetime"][:4] == "2025"}
    require(len({r["datetime"][5:7] for r in year.values()}) == 12, "incomplete year")

    def distance(r, prefix):
        return haversine(
            float(r[prefix + "plume_latitude"]), float(r[prefix + "plume_longitude"]), lat, lon
        )

    csv_dist = {k: distance(r, "") for k, r in year.items()}
    l4 = {f["id"]: f["properties"] for f in latest(query("l4a", 0.12))}
    l4_dist = {k: distance(r, "cm:") for k, r in l4.items()}
    a, b = min(csv_dist, key=csv_dist.get), min(l4_dist, key=l4_dist.get)
    require(
        a == b
        and abs(csv_dist[a] - l4_dist[b]) < 1
        and a.split("-")[0] in {s["id"] for s in available},
        "nearest control",
    )
    print(
        "CSV rows, 2025 IDs, local L4A IDs, nearest m",
        len(allrows),
        len(year),
        len(l4),
        round(csv_dist[a], 2),
    )
    out = []
    offsets = []
    for r in releases:
        day = r["date"]
        flags = {
            "release_ID": r["release_ID"],
            "scene": int(day in scenes),
            "clear": "",
            "mean_ge_pod": "",
            "lower_ge_pod": "",
            "twice": "",
            "fivefold": "",
        }
        if day in scenes:
            p = scenes[day]
            scene = datetime.fromisoformat(p["datetime"])
            test = datetime.fromisoformat(day + "T" + r["time_UTC"]).replace(tzinfo=UTC)
            offsets.append((scene - test).total_seconds())
            pod = float(p["cm:pod"]["0.5"])
            q = float(r["ch4_kgh_mean"])
            flags.update(
                clear=int(float(p["cm:scene:cloud_cover_pct"]) < 25),
                mean_ge_pod=int(q >= pod),
                lower_ge_pod=int(float(r["ci95_lower"]) >= pod),
                twice=int(q >= 2 * pod),
                fivefold=int(q >= 5 * pod),
            )
        for label, rows, dist in [("csv", year, csv_dist), ("l4a", l4, l4_dist)]:
            flags[label + "_5km"] = int(
                any(d <= 5000 and rows[k]["datetime"][:10] == day for k, d in dist.items())
            )
        out.append({k: str(v) for k, v in flags.items()})
    print("Scene time minus test time in seconds", min(offsets), max(offsets))
    require(max(map(abs, offsets)) <= 120, "time alignment")
    return out


def report(rows):
    require(len(rows) == len({r["release_ID"] for r in rows}) == 31, "positive releases")
    cover = [r for r in rows if r["scene"] == "1"]
    clear = [r for r in cover if r["clear"] == "1"]
    counts = [len(cover), len(clear)] + [
        sum(r[key] == "1" for r in clear)
        for key in ("mean_ge_pod", "lower_ge_pod", "twice", "fivefold")
    ]
    require(counts == [26, 17, 15, 14, 11, 7], "coverage or thresholds changed")
    require(all(r["csv_5km"] == r["l4a_5km"] == "0" for r in rows), "new public match")
    print(
        "Covered, clear, above, above at lower CI, >=2x, >=5x", counts, "with zero public matches"
    )
    days = [implied_days(18000, 3266, c, g) for c in CAR_T_CO2E for g in GWP["20-year"]]
    for n, k in [(644, 68), (699, 69), (157, 30), (181, 34)]:
        for label, rate in (("point", k / n), ("upper endpoint", cp_upper(k, n))):
            d = [min(1, 45 * rate / t) for t in days]
            print(f"{k}/{n} {label} duration cutoffs {min(d):.6f} to {max(d):.6f}")
    for k in (18, 17, 8):
        n = 74 if k == 8 else 103
        print(
            f"{k}/{n} majority cutoff {2 * k / n:.6f}, at upper endpoint {2 * cp_upper(k, n):.6f}"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.fetch and args.raw is None:
        parser.error("--fetch requires --raw DIR")
    with RESULT.open(newline="") as f:
        rows = list(csv.DictReader(f))
    if args.raw:
        require(compare(args.raw, args.fetch) == rows, "public records differ from saved flags")
    report(rows)


if __name__ == "__main__":
    main()
