"""Exploratory directional contrast on reprocessed overpasses. No gas retrieval."""
import argparse
import csv
import math
from pathlib import Path

import numpy as np
from pyproj import Proj

from cases import CASES, load_archive
from collect import choose

ANGLES = np.arange(16)*22.5
OFFSETS = [(0, 0), (0, 25), (0, -25), (25, 0), (-25, 0),
           (18, 18), (18, -18), (-18, 18), (-18, -18)]
REFS = ("both", "before", "after")
RADIUS = 19


def strips():
    y, x = np.mgrid[-RADIUS:RADIUS+1, -RADIUS:RADIUS+1]
    masks = []
    for phi in np.radians(ANGLES):
        forward = x*np.sin(phi) - y*np.cos(phi)
        cross = x*np.cos(phi) + y*np.sin(phi)
        shell = (forward >= 2-1e-9) & (forward <= 16+1e-9)
        width = 1.25 + .15*forward
        centre = shell & (np.abs(cross) <= width+1e-9)
        side = shell & (np.abs(cross) > width+.5+1e-9) & (np.abs(cross) <= 2*width+.5+1e-9)
        masks.extend([centre, side & (cross < 0), side & (cross > 0)])
    return np.array(masks, dtype=np.float64).reshape(48, -1)


MASKS = strips()


def directional(excess):
    # Apply the same orientation search and minimum coverage at all centres.
    start = 50-RADIUS
    end = 50+RADIUS+1
    pixels = np.array([excess[start+i:end+i, start+j:end+j]
                       for i, j in OFFSETS]).reshape(9, -1)
    valid = np.isfinite(pixels)
    counts = np.einsum("ij,kj->ik", valid, MASKS)
    sums = np.einsum("ij,kj->ik", np.where(valid, pixels, 0.), MASKS)
    avg = np.where(counts >= .8*MASKS.sum(axis=1), sums/np.maximum(counts, 1), np.nan)
    contrasts = avg[:, 0::3] - (avg[:, 1::3]+avg[:, 2::3])/2
    winners = []
    for values in contrasts:
        if np.isfinite(values).sum() < 12:
            winners.append((None, None))
        else:
            k = int(np.nanargmax(values))
            winners.append((round(float(values[k]), 9), float(ANGLES[k])))
    score, angle = winners[0]
    controls = [pair[0] for pair in winners[1:]]
    return score, angle, controls


def ratio(path):
    with np.load(path, allow_pickle=False) as data:
        a, b = (data[k].astype(float)-1000 for k in ("swir16", "swir22"))
        good = (a > 400) & (b > 400) & np.isin(data["scl"], (4, 5))
        values = np.full(a.shape, np.nan)
        values[good] = np.log(a[good]/b[good])
        return values


class Background:
    def __init__(self, rows, images):
        self.days = {r["day"]: images[r["scene"]] for r in rows if r["day_best"] == "1"}
        if len(self.days) >= 5:
            self.sorted = np.sort(np.array(list(self.days.values())), axis=0)
            self.n = np.isfinite(self.sorted).sum(axis=0)

    def excluding(self, day):
        if len(self.days) < 5:
            return np.full((101, 101), np.nan)
        removed = self.days.get(day, np.nan)
        n = self.n - np.isfinite(removed)
        # If the removed value would precede a requested order statistic,
        # take the next one instead. Ties do not affect this choice.
        def at(index):
            return np.take_along_axis(self.sorted, index[None, :, :], axis=0)[0]

        def kth(j):
            j = np.maximum(j, 0)
            return at(j + (removed <= at(j)))

        middle = (kth((n-1)//2)+kth(n//2))/2
        return np.where(n >= 5, middle, np.nan)


def downwind(r, labels, convergence):
    label = labels.get((r["platform"], r["datatake"], r["orbit"], CASES[r["case"]][1]))
    if not label or not label["wind_u"] or not label["wind_v"]:
        return None
    u, v = float(label["wind_u"]), float(label["wind_v"])
    if not math.isfinite(u+v) or math.hypot(u, v) <= .5:
        return None
    return (math.degrees(math.atan2(u, v))-convergence) % 360


def score_site(cache, sid, source, labels, rows):
    candidates = [r for r in rows if r["case"] == sid and r["pass_best"] == "1"
                  and r["period"] != "exclude" and r["primary"] == "1"]
    epsg = {f["properties"]["proj:epsg"] for f in choose(cache, sid)}
    assert len(epsg) == 1
    geo = Proj("EPSG:"+str(epsg.pop()))
    conv = geo.get_factors(float(source["lon"]), float(source["lat"])).meridian_convergence
    for orbit in sorted({r["orbit"] for r in candidates}):
        block = [r for r in candidates if r["orbit"] == orbit]
        images = {r["scene"]: ratio(cache/sid/(r["scene"]+".npz")) for r in block}
        for period in REFS:
            pool = [r for r in block if period in ("both", r["period"])]
            background = Background(pool, images)
            for r in block:
                excess = images[r["scene"]] - background.excluding(r["day"])
                score, angle, controls = directional(excess)
                wind = downwind(r, labels, conv)
                error = (round(abs((angle-wind+180) % 360-180), 2)
                         if angle is not None and wind is not None else None)
                yield dict(case=sid, scene=r["scene"], reference=period,
                           ref_days=len(background.days)-(r["day"] in background.days),
                           score=score, heading=angle, wind_error_deg=error,
                           **{f"offset_{j}": value for j, value in enumerate(controls, 1)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sources, labels = load_archive(args.archive)
    with args.ledger.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    with args.output.open("x", newline="") as handle:
        writer = None
        for sid in CASES:
            for item in score_site(args.cache, sid, sources[sid], labels[sid], rows):
                if writer is None:
                    writer = csv.DictWriter(handle, fieldnames=list(item), lineterminator="\n")
                    writer.writeheader()
                writer.writerow(item)
