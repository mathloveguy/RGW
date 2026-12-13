"""How often does an oil and gas source seen once by Tanager show a plume again?

Usage:
  python3 projects/methane-repairs/recurrence.py SCENES.json PLUMES.json
      [--radius 150] [--cloud-below 25] [--last-first 2026-08-31] [--end 2026-11-11]

SCENES.json and PLUMES.json are {"features": [...]} holding every feature that
Carbon Mapper's public STAC search (https://api.carbonmapper.org/api/v1/stac/search)
returns for one bounding box, datetime 2024-08-01/2026-11-30, from the scene
collections l2b-ch4-mfa-v3 and v3a to v3g and the plume collections
l4a-ch4-mfa-v3 and v3a to v3g, queried one collection at a time with "bbox",
"limit": 100 and paging by "offset". REFLIGHT.md gives the boxes.

Tanager plumes in sector 1B2 (oil and gas) are grouped into sources: each plume
joins the nearest earlier source within --radius metres of that source's first
plume, or starts a new one. A pass is a UTC day with a Tanager scene whose
footprint contains the source point. It is clear when the scene's
cm:scene:cloud_cover_pct is below --cloud-below, Carbon Mapper's null-detect
rule. Only sources first seen by --last-first are scored, so that each has
some later passes. No coordinates are printed. Data by Carbon Mapper, used
under its non-commercial terms.
"""
import argparse
import json
import math
from collections import defaultdict
from datetime import date


def day(p):
    return date.fromisoformat(p["datetime"][:10])


def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    if geom["type"] == "MultiPolygon":
        return [poly[0] for poly in geom["coordinates"]]
    return []


def inside(lon, lat, ring):
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def metres(a, b):
    dy = (a[0] - b[0]) * 111320
    dx = (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0]))
    return math.hypot(dx, dy)


def median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes")
    ap.add_argument("plumes")
    ap.add_argument("--radius", type=float, default=150)
    ap.add_argument("--cloud-below", type=float, default=25)
    ap.add_argument("--last-first", default="2026-08-31")
    ap.add_argument("--end", default="2026-11-11")
    a = ap.parse_args()
    end, last_first = date.fromisoformat(a.end), date.fromisoformat(a.last_first)

    plumes = []
    for f in json.load(open(a.plumes))["features"]:
        p = f["properties"]
        if (p["platform"].startswith("tan") and p.get("cm:plume:sector") == "1B2"
                and day(p) <= end):
            plumes.append((day(p), p["cm:plume_latitude"], p["cm:plume_longitude"], f["id"]))
    plumes.sort()
    sources = []  # [seed (lat, lon), set of detection days]
    for d, lat, lon, _ in plumes:
        near = [(metres((lat, lon), s[0]), i) for i, s in enumerate(sources)]
        near = [x for x in near if x[0] <= a.radius]
        if near:
            sources[min(near)[1]][1].add(d)
        else:
            sources.append([(lat, lon), {d}])

    scenes = []
    for f in json.load(open(a.scenes))["features"]:
        p = f["properties"]
        if not p["platform"].startswith("tan") or day(p) > end:
            continue
        rs = rings(f["geometry"])
        if not rs:
            continue
        xs = [x for r in rs for x, _ in r]
        ys = [y for r in rs for _, y in r]
        cloud = p.get("cm:scene:cloud_cover_pct")
        scenes.append((day(p), 100 if cloud is None else cloud, rs,
                       (min(xs), min(ys), max(xs), max(ys))))

    passes = []
    for (lat, lon), _ in sources:
        best = {}
        for d, cloud, rs, (x0, y0, x1, y1) in scenes:
            if x0 <= lon <= x1 and y0 <= lat <= y1 and any(inside(lon, lat, r) for r in rs):
                best[d] = min(cloud, best.get(d, 101))
        passes.append(best)

    n_det = sum(len(s[1]) for s in sources)
    covered = sum(d in passes[i] for i, s in enumerate(sources) for d in s[1])
    print(f"{len(plumes)} Tanager oil and gas plume records on {n_det} source-days,"
          f" {len(sources)} sources within {a.radius:g} m; {len(scenes)} Tanager scenes")
    print(f"detection days with a scene covering the source point: {covered}/{n_det}")

    clear = lambda c: c < a.cloud_below
    scored = [(s, p) for s, p in zip(sources, passes) if min(s[1]) <= last_first]
    later = []
    for (seed, det), ps in scored:
        first = min(det)
        lp = sorted(d for d, c in ps.items() if d > first and clear(c))
        later.append((lp, [d in det for d in lp]))
    with_pass = [x for x in later if x[0]]
    again = [x for x in with_pass if any(x[1])]
    nxt = sum(x[1][0] for x in with_pass)
    hits = sum(sum(x[1]) for x in with_pass)
    tot = sum(len(x[0]) for x in with_pass)
    print(f"sources first seen by {last_first}: {len(scored)};"
          f" with a later clear pass {len(with_pass)}"
          f" (later clear passes per source median {median([len(x[0]) for x in with_pass])})")
    print(f"  plume on the next clear pass: {nxt}/{len(with_pass)}"
          f" ({nxt / max(len(with_pass), 1):.0%})")
    print(f"  plume on any later clear pass: {len(again)}/{len(with_pass)}"
          f" ({len(again) / max(len(with_pass), 1):.0%})")
    print(f"  later clear passes with a plume: {hits}/{tot} ({hits / max(tot, 1):.0%})")
    for k in (3, 6):
        sub = [x for x in with_pass if len(x[0]) >= k]
        ag = sum(any(x[1]) for x in sub)
        print(f"  sources with >= {k} later clear passes: {len(sub)},"
              f" plume again at {ag} ({ag / max(len(sub), 1):.0%})")
    rates = sorted(sum(x[1]) / len(x[0]) for x in with_pass if len(x[0]) >= 3)
    if rates:
        bins = [sum(lo <= r < hi for r in rates) for lo, hi in
                ((0, 1e-9), (1e-9, 0.25), (0.25, 0.5), (0.5, 1.01))]
        print(f"  share of later clear passes with a plume, sources with >= 3:"
              f" none {bins[0]}, under 25% {bins[1]}, 25-50% {bins[2]}, 50% or more {bins[3]}")


if __name__ == "__main__":
    main()
