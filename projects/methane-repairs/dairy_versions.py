"""Rebuild or check the latest-scene sensitivity in DAIRY_VERSIONS.md."""

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from statistics import median
from types import SimpleNamespace

from dairy_digesters import (
    LAST_DAY,
    STAC_COLS,
    build,
    haversine,
    in_polygon,
    load_cadd,
    load_passes,
    mh_ratio,
)
from recurrence import latest

from dairy_timing import HASHES, PASSES, cohort
from tanager_public import PLUMES, download, require, search

OUT = Path(__file__).with_name("dairy_scenes.csv")
CADD = "https://ww2.arb.ca.gov/sites/default/files/2025-10/CADD%20v2.0.0.xlsx"
DIGEST = "7a703bc4c4d3db45fb5f07048e71bc0624e79ca3fc74aec78a7fb3f865d61d75"


def read_scenes(folder, fetch):
    seen = {}
    for i in range(8):
        for j in range(11):
            box = [
                round(v, 2)
                for v in (-122.6 + 0.5 * i, 34.8 + 0.5 * j, -122.1 + 0.5 * i, 35.3 + 0.5 * j)
            ]
            base = folder / "archives" / f"archive_{box[0]}_{box[1]}"
            for f in search(base, STAC_COLS, box, "2024-08-01/2026-11-21", fetch):
                if date.fromisoformat(f["properties"]["datetime"][:10]) > LAST_DAY:
                    continue
                key = (f["id"], f["collection"])
                if key in seen:
                    t = seen[key]
                    require(
                        f["geometry"] == t["geometry"]
                        and all(
                            f["properties"].get(k) == t["properties"].get(k)
                            for k in ("cm:pod", "cm:scene:cloud_cover_pct", "platform", "datetime")
                        ),
                        key,
                    )
                seen[key] = f
    return sorted(seen.values(), key=lambda f: STAC_COLS.index(f["collection"]))


def groups(data):
    out = defaultdict(list)
    for r in data:
        old = str(r["pod50"]) if r["pod50"] is not None else ""
        out[str(r["day"]), r["cloud"], old].append(r)
    return out


def rebuild(folder, fetch, data):
    require(folder.resolve() != PASSES.parent, "use a separate raw data directory")
    cadd = download(folder / "CADD.xlsx", CADD, fetch)
    require(hashlib.sha256(cadd.read_bytes()).hexdigest() == HASHES["CADD.xlsx"], "CADD version")
    plumes = download(folder / "plumes.csv", PLUMES, fetch)
    points = {f["cid"]: f for f in load_cadd(cadd)[0]}
    with PASSES.open(newline="") as fh:
        archive = {x.split(":")[0] for r in csv.DictReader(fh) for x in r["plumes"].split(";") if x}
    with plumes.open(newline="") as fh:
        live = {
            r["plume_id"]: r
            for r in csv.DictReader(fh)
            if r["region"] == "California"
            and "4B" in r["ipcc_sector"]
            and date.fromisoformat(r["datetime"][:10]) <= LAST_DAY
        }
    require(archive <= live.keys(), "prior plume disappeared")
    for key in live.keys() - archive:
        q = live[key]
        distance = min(
            haversine(float(q["plume_latitude"]), float(q["plume_longitude"]), p["lat"], p["lon"])
            for p in points.values()
        )
        print(
            "Additional record, nearest m", q["datetime"][:10], round(distance, 1), file=sys.stderr
        )
        require(distance > 1500, "new in-range record")

    features = read_scenes(folder, fetch)
    newest = {f["id"]: f for f in latest(features)}
    print("Distinct products and scene IDs", len(features), len(newest), file=sys.stderr)
    file = folder / "dairy_stac.json"
    file.write_text(json.dumps({"features": features}))
    for legacy in (True, False):
        dest = folder / ("passes_legacy.csv" if legacy else "passes_latest.csv")
        with redirect_stdout(sys.stderr):
            build(
                SimpleNamespace(
                    scenes=file,
                    fetch_scenes=False,
                    plumes=plumes,
                    cadd=cadd,
                    control=False,
                    out=dest,
                    legacy=legacy,
                )
            )
        if legacy:
            require(dest.read_bytes() == PASSES.read_bytes(), "legacy table changed")
    require(hashlib.sha256(dest.read_bytes()).hexdigest() == DIGEST, "latest snapshot changed")
    actual = load_passes(dest, 1000, 25)

    # Independently verify that each original clear pass has one unique scene ID.
    by_day = defaultdict(list)
    for f in features:
        p = f["properties"]
        cloud = p.get("cm:scene:cloud_cover_pct")
        if cloud is not None and cloud < 25:
            by_day[p["datetime"][:10], str(round(float(cloud), 1))].append(f)

    def covers(f, r):
        pt = points[r["cid"]]
        require(f["geometry"]["type"] == "Polygon", "unexpected geometry")
        return in_polygon(pt["lon"], pt["lat"], f["geometry"]["coordinates"])

    rows = []
    for (day, cloud, pod), passes in sorted(groups(data).items()):
        ids = set()
        for row in passes:
            (scene,) = {f["id"] for f in by_day[day, cloud] if covers(f, row)}
            ids.add(scene)
        (scene,) = ids
        f = newest[scene]
        p = f["properties"]
        require(
            (p["datetime"][:10], str(round(float(p["cm:scene:cloud_cover_pct"]), 1)))
            == (day, cloud),
            "scene cloud or date changed",
        )
        removed = sorted(r["cid"] for r in passes if not covers(f, r))
        rows.append(
            {
                "day": day,
                "cloud_pct": cloud,
                "old_pod": pod,
                "latest_pod": str(round(p["cm:pod"]["0.5"], 1)),
                "outside": " ".join(removed),
            }
        )
    output = apply_versions(data, rows)
    require(
        len(actual) == len(output)
        and all(all(r[k] == v for k, v in a.items()) for r, a in zip(output, actual)),
        "rebuild disagrees",
    )
    return rows


def apply_versions(data, rows):
    index = {(r["day"], r["cloud_pct"], r["old_pod"]): r for r in rows}
    days = groups(data)
    require(index.keys() == days.keys() and len(rows) == len(days) == 53, "crosswalk")
    output = []
    changes = Counter()
    for key, rr in days.items():
        t = index[key]
        outside = set(t["outside"].split())
        require(outside <= {r["cid"] for r in rr}, "unmatched removal")
        for r in rr:
            if r["cid"] in outside:
                require(not r["hit"], "lost detection")
                changes["outside"] += 1
                continue
            pod = float(t["latest_pod"])
            changes[
                "filled" if r["pod50"] is None else "same" if r["pod50"] == pod else "updated"
            ] += 1
            output.append(dict(r, pod50=pod))
    require(
        changes == {"outside": 13, "filled": 586, "same": 213, "updated": 428}, "version counts"
    )
    return sorted(output, key=lambda v: (v["cid"], v["day"]))


def report(data):
    from dairy_matching import results

    print(
        "Clear passes, facilities, median POD50",
        len(data),
        len({r["cid"] for r in data}),
        median(r["pod50"] for r in data),
    )
    print("MH", mh_ratio(data))
    for g in ("digester", "none", "later"):
        group = [r for r in data if r["group"] == g]
        print(g, len(group), len({r["cid"] for r in group}), sum(r["hit"] for r in group))
    both = [r for r in data if r["hit"] and not r["unquantified"]]
    print("Below POD50", sum(r["q"] < r["pod50"] for r in both), "of", len(both))
    balanced = defaultdict(list)
    for r in data:
        if r["county"] == "Kings" and str(r["day"]) in ("2024-10-15", "2026-11-06"):
            balanced[r["cid"]].append(r)
    common = {cid: vs for cid, vs in balanced.items() if len(vs) == 2}
    require(
        {cid for cid, vs in common.items() if vs[0]["group"] == "later"}
        == {"10080", "10267", "10608", "11675"},
        "Kings projects",
    )
    require(
        len(common) == 20
        and all(
            [r["pod50"] for r in vs] == [120.9, 118.9] and not any(r["hit"] for r in vs)
            for vs in common.values()
        ),
        "Kings scenes",
    )
    comparison = [r for r in data if r["group"] != "later"]
    scenes = {(r["day"], r["cloud"], r["pod50"]) for r in comparison}
    require(len(scenes) == 50, "comparison scenes")
    for cap in (110, 125, 150):
        for site in (False, True):
            print(*results("updated", comparison, cap, site))
        if cap == 110:
            continue
        upper = []
        mh = []
        for scene in sorted(scenes):
            sample = [r for r in comparison if (r["day"], r["cloud"], r["pod50"]) != scene]
            res = results("leave one", sample, cap, True)
            upper.append(100 * res[9] / res[4])
            mh.append(mh_ratio(sample))
        print(
            "Leave one scene out",
            cap,
            "nonnegative upper",
            sum(v >= 0 for v in upper),
            "of",
            len(upper),
            "max pp",
            float(max(upper)),
            "MH",
            min(mh),
            max(mh),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.fetch and args.raw is None:
        parser.error("--fetch requires --raw DIR")
    data = cohort()
    with OUT.open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    if args.raw:
        require(rows == rebuild(args.raw, args.fetch, data), "crosswalk changed")
    report(apply_versions(data, rows))


if __name__ == "__main__":
    main()
