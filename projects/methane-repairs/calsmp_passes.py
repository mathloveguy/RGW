"""Pair CARB satellite plume events with public Tanager passes over each source.

Usage:
  python3 projects/methane-repairs/calsmp_passes.py --stac DIR --versions FILE...
      [--write] [--plumes DIR --coords FILE [--radius 150]]

DIR holds one file per source label (S01.json ... S42.json), each
{"features": [...]} with every feature returned by POSTing
  {"collections": [C], "intersects": <GeoJSON point of the source>,
   "datetime": "2025-05-01T00:00:00Z/2026-11-30T00:00:00Z", "limit": 100}
to https://api.carbonmapper.org/api/v1/stac/search, paging by "offset", for each
scene collection C in l2b-ch4-mfa-v3 and l2b-ch4-mfa-v3a to v3f. Query each
collection separately: a combined query timed out. Source points come from CARB's
dashboard and are not stored in this repository. --write saves the pass table
calsmp_passes.csv (no coordinates) next to this script.

With --plumes, a detection is any public Tanager plume record whose origin lies
within --radius metres of the source. Each file in that DIR holds the features
of l4a-ch4-mfa-v3 and v3a to v3g intersecting a box 0.003 degrees of latitude
(about 330 m) either side of the source. FILE lists label,lat,lon. Without
--plumes, a detection is a CARB event.

A scene can appear in several collections, and later versions carry refined
footprints. --versions takes scene dumps from bounding-box searches of all
l2b-ch4-mfa-v3* collections that cover every source (REFLIGHT.md gives them). A
scene then counts only through its latest version, so an older, coarser
footprint cannot add a pass.

A pass is a UTC day with at least one Tanager scene covering the source. Its
cloud cover (cm:scene:cloud_cover_pct) and the rate detected with 50%
probability (POD50, cm:pod "0.5") are those of the clearest covering scene that
day. Carbon Mapper treats a scene with under 25% cloud cover that covers a
source as a candidate null detect; --cloud-below sets that limit. Data by
Carbon Mapper, used under its non-commercial terms.
"""
import argparse
import csv
import json
import math
import os
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
END = date(2026, 11, 11)  # last plume date the dashboard covers (30-day release lag)
REPAIR = {"repaired", "repaired_out_of_service", "below_threshold_repaired",
          "temporary_repair_completed_monitored", "already_aware_repaired"}
NO_REPAIR = {"no_exceedance", "no_exceedance_temporary", "below_threshold",
             "permitted_venting", "temporary_deferring_repair", "temporary_not_monitored"}
OPEN = {"met_requirements_further_investigation"}


ORDER = ["l2b-ch4-mfa-v3" + v for v in ["", "a", "b", "c", "d", "e", "f", "g"]]


def latest_versions(files):
    latest = {}
    for path in files:
        for f in json.load(open(path))["features"]:
            c = ORDER.index(f["collection"])
            latest[f["id"]] = max(c, latest.get(f["id"], -1))
    return latest


def load_passes(stac, latest):
    passes = {}
    dropped = 0
    for name in sorted(os.listdir(stac)):
        if not name.endswith(".json"):
            continue
        label = name[:-5]
        best = {}
        for f in json.load(open(os.path.join(stac, name)))["features"]:
            p = f["properties"]
            if not p["platform"].startswith("tan"):
                continue
            if ORDER.index(f["collection"]) < latest.get(f["id"], -1):
                dropped += 1
                continue
            d = date.fromisoformat(p["datetime"][:10])
            if d > END:
                continue
            cloud = p.get("cm:scene:cloud_cover_pct")
            pod = (p.get("cm:pod") or {}).get("0.5")
            cand = (100 if cloud is None else cloud, float("inf") if pod is None else pod,
                    p["cm:scene:name"], p["platform"])
            if d not in best or cand < best[d]:
                best[d] = cand
        passes[label] = best
    print(f"scene records superseded by a later version that misses the source: {dropped}")
    return passes


def load_detections(plumes, coords, radius):
    det = defaultdict(set)
    for r in csv.DictReader(open(coords)):
        lat, lon = float(r["lat"]), float(r["lon"])
        for f in json.load(open(os.path.join(plumes, r["label"] + ".json")))["features"]:
            p = f["properties"]
            if not p["platform"].startswith("tan"):
                continue
            dy = (p["cm:plume_latitude"] - lat) * 111320
            dx = (p["cm:plume_longitude"] - lon) * 111320 * math.cos(math.radians(lat))
            if math.hypot(dx, dy) <= radius:
                det[r["label"]].add(date.fromisoformat(p["datetime"][:10]))
    return det


def rate(hits, n):
    return f"{hits}/{n}" + (f" ({hits / n:.0%})" if n else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stac", required=True)
    ap.add_argument("--versions", nargs="+", required=True)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--cloud-below", type=float, default=25)
    ap.add_argument("--plumes")
    ap.add_argument("--coords")
    ap.add_argument("--radius", type=float, default=150)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(os.path.join(HERE, "calsmp_oil_gas.csv"))))
    ev = defaultdict(dict)
    for r in rows:
        ev[r["source"]][date.fromisoformat(r["plume_date"])] = r["outcome"]
    passes = load_passes(a.stac, latest_versions(a.versions))
    assert set(passes) == set(ev), set(ev) ^ set(passes)
    seen = {s: set(e) for s, e in ev.items()}
    if a.plumes:
        det = load_detections(a.plumes, a.coords, a.radius)
        lost = [(s, str(d)) for s, e in ev.items() for d in e if d not in det[s]]
        extra = sorted((s, str(d)) for s in ev for d in det[s] - set(ev[s]) if d <= END)
        print(f"plume records within {a.radius:g} m: events without one {lost};"
              f" detections without an event at that source {len(extra)} {extra}")
        seen = {s: {d for d in det[s] if d <= END} | set(ev[s]) for s in ev}

    n_pass = sorted(len(v) for v in passes.values())
    print(f"{sum(n_pass)} Tanager passes over {len(passes)} sources to {END};"
          f" per source {n_pass[0]}-{n_pass[-1]}, median {n_pass[len(n_pass) // 2]}")
    missing = [(s, str(d)) for s, e in ev.items() for d in e if d not in passes[s]]
    print(f"events without a covering public Tanager scene that day: {len(missing)} {missing}")

    clear = lambda c: c[0] < a.cloud_below
    n_clear = sum(clear(c) for v in passes.values() for c in v.values())
    print(f"passes with scene cloud below {a.cloud_below:g}%: {n_clear}")
    # Next pass after each event, by the operator's reported outcome.
    for usable in (False, True):
        tally = defaultdict(lambda: [0, 0])
        gaps = defaultdict(list)
        for s, e in ev.items():
            for d0, outcome in e.items():
                later = sorted(d for d, c in passes[s].items()
                               if d > d0 and (clear(c) or not usable))
                if not later:
                    continue
                d1 = later[0]
                g = ("repair" if outcome in REPAIR else
                     "no repair" if outcome in NO_REPAIR else "open")
                tally[g][0] += d1 in seen[s]
                tally[g][1] += 1
                gaps[g].append((d1 - d0).days)
        label = f"next pass with cloud below {a.cloud_below:g}%" if usable else "next pass"
        print(f"{label}: {'plume' if a.plumes else 'event'} again at the source")
        for g in ("repair", "no repair", "open"):
            gg = sorted(gaps[g])
            print(f"  after {g:9s} {rate(*tally[g]):>12}  gap days {gg[0] if gg else '-'}"
                  f"-{gg[-1] if gg else '-'}, median {gg[len(gg) // 2] if gg else '-'}")

    # Every pass from a source's first event to its first reported repair (or the end).
    print("passes from first event up to first repair, with an event:")
    hit = tot = 0
    for s, e in sorted(ev.items()):
        first = min(e)
        stop = min([d for d, o in e.items() if o in REPAIR] or [END])
        ps = [d for d, c in passes[s].items() if first < d <= stop and clear(c)]
        h = sum(d in seen[s] for d in ps)
        hit += h
        tot += len(ps)
        if len(seen[s]) > 1:
            print(f"  {s}: {rate(h, len(ps))}, all passes {len(passes[s])}, events {len(e)}")
    print(f"  all sources: {rate(hit, tot)}")

    # After each event: clear passes until the source is seen again, by reported outcome.
    print(f"after each event, clear passes until the next detection at the source:")
    for g in ("repair", "no repair", "open"):
        n = back = quiet = 0
        qs = []
        for s, e in ev.items():
            for d0, outcome in e.items():
                if g != ("repair" if outcome in REPAIR else
                         "no repair" if outcome in NO_REPAIR else "open"):
                    continue
                later = sorted(d for d, c in passes[s].items() if d > d0 and clear(c))
                hit = [i for i, d in enumerate(later) if d in seen[s]]
                q = hit[0] if hit else len(later)
                n += 1
                back += bool(hit)
                quiet += q
                qs.append(q)
        qs.sort()
        print(f"  {g:9s} events {n:2d}, seen again {rate(back, n):>10},"
              f" clear passes without detection {quiet} (per event median {qs[len(qs) // 2]},"
              f" range {qs[0]}-{qs[-1]})")

    # Sources seen more than once: the full pass sequence (x = detection).
    print("pass sequence for sources detected on more than one day:")
    for s in sorted(ev):
        if len(seen[s]) < 2:
            continue
        seq = " ".join(f"{d:%y%m%d}{'x' if d in seen[s] else '.'}"
                       f"{'' if clear(c) else 'c'}" for d, c in sorted(passes[s].items()))
        print(f"  {s}: {seq}")

    # Clear passes after each source's last reported repair.
    reps = {s: max(d for d, o in e.items() if o in REPAIR)
            for s, e in ev.items() if any(o in REPAIR for o in e.values())}
    after = {s: [(d, c) for d, c in passes[s].items() if d > r and clear(c)]
             for s, r in reps.items()}
    n = sorted(len(v) for v in after.values())
    pods = sorted(c[1] for v in after.values() for _, c in v if c[1] != float("inf"))
    hits = {s: sum(d in seen[s] for d, _ in v) for s, v in after.items()}
    print(f"after the last reported repair: {len(reps)} sources, clear passes"
          f" {sum(n)} (per source {n[0]}-{n[-1]}, median {n[len(n) // 2]}),"
          f" detections {sum(hits.values())} at {[s for s, h in hits.items() if h]};"
          f" POD50 {pods[0]:.0f}-{pods[-1]:.0f}, median {pods[len(pods) // 2]:.0f} kg/h")

    if a.write:
        with open(os.path.join(HERE, "calsmp_passes.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["source", "pass_date_utc", "platform", "scene",
                        "scene_cloud_pct", "pod50_kg_h", "event_outcome"])
            for s in sorted(passes):
                for d, (cl, pod, scene, plat) in sorted(passes[s].items()):
                    w.writerow([s, d, plat, scene, cl, round(pod) if pod != float("inf") else "",
                                ev[s].get(d, "")])


if __name__ == "__main__":
    main()
