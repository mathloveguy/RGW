"""How often does an oil and gas source seen once by Tanager show a plume again?

Usage:
  python3 projects/methane-repairs/recurrence.py SCENES.json PLUMES.json
      [--radius 150] [--cloud-below 25] [--last-first 2026-08-31] [--end 2026-11-11]
      [--seed-box W S E N [--outside]]
  python3 projects/methane-repairs/recurrence.py --sources SOURCES.json
      [--last-first 2026-08-31] [--end 2026-11-11]

The second form is an independent check. SOURCES.json is Carbon Mapper's own
source list for the same box (GET
https://api.carbonmapper.org/api/v1/catalog/sources.geojson?bbox=W&bbox=S&bbox=E&bbox=N).
It groups plumes at Carbon Mapper's radius and lists each source's observing
scenes. Only Tanager plumes and scenes in sector 1B2 are used, and an observation
day is any day with a listed Tanager scene, whatever its cloud cover.
On 13 December 2026 the list omitted many Tanager passes without a plume, so
this form overstates recurrence; see REFLIGHT.md.

SCENES.json and PLUMES.json are {"features": [...]} holding every feature that
Carbon Mapper's public STAC search (https://api.carbonmapper.org/api/v1/stac/search)
returns for one bounding box, or for several boxes pooled, datetime
2024-08-01/2026-11-30, from the scene collections l2b-ch4-mfa-v3 and v3a to v3g
and the plume collections l4a-ch4-mfa-v3 and v3a to v3g. Query one collection
at a time with "bbox" and "limit": 100, and page by POSTing to each response's
"next" link; the server ignores an "offset" in the request body. REFLIGHT.md
gives the boxes.

A scene or plume found in several collections counts once, through its latest
version, whose footprint is refined. Tanager plumes in sector 1B2 (oil and
gas) are grouped into sources: each plume
joins the nearest earlier source within --radius metres of that source's first
plume, or starts a new one. A pass is a UTC day with a Tanager scene whose
footprint contains the source point. It is clear when the scene's
cm:scene:cloud_cover_pct is below --cloud-below, Carbon Mapper's null-detect
rule. Only sources first seen by --last-first are scored, so that each has
some later passes. The timing table also scores each source's first detection
alone and reports the POD50 (cm:pod "0.5") of the next pass. --seed-box keeps
only sources whose first plume lies in the box, or outside it with --outside;
grouping still uses every plume. No coordinates
are printed. Data by Carbon Mapper, used under its non-commercial terms.
"""
import argparse
import json
import math
from collections import defaultdict
from datetime import date


def latest(features):
    rank = lambda f: (len(f["collection"]), f["collection"])  # v3 < v3a < ... < v3g
    best = {}
    for f in features:
        if f["id"] not in best or rank(f) > rank(best[f["id"]]):
            best[f["id"]] = f
    return list(best.values())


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


def score(rows, last_first):
    """rows: (detection days, later-pass list with detection flags) per source."""
    with_pass = [x for x in rows if x]
    again = sum(any(x) for x in with_pass)
    nxt = sum(x[0] for x in with_pass)
    hits = sum(sum(x) for x in with_pass)
    tot = sum(len(x) for x in with_pass)
    n = max(len(with_pass), 1)
    print(f"sources first seen by {last_first}: {len(rows)}; with a later pass {len(with_pass)}"
          f" (later passes per source median {median([len(x) for x in with_pass])})")
    print(f"  plume on the next pass: {nxt}/{len(with_pass)} ({nxt / n:.0%})")
    print(f"  plume on any later pass: {again}/{len(with_pass)} ({again / n:.0%})")
    print(f"  later passes with a plume: {hits}/{tot} ({hits / max(tot, 1):.0%})")
    sub = [x for x in with_pass if len(x) >= 3]
    half = sum(sum(x) / len(x) >= 0.5 for x in sub)
    print(f"  sources with >= 3 later passes: {len(sub)}, plume again at {sum(any(x) for x in sub)},"
          f" on half or more at {half}")


def from_sources(path, last_first, end):
    rows = []
    for f in json.load(open(path))["features"]:
        p = f["properties"]
        if p.get("sector") != "1B2":
            continue
        det = {date.fromisoformat(f"{x[3:7]}-{x[7:9]}-{x[9:11]}")
               for x in p["plume_ids"] if x.startswith("tan")}
        obs = {date.fromisoformat(f"{x[3:7]}-{x[7:9]}-{x[9:11]}")
               for x in (n.split(":")[-1] for n in p["observation_scenes_names"])
               if x.startswith("tan")}
        det = {d for d in det if d <= end}
        if not det or min(det) > last_first:
            continue
        later = sorted(d for d in obs | det if min(det) < d <= end)
        rows.append([d in det for d in later])
    print(f"Carbon Mapper source list, sector 1B2 with a Tanager plume:")
    score(rows, last_first)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes", nargs="?")
    ap.add_argument("plumes", nargs="?")
    ap.add_argument("--sources")
    ap.add_argument("--radius", type=float, default=150)
    ap.add_argument("--cloud-below", type=float, default=25)
    ap.add_argument("--last-first", default="2026-08-31")
    ap.add_argument("--end", default="2026-11-11")
    ap.add_argument("--seed-box", type=float, nargs=4, metavar=("W", "S", "E", "N"))
    ap.add_argument("--outside", action="store_true")
    a = ap.parse_args()
    end, last_first = date.fromisoformat(a.end), date.fromisoformat(a.last_first)
    if a.sources:
        return from_sources(a.sources, last_first, end)

    plumes = []
    for f in latest(json.load(open(a.plumes))["features"]):
        p = f["properties"]
        if (p["platform"].startswith("tan") and p.get("cm:plume:sector") == "1B2"
                and day(p) <= end):
            plumes.append((day(p), p["cm:plume_latitude"], p["cm:plume_longitude"],
                           p.get("cm:emission") or 0.0))
    plumes.sort()
    sources = []  # [seed (lat, lon), set of detection days, largest emission per day]
    for d, lat, lon, q in plumes:
        near = [(metres((lat, lon), s[0]), i) for i, s in enumerate(sources)]
        near = [x for x in near if x[0] <= a.radius]
        if not near:
            sources.append([(lat, lon), set(), {}])
            near = [(0.0, len(sources) - 1)]
        s = sources[min(near)[1]]
        s[1].add(d)
        s[2][d] = max(q, s[2].get(d, 0.0))
    if a.seed_box:
        w, so, e, n = a.seed_box
        inbox = lambda lat, lon: w <= lon <= e and so <= lat <= n
        sources = [s for s in sources if inbox(*s[0]) != a.outside]

    scenes = []
    for f in latest(json.load(open(a.scenes))["features"]):
        p = f["properties"]
        if not p["platform"].startswith("tan") or day(p) > end:
            continue
        rs = rings(f["geometry"])
        if not rs:
            continue
        xs = [x for r in rs for x, _ in r]
        ys = [y for r in rs for _, y in r]
        cloud = p.get("cm:scene:cloud_cover_pct")
        pod = (p.get("cm:pod") or {}).get("0.5")
        scenes.append((day(p), 100 if cloud is None else cloud, pod, rs,
                       (min(xs), min(ys), max(xs), max(ys))))

    passes = []
    pods = []  # POD50 of the clearest covering scene per source and day
    for (lat, lon), _, _ in sources:
        best, pod = {}, {}
        for d, cloud, p50, rs, (x0, y0, x1, y1) in scenes:
            if x0 <= lon <= x1 and y0 <= lat <= y1 and any(inside(lon, lat, r) for r in rs):
                if cloud < best.get(d, 101):
                    best[d], pod[d] = cloud, p50
        passes.append(best)
        pods.append(pod)

    n_det = sum(len(s[1]) for s in sources)
    covered = sum(d in passes[i] for i, s in enumerate(sources) for d in s[1])
    print(f"{len(plumes)} Tanager oil and gas plume records on {n_det} source-days,"
          f" {len(sources)} sources within {a.radius:g} m; {len(scenes)} Tanager scenes")
    print(f"detection days with a scene covering the source point: {covered}/{n_det}")

    clear = lambda c: c < a.cloud_below
    scored = [(s, p) for s, p in zip(sources, passes) if min(s[1]) <= last_first]
    later = []
    for (seed, det, _), ps in scored:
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
    # Next clear pass after each detection day, by days elapsed. The same tally is
    # repeated for each source's first detection only, so that persistent sources
    # count once, with the sources involved, the median emission of the detection
    # and the median POD50 of the next pass.
    bins = ((1, 3), (4, 7), (8, 21), (22, 60), (61, 9999))
    tally = {b: [0, 0] for b in bins}
    first = {b: [0, 0] for b in bins}
    who = {b: set() for b in bins}
    q0 = {b: [] for b in bins}
    p1 = {b: [] for b in bins}
    for i, ((seed, det, em), ps) in enumerate(zip(sources, passes)):
        clear_days = sorted(d for d, c in ps.items() if clear(c))
        for d0 in det:
            if d0 > last_first:
                continue
            nxt = [d for d in clear_days if d > d0]
            if not nxt:
                continue
            gap = (nxt[0] - d0).days
            b = next(b for b in bins if b[0] <= gap <= b[1])
            tally[b][0] += nxt[0] in det
            tally[b][1] += 1
            who[b].add(i)
            q0[b].append(em[d0])
            if pods[i].get(nxt[0]) is not None:
                p1[b].append(pods[i][nxt[0]])
            if d0 == min(det):
                first[b][0] += nxt[0] in det
                first[b][1] += 1
    label = lambda lo, hi: f"{lo}-{hi if hi < 9999 else ''} d"
    print("  after any detection day, plume on the next clear pass by days elapsed: " + ", ".join(
        f"{label(*b)} {h}/{n} ({h / max(n, 1):.0%})" for b, (h, n) in tally.items()))
    print("    sources involved: " + ", ".join(f"{label(*b)} {len(who[b])}" for b in bins))
    print("    first detection of each source only: " + ", ".join(
        f"{label(*b)} {h}/{n} ({h / max(n, 1):.0%})" for b, (h, n) in first.items()))
    fmt = lambda x: "n/a" if x is None else f"{x:.0f}"
    print("    median emission of the detection, kg/h: " + ", ".join(
        f"{label(*b)} {fmt(median(q0[b]))}" for b in bins))
    print("    median POD50 of the next pass, kg/h: " + ", ".join(
        f"{label(*b)} {fmt(median(p1[b]))} ({len(p1[b])})" for b in bins))
    rates = sorted(sum(x[1]) / len(x[0]) for x in with_pass if len(x[0]) >= 3)
    if rates:
        bins = [sum(lo <= r < hi for r in rates) for lo, hi in
                ((0, 1e-9), (1e-9, 0.25), (0.25, 0.5), (0.5, 1.01))]
        print(f"  share of later clear passes with a plume, sources with >= 3:"
              f" none {bins[0]}, under 25% {bins[1]}, 25-50% {bins[2]}, 50% or more {bins[3]}")


if __name__ == "__main__":
    main()
