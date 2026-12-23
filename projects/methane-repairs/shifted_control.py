"""Compare matched and unmatched shifted-plume controls. See SHIFTED_CONTROL.md."""

import argparse
import csv
import hashlib
import itertools
import math
import sys
from collections import defaultdict
from pathlib import Path

from duration import implied_days
from duration_catalog import RADII, cluster_and_score, load_basin
from recurrence import inside, metres

from tanager_public import require

OUT = Path(__file__).with_suffix(".csv")
BOX = (-104.6, 31.0, -101.5, 33.2)
SHA = {
    "plumes": "4b8792d0aecbebcc91376188ed06e46cdff3c8e382a03e183415f6770a014651",
    "scenes": "ed178533f89c0217e26c0a62afb0128de21c6c14cea3e95ea081451f5a37511c",
}


def boundaries(poly, shift):
    """Azimuths where the control circle intersects straight polygon sides."""
    for (x, y), (u, v) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = u - x, v - y
        length2 = dx * dx + dy * dy
        if length2 == 0:
            continue
        b = x * dx + y * dy
        disc = b * b - length2 * (x * x + y * y - shift * shift)
        if disc > 0:
            for t in ((-b - math.sqrt(disc)) / length2, (-b + math.sqrt(disc)) / length2):
                if 0 <= t <= 1:
                    yield math.atan2(y + dy * t, x + dx * t) % math.tau


def angular(polys, points, shift, radius):
    """Fractions of the circle covered, with a hit, and with both."""
    cuts = {0.0, math.tau}
    for poly in polys:
        cuts.update(boundaries(poly, shift))
    near = []
    for x, y in points:
        d = math.hypot(x, y)
        if abs(shift - d) >= radius:
            continue
        phi = math.atan2(y, x)
        half = math.acos(min(1, (shift * shift + d * d - radius * radius) / (2 * shift * d)))
        cuts.update(((phi - half) % math.tau, (phi + half) % math.tau))
        near.append((x, y))
    arc = hit = joint = 0.0
    cuts = sorted(cuts)
    for left, right in itertools.pairwise(cuts):
        mid = (left + right) / 2
        x, y = shift * math.cos(mid), shift * math.sin(mid)
        covered = any(inside(x, y, ring) for ring in polys)
        seen = any((x - u) ** 2 + (y - v) ** 2 < radius**2 for u, v in near)
        weight = (right - left) / math.tau
        arc += weight * covered
        hit += weight * seen
        joint += weight * covered * seen
    return arc, hit, joint


def trial(row, byp, byc, radius, shift):
    lat, lon = row["anchor"]
    scale = 111320 * math.cos(math.radians(lat))

    def local(x, y):
        return ((x - lon) * scale, (y - lat) * 111320)

    d = row["next_d"]
    polys = [[local(x, y) for x, y in ring] for ring in byc[d] if inside(lon, lat, ring)]
    require(polys, "missing covering scene")
    pts = [local(x, y) for y, x in byp[d]]
    count = sum(x * x + y * y <= radius**2 for x, y in pts)
    require(count or not row["hit_next"], "assigned outside disk")
    require(count == sum(metres(p, row["anchor"]) <= radius for p in byp[d]), "disk edge")
    ext = shift + radius
    w, s, e, n = BOX
    inner = min((lon - w) * scale, (e - lon) * scale, (lat - s) * 111320, (n - lat) * 111320) >= ext
    cover, hit, both = angular(polys, pts, shift, radius)
    return (inner, row["gap"], row["hit_next"], count, cover, hit, both)


def aggregate(permian):
    plumes, scenes = load_basin(permian, "permian")
    byp, byc = defaultdict(list), defaultdict(list)
    for d, lat, lon, _ in plumes:
        byp[d].append((lat, lon))
    for d, cloud, _, rings, _ in scenes:
        if cloud < 25:
            byc[d].extend(rings)
    for radius in RADII:
        scored = cluster_and_score(plumes, scenes, radius)
        shifts = [5000] if radius != 2000 else [5000, 7500, 10000, 15000, 20000]
        for shift in shifts:
            vals = [trial(row, byp, byc, radius, shift) for row in scored]
            for inner in (0, 1):
                for cutoff in (0, 7):
                    sample = [r for r in vals if r[0] >= inner and r[1] > cutoff]
                    n = len(sample)
                    # Each anchor gets the same weight, even at a scene edge.
                    positive = [r for r in sample if r[4] > 1e-12]
                    yield {
                        "shift_m": shift,
                        "radius_m": radius,
                        "interior": inner,
                        "gap_gt_days": cutoff,
                        "n": n,
                        "assigned": sum(r[2] for r in sample),
                        "any_hit": sum(r[3] > 0 for r in sample),
                        "multiple": sum(r[3] >= 2 for r in sample),
                        "with_arc": len(positive),
                        "arc_hits": sum(r[3] > 0 for r in positive),
                        "arc_multiple": sum(r[3] >= 2 for r in positive),
                        "mean_coverage": format(sum(r[4] for r in sample) / n, ".8f"),
                        "unrestricted_control": format(sum(r[5] for r in sample) / n, ".8f"),
                        "covered_control": format(
                            sum(r[6] / r[4] for r in positive) / len(positive), ".8f"
                        ),
                    }


def bounds(hits, multi, background):
    """One record gets at most one origin. Inputs may be counts or probabilities."""
    require(0 <= multi <= hits and 0 <= background <= hits, "inconsistent origins")
    low = hits - background
    return low, min(hits, low + multi)


def report(rows):
    require(len(rows) == 44, "row count")
    minimum = implied_days(18000, 3266, 4.29, 84)
    for r in rows:
        n, hits, multi = [int(r[k]) for k in ["with_arc", "arc_hits", "arc_multiple"]]
        b = float(r["covered_control"])
        low, high = bounds(hits / n, multi / n, b)
        if r["gap_gt_days"] != "7" or r["interior"] != "0":
            continue
        print(
            f"shift {r['shift_m']} radius {r['radius_m']} any {hits}/{n} multi {multi} control {100 * b:.4f}% "
            f"original {100 * low:.4f} to {100 * high:.4f}% conditional upper {90 * high:.4f} d"
        )
        if r["radius_m"] == "2000" and r["shift_m"] == "5000":
            require((hits, multi, n) == (77, 15, 474), "two-km totals")
            threshold = hits / n + multi / n - minimum / 90
            count = math.floor(threshold * n) + 1
            require(
                bounds(hits, multi, count)[1] * 90 / n
                < minimum
                <= bounds(hits, multi, count - 1)[1] * 90 / n,
                "integer crossing",
            )
            print(
                f"Raw {90 * hits / n:.4f}, background must exceed {100 * threshold:.4f}%, minimum count {count}"
            )


def verify():
    require(angular([[(-2, -2), (2, -2), (2, 2), (-2, 2)]], [], 1, 0.5) == (1.0, 0.0, 0.0), "full")
    a, b, j = angular([[(0, -2), (2, -2), (2, 2), (0, 2)]], [(1, 0), (1, 0)], 1, 0.5)
    require(
        abs(a - 0.5) < 1e-12 and abs(b - math.acos(0.875) / math.pi) < 1e-12 and b == j, "overlap"
    )
    a, b, j = angular([[(-2, -2), (0, -2), (0, 2), (-2, 2)]], [(1, 0)], 1, 0.5)
    require(abs(a - 0.5) < 1e-12 and b > 0 and j == 0, "disjoint")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path)
    p.add_argument("--write-csv", action="store_true", help="print recomputed rows on stdout")
    args = p.parse_args()
    verify()
    if args.write_csv and not args.data_dir:
        p.error("Need --data-dir for --write-csv")
    if args.data_dir:
        for suffix, sha in SHA.items():
            path = args.data_dir / f"permian_{suffix}.json"
            if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
                print(f"{suffix} differs from Dec 20 archive", file=sys.stderr)
        rows = [{k: str(v) for k, v in q.items()} for q in aggregate(args.data_dir)]
        if args.write_csv:
            w = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
            return
        with OUT.open(newline="") as f:
            require(rows == list(csv.DictReader(f)), "archive results changed")
    with OUT.open(newline="") as f:
        results = list(csv.DictReader(f))
    report(results)


if __name__ == "__main__":
    main()
