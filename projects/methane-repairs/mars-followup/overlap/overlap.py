"""Rebuild case-level evidence from the UNEP ZIP and a frozen or refreshed polygon join."""

import argparse
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from followup import END, check, month, rows, utc


# Search bounds in km. Actual inclusion still requires both points in the footprint.
BOUNDS = {"Sentinel-2 - ESA": 170, "Landsat - NASA/USGS": 290,
          "EMIT - NASA": 120, "EnMAP - DLR": 60}


def point(record):
    return float(record["lon"]), float(record["lat"])


def meters(a, b):
    x, y, u, v = map(math.radians, (*a, *b))
    h = math.sin((y-v)/2)**2 + math.cos(y)*math.cos(v)*math.sin((x-u)/2)**2
    return 12742017.6 * math.asin(math.sqrt(h))


def token(tile):
    return hashlib.sha256(tile.encode()).hexdigest()[:16]


def read_data(path):
    by_id, seen = defaultdict(list), set()
    with ZipFile(path) as archive:
        locations = {}
        for r in rows(archive, "sources"):
            key = r["source_id"]
            check(key and key not in locations, "Missing or duplicate source ID")
            locations[key] = point(r)
        for r in rows(archive, "plumes"):
            pid, key = r["id_plume"], r["source_id"]
            check(pid and pid not in seen, "Missing or duplicate plume ID")
            seen.add(pid)
            if not key:
                continue
            check(point(r) == locations[key], "Source and observation coordinates now differ")
            stamp = utc(r["plume_date_utc"]).isoformat()
            by_id[key].append((month(stamp[:7]), stamp, r["satellite"], r["tile"]))
    check(max(p[0] for group in by_id.values() for p in group) > END, "Archive ends too early")
    print(len(seen), "rows,", sum(map(len, by_id.values())), "with source IDs", file=sys.stderr)
    return locations, by_id


def prepare(start, locations, by_id):
    own, near, candidates = {}, {}, {}
    for key, base in start.items():
        own[key] = [p for p in by_id[key] if 1 <= p[0]-base <= 12]
        positive_days = {p[1][:10] for p in own[key]}
        near[key] = []
        for peer, group in by_id.items():
            if peer == key:
                continue
            distance = meters(locations[key], locations[peer])
            for m, stamp, sat, tile in group:
                if not 1 <= m-base <= 12:
                    continue
                if distance <= 1000:
                    near[key].append((distance, stamp[:10]))
                if distance < 1000 or distance > BOUNDS.get(sat, 0)*1000 or stamp[:10] in positive_days:
                    continue
                check(tile, "Missing product ID")
                record = candidates.setdefault((key, token(tile)), (tile, sat, stamp, set()))
                check(record[:3] == (tile, sat, stamp), "Ambiguous product, sensor or time")
                record[3].add(locations[peer])
    return own, near, candidates


def join(candidates, locations, cache):
    path = HERE / "products.csv"
    if cache:
        from catalogs import match
        cache.mkdir(parents=True, exist_ok=True)
        path = cache / "products.csv"
        pairs = match(candidates, locations, cache)
        with path.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["case_id", "product_hash", "match"])
            writer.writerows(sorted(pairs))
    used, hits = set(), defaultdict(list)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            k = r["case_id"], r["product_hash"]
            check(k in candidates and k not in used, "Product join changed. Refresh catalogues.")
            check(r["match"] in {"exact", "alternate"}, "Unknown product match")
            used.add(k)
            tile, sat, stamp, _ = candidates[k]
            hits[k[0]].append((stamp, sat, r["match"]))
    return hits


def summarize(key, base, own, near, hits):
    first = min((p[1][:10] for p in own), default="")
    labels = {p[2] for p in own if p[1][:10] == first}
    exact = [(t, s) for t, s, kind in hits if kind == "exact"]
    early = [(t[:10], s) for t, s in exact if month(t[:7])-base <= 6]
    distances = [d for d, _ in near]
    result = dict(case_id=key, year_complete=int(base+12 <= END),
                  exact_id_days=len({p[1][:10] for p in own}), first_exact_day=first,
                  nearest_other_m=round(min(distances), 1) if distances else "",
                  first_other_day_250m=min((day for d, day in near if d <= 250), default=""),
                  products=len(exact), sensor_times=len(set(exact)),
                  footprint_days=len({t[:10] for t, _ in exact}),
                  days_m1_6=len({day for day, _ in early}),
                  days_m7_12=len({t[:10] for t, _ in exact if month(t[:7])-base > 6}),
                  same_label_m1_6=len({d for d, s in early if s in labels}) if first else "",
                  expanded_days=len({t[:10] for t, _, _ in hits}))
    for radius in (100, 150, 250, 1000):
        result[f"other_days_{radius}m"] = len({day for d, day in near if d <= radius})
    return result


def nigeria(locations, by_id, hits):
    # Published image dates in UNEP's two-page Nigeria case study. Do not infer ownership.
    key = "NGA_S_006"
    for day in ("2023-12-23", "2024-04-20", "2024-06-22", "2024-08-22"):
        distances = [meters(locations[key], locations[k]) for k, ps in by_id.items()
                     if any(t[:10] == day and s == "EMIT - NASA" for _, t, s, _ in ps)]
        nearby = sorted(round(d) for d in distances if d <= 1000)
        covered = (any(t[:10] == day and s == "EMIT - NASA" and kind == "exact"
                       for t, s, kind in hits[key]) if day > "2024-07-31" else "outside window")
        print(key, day, "EMIT distances <= 1 km (m)", nearby, "peer footprint", covered, file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--catalog-cache", type=Path, help="Recompute footprints using public GET requests")
    args = parser.parse_args()
    digest = hashlib.sha256(args.zip.read_bytes()).hexdigest()
    print("ZIP SHA-256", digest, file=sys.stderr)
    if not args.catalog_cache and digest != "79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a":
        parser.error("Frozen footprint matches require the 21 December ZIP. Use --catalog-cache DIR to refresh.")
    with (HERE.parent / "cases.csv").open(newline="") as f:
        start = {r["source_id"]: month(r["case_month"]) for r in csv.DictReader(f)}
    start = {k: m for k, m in start.items() if m+12 <= END or k == "TKM_S_406"}
    locations, by_id = read_data(args.zip)
    own, near, candidates = prepare(start, locations, by_id)
    hits = join(candidates, locations, args.catalog_cache)
    nigeria(locations, by_id, hits)
    output = [summarize(k, m, own[k], near[k], hits[k]) for k, m in start.items()]
    writer = csv.DictWriter(sys.stdout, fieldnames=list(output[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(output)


if __name__ == "__main__":
    main()
