"""Research use under https://carbonmapper.org/terms. Data by Carbon Mapper®.

Cross-check a power-outlet screen with dated solid-waste detections. No plume
emission rate is used. Inputs and public research license are in README.md.
"""
import argparse
import csv
from collections import defaultdict
from datetime import date
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outlets"))
from outlets import NET, distance, room, rows, screen

REFERENCE = "b32c273ae77c266d4686425298cff5c9177dcbb6d78602ca287308ea48ca7dce"
SPLIT = date(2026, 4, 30)


def read_plumes(file, updated):
    digest = sha256(file.read_bytes()).hexdigest()
    print("Carbon Mapper SHA256", digest)
    if digest != REFERENCE and not updated:
        raise ValueError("Catalog changed. Verify coverage and fields, then use --updated.")
    with file.open(encoding="utf-8-sig", newline="") as stream:
        data = list(csv.DictReader(stream))
    assert len({r["plume_id"] for r in data}) == len(data)
    assert all(r["instrument"] == "tan" and r["gas"] == "CH4" for r in data)
    selected = []
    for row in data:
        if row["country"] != "United States" or row["ipcc_sector"] != "Solid Waste (6A)":
            continue
        selected.append(dict(J=float(row["plume_latitude"]), K=float(row["plume_longitude"]),
                             day=date.fromisoformat(row["datetime"][:10]),
                             public=date.fromisoformat(row["published_at"][:10]),
                             modified=date.fromisoformat(row["modified"][:10]),
                             key=row["plume_id"]))
    print("All rows, US 6A, last observation, last publication", len(data), len(selected),
          max(r["day"] for r in selected), max(r["public"] for r in selected))
    return selected


def assign(items, facilities):
    matched = defaultdict(list)
    ambiguous = 0
    for row in items:
        distances = [(distance(row, f), f["B"]) for f in facilities
                     if abs(float(f["J"]) - row["J"]) < .02]
        # Refuse ambiguous matches, including competitors outside the 107.
        near = [(km, site) for km, site in distances if km <= 2]
        if len(near) == 1:
            km, site = near[0]
            matched[site].append(dict(row, km=km))
        elif near:
            ambiguous += 1
    print("Ambiguous rows excluded across all US sites", ambiguous)
    return matched


def qualify(points, radius=1., repeat=.15, days=7, holdout=False):
    """Require a close pair of plume origins recorded on distinct days."""
    ordered = sorted((r for r in points if r["km"] <= radius), key=lambda r: (r["day"], r["key"]))
    pairs = []
    for a, b in combinations(ordered, 2):
        if (b["day"] - a["day"]).days < days:
            continue
        span = distance(a, b)
        if span <= repeat:
            pairs.append((a, b, span))
    # Retrospective split using only observations then publicly available
    # and unmodified since. Require a later observation near an early endpoint.
    if holdout:
        early = [(a, b, d) for a, b, d in pairs if
                 max(b["day"], a["modified"], b["modified"], a["public"], b["public"]) <= SPLIT]
        endpoints = {p["key"] for a, b, _ in early for p in (a, b)}
        pairs = [(a, b, d) for a, b, d in pairs if a["key"] in endpoints and b["day"] > SPLIT]
    return max(pairs, key=lambda z: (z[1]["day"], -z[2])) if pairs else None


def outlet(site, gain=.1, uptime=.93, prior=True):
    baseline = dict(site, net=max(site["net"], site["old"])) if prior else site
    return NET * min(gain * site["col"], max(0., room(baseline, uptime) - site["flare"]))


def run(sites, matches, destination, shifted):
    def points(s):
        return matches[s["landfill"]]

    # Compare the entire buyer screen with and without pre-existing detections.
    cuts = [
        ("one_day_2km", dict(radius=2), True),
        ("one_day_1km", {}, True),
        ("paired_2km", dict(radius=2), False),
        ("paired_1km", {}, False),
        ("paired_500m", dict(radius=.5), False),
        ("paired_75m_separation", dict(repeat=.075), False),
        ("paired_30d", dict(days=30), False),
        ("april_split", dict(holdout=True), False),
    ]
    out = []
    for label, kwargs, single in [("all_outlets", {}, False)] + cuts + [
            (k, {}, False) for k in shifted]:
        if label == "all_outlets":
            take = sites
        elif label in shifted:
            take = [s for s in sites if qualify(shifted[label][s["landfill"]])]
        elif single:
            take = [s for s in sites if any(p["km"] <= kwargs.get("radius", 1.) for p in points(s))]
        else:
            take = [s for s in sites if qualify(points(s), **kwargs)]
        counts = [sum(outlet(s, **opt) * (price - 35) > 50000 for s in take)
                  for opt, price in [({"prior": False}, 75), ({}, 75),
                                     ({"gain": .05, "uptime": .8}, 75),
                                     ({"gain": .05, "uptime": .8}, 50)]]
        out.append([label, len(take), *counts])
    destination.mkdir(exist_ok=True, parents=True)
    with (destination / "checks.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["selection", "n", "positive_2025", "positive_higher_year",
                    "positive_higher_year_5pct_80uptime", "positive_higher_year_5pct_80uptime_50USD"])
        w.writerows(out)
    for row in out:
        print(*row)
    with (destination / "pairs.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["EIA_ID", "LMOP_ID", "days_1km", "date_a", "date_b", "separation_m",
                    "repeat_after_april", "higher_year_MWh", "stress_MWh", "stress_break_even_USD_MWh"])
        for s in sorted(sites, key=lambda s: -outlet(s, .05, .8)):
            pair = qualify(points(s))
            if not pair or outlet(s) * 40 <= 50000:
                continue
            a, b, d = pair
            stress = outlet(s, .05, .8)
            w.writerow([s["id"], s["landfill"], len({p["day"] for p in points(s) if p["km"] <= 1}),
                        a["day"], b["day"], round(d * 1000), int(bool(qualify(points(s), holdout=True))),
                        round(outlet(s)), round(stress), round(35 + 50000 / stress, 2) if stress else ""])
            print(s["id"], a["key"], b["key"], "meters apart", round(d * 1000, 1))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("catalog", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--updated", action="store_true", help="New research run on a changed catalog")
    args = p.parse_args()
    sites = [s for s in screen(args.inputs)[1] if .8 <= s["ratio"] <= 1.2]
    assert len(sites) == len({s["landfill"] for s in sites}) == 107
    f = list(rows(args.inputs / "landfilllmopdata.xlsx", None, "B J K", 2))[1:]
    facilities = [r for r in f if r.get("J") and r.get("K")]
    assert len(facilities) == 2323
    plumes = read_plumes(args.catalog, args.updated)
    # Displace the entire catalog about 5.56 km. Distinct days and clustering
    # stay intact. The result checks gross spatial specificity, not attribution.
    shifted = {label: assign([dict(p, J=p["J"] + shift) for p in plumes], facilities)
               for label, shift in (("north", .05), ("south", -.05))}
    run(sites, assign(plumes, facilities), args.output, shifted)
    # Check the JED screen independently from EPA gas volume and the utility's
    # maximum reported Holopaw output. This is a five-year hurdle, not a forecast.
    jed, = [s for s in sites if s["id"] == "60701"]
    capacity = min(jed["limit"], .93 * jed["gross"]) * .80 * 8760
    conversion = .449 * 365 * 1e6 * 1012 / 11250 * .93 / 1000
    mwh = .05 * 3.884 * conversion
    room_mwh = capacity - max(38280, 42895, 40837, 45567, 45270) - .597 * conversion
    assert room_mwh > mwh and abs(outlet(jed, .05, .80) - mwh) < 1e-5
    print("JED higher hurdle room, stress MWh and two margins",
          *(round(x, 2) for x in (room_mwh, mwh, 40*mwh-50000, 15*mwh-50000)))


if __name__ == "__main__":
    main()
