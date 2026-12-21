"""Count distinct origins that one square cannot cover. Emit only aggregates.

Usage: python3 footprints.py cm_tan_global_plumes.csv landfilllmopdata.xlsx
Data by Carbon Mapper®. Non-commercial use. See README.md for dates and sources.
"""
import csv
import math
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from records import read_xlsx_sheet

# Final date present in this global extract. The issue date is not the scene date.
END = "2026-11-18"
DIAGONAL = 600 * 0.3048 * math.sqrt(2)


def earth(lat, lon):
    """WGS84 XYZ on the reference ellipsoid. Chord distance bounds surface distance below."""
    phi, lam = math.radians(float(lat)), math.radians(float(lon))
    f = 1 / 298.257223563
    ecc2 = f * (2 - f)
    n = 6378137 / math.sqrt(1 - ecc2 * math.sin(phi)**2)
    return (n * math.cos(phi) * math.cos(lam),
            n * math.cos(phi) * math.sin(lam),
            n * (1 - ecc2) * math.sin(phi))


def plumes(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f)
                if r["country"] == "United States" and r["region"] == "California"
                and r["ipcc_sector"] == "Solid Waste (6A)" and r["gas"] == "CH4"
                and r["instrument"] == "tan" and r["datetime"][:10] <= END]
    if not rows or len({r["plume_id"] for r in rows}) != len(rows):
        raise ValueError("No California 6A rows or repeated plume ID")
    return rows


def reference(path):
    coords, gas = {}, set()
    for row in read_xlsx_sheet(path, "LMOP Database"):
        if row["State"] != "CA" or not (row.get("Latitude") and row.get("Longitude")):
            continue
        key = row["Landfill ID"]
        if not key or key in coords:
            raise ValueError("Missing or repeated LMOP ID")
        coords[key] = earth(row["Latitude"], -abs(float(row["Longitude"])))
        if row["LFG Collection System In Place?"] == "Yes":
            gas.add(key)
    return coords, gas


def lower_bound(points, cutoff):
    """Largest subset of origins separated pairwise by more than cutoff."""
    # Six origins at most in the snapshot. No solver tolerance or orientation choice.
    for n in range(len(points), 0, -1):
        for subset in combinations(points, n):
            if all(math.dist(a, b) > cutoff for a, b in combinations(subset, 2)):
                return n
    raise ValueError("Empty capture")


def analyze(rows, sites, gas):
    observations = []
    by_scene = {}
    for r in rows:
        p = earth(r["plume_latitude"], r["plume_longitude"])
        scene = r["plume_id"].rsplit("-", 1)[0]
        if by_scene.setdefault(scene, r["datetime"]) != r["datetime"]:
            raise ValueError("More than one time for the same scene")
        (d, key), (second, _) = sorted((math.dist(p, v), k) for k, v in sites.items())[:2]
        observations.append((d, key, second, r["mission_phase"], scene, p))
    for phase, end, exclude in [("production", 2000, 2000), ("production", 1700, 2300),
                                ("production", 1000, 2000), ("all", 2000, 2000)]:
        groups, counts = defaultdict(list), Counter()
        for d, key, second, mission, scene, p in observations:
            if phase != "all" and mission != phase:
                continue
            if d > end:
                counts["outside"] += 1
            elif second <= exclude:
                counts["ambiguous"] += 1
            elif key not in gas:
                counts["no collection flag"] += 1
            else:
                counts["retained"] += 1
                groups[key, scene].append(p)
        print(f"{phase}, nearest <= {end} m, runner-up > {exclude} m", dict(counts))
        print(len({key for key, _ in groups}), "LMOP points,", len(groups), "point-scenes,",
              sum(len(g) > 1 for g in groups.values()), "with multiple origins")
        for allowance in [0, 50, 100]:
            # Round UP to a multiple of 10 m. Count strictly separated pairs only.
            cutoff = math.ceil((DIAGONAL + 2 * allowance) / 10) * 10
            needs = {k: lower_bound(v, cutoff) for k, v in groups.items()}
            separate = [k for k, n in needs.items() if n > 1]
            print(f"  >{cutoff} m", len(separate), "point-scenes at",
                  len({k for k, _ in separate}), "points.",
                  "Bound counts", dict(sorted(Counter(needs.values()).items())))


if __name__ == "__main__":
    obs = plumes(sys.argv[1])
    coords, equipped = reference(sys.argv[2])
    print(len(coords), "reference points,", len(equipped), "marked collection")
    print(len(obs), "origins", Counter(r["mission_phase"] for r in obs))
    analyze(obs, coords, equipped)
