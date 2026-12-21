"""Count optical opportunities, independent of any spectral anomaly statistic."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

from cases import CASES, dates, load_archive, phase, product_key
from collect import choose
from window import location

INNER = np.s_[40:61, 40:61]
FULL = 101*101
CENTRAL = 21*21


def passes(mask, sun, local=.9, whole=.8, centre=True):
    return int(sun >= 20 and (not centre or mask[50, 50]) and
               mask[INNER].sum() >= local*CENTRAL and mask.sum() >= whole*FULL)


def observe(path, sun):
    with np.load(path, allow_pickle=False) as data:
        scl = data["scl"]
        land = np.isin(scl, (4, 5))
        assert scl.shape == (101, 101)
        row = dict(centre_class=int(scl[50, 50]), near_land=int(land[INNER].sum()),
                   all_land=int(land.sum()), bands=int("swir16" in data))
        if row["bands"]:
            a, b = data["swir16"], data["swir22"]
            assert a.shape == b.shape == land.shape
            # Scale 0.0001 and offset -0.1. Compare integers at the threshold.
            bright = (a > 1400) & (b > 1400)
            usable = land & bright
            row.update(centre_ok=int(usable[50, 50]), near_ok=int(usable[INNER].sum()),
                       all_ok=int(usable.sum()))
        else:
            assert not land[INNER].any()
            # No possible primary pass. Full-window brightness remains unobserved.
            bright = usable = np.zeros_like(land)
            row.update(centre_ok=0, near_ok=0, all_ok="")
        row.update(primary=passes(usable, sun), loose=passes(usable, sun, .70, .60),
                   tight=passes(usable, sun, 1, .95), no_centre=passes(usable, sun, centre=False),
                   scl_only=passes(land, sun))
        return row


def quality(r):
    return (r["primary"], r["centre_ok"], r["near_ok"], r["all_ok"] or 0,
            r["all_land"], r["sun_deg"], r["scene"])


def days_apart(a, b):
    # Map both to the same leap year, including February 29.
    diff = abs((date.fromisoformat(a).replace(year=2000) -
                date.fromisoformat(b).replace(year=2000)).days)
    return min(diff, 366-diff)


def linked(rows, require_platform):
    positives = [r for r in rows if r["pass_best"] and r["listed"] and r["primary"]
                 and r["period"] == "before"]
    for r in rows:
        options = []
        if r["period"] == "after" and r["primary"]:
            for p in positives:
                gap = days_apart(r["day"], p["day"])
                if (r["orbit"] == p["orbit"] and gap <= 30 and
                        (not require_platform or r["platform"] == p["platform"])):
                    options.append((gap, p["scene"]))
        r["nearest_same_platform" if require_platform else "nearest"] = (
            min(options)[1] if options else "")


def one_site(root, sid, source, labels):
    fs = choose(root, sid)
    assert len({(f["properties"]["proj:epsg"], location(f, source)) for f in fs}) == 1
    rows = []
    refs = set()
    by_pass, by_day = defaultdict(list), defaultdict(list)
    for f in sorted(fs, key=lambda a: a["id"]):
        props = f["properties"]
        key = product_key(props["s2:product_uri"])
        refs.add(key)
        day = date.fromisoformat(props["datetime"][:10])
        lo, hi = dates(sid)
        assert lo <= day <= hi and key[1][:8] == day.strftime("%Y%m%d")
        sun = float(props["view:sun_elevation"])
        path = root/sid/(f["id"]+".npz")
        if not path.exists():
            raise ValueError(f"Incomplete cache. Missing {f['id']}")
        row = dict(case=sid, scene=f["id"], day=str(day), period=phase(sid, day),
                   platform=key[0], datatake=key[1], orbit=key[2],
                   sun_deg=round(sun, 3), listed=int(key in labels))
        row.update(observe(path, sun))
        row.update(pass_best=0, day_best=0)
        rows.append(row)
        by_pass[key].append(row)
        by_day[day].append(row)
    for group in by_pass.values():
        max(group, key=quality)["pass_best"] = 1
    for group in by_day.values():
        max(group, key=quality)["day_best"] = 1
    missing = labels.keys() - refs
    assert all(k[-1] != CASES[sid][1] for k in missing)
    print(sid, "granules, pass keys, days", len(rows), len(by_pass), len(by_day),
          "positive keys outside tile", len(missing))
    linked(rows, False)
    linked(rows, True)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sources, labels = load_archive(args.archive)
    rows = [r for sid in CASES for r in one_site(args.cache, sid, sources[sid], labels[sid])]
    with args.output.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
