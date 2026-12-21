"""Match the released MARS-S2L labels to mitigation cases. No network or imagery needed."""
from collections import Counter, defaultdict
from csv import DictReader, writer
from hashlib import sha256
from math import asin, atan2, cos, degrees, hypot, radians, sin, sqrt
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

from followup import rows
from timing import ZIP_SHA

HERE = Path(__file__).resolve().parent
TABLES = {
    "all": "799fa3272be6c313534c5d974894883db9f97874adb617eeaace1c8a4f9dc9b2",
    "plumes": "30cb278b9a7fca62e030d6efb7d362c28192f84421672203902ccd87eaaa2b5b",
}
CASE = "DZA_S_012"


def check(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Review the changed input {path}")


def messages(*args):
    print(*args, file=sys.stderr)


def point(r):
    return float(r["lat"]), float(r["lon"])


def distance(a, b):
    y, x = map(radians, point(a))
    v, u = map(radians, point(b))
    h = sin((y-v)/2)**2 + cos(y)*cos(v)*sin((x-u)/2)**2
    return 12742017.6*asin(sqrt(h))


def day(i):
    return i["tile_date"][:10]


def labelled(i):
    assert i["isplume"] in ("True", "False")
    return i["isplume"] == "True"


def usable(i):
    return i["observability"] == "clear"


def totals(items):
    return [len(items), len({day(i) for i in items}), sum(map(labelled, items))]


def catalogue(folder):
    for kind, key in TABLES.items():
        check(folder/f"validated_images_{kind}.csv", key)
    loc = defaultdict(list)
    images = {}
    by_tile = defaultdict(list)
    with (folder/"validated_images_all.csv").open(newline="") as handle:
        for i in DictReader(handle):
            assert i["id_loc_image"] not in images
            images[i["id_loc_image"]] = i
            loc[i["id_location"]].append(i)
            by_tile[i["tile"]].append(i)
    for group in loc.values():
        assert len({point(i) for i in group}) == 1
        assert len({i["tile"] for i in group}) == len(group)
    return loc, by_tile


def path(i):
    fields = i["tile"].split("_")
    return fields[0], tuple(fields[4:6]) if fields[0].startswith("S2") else fields[2]


def wind(i):
    u, v = float(i["wind_u"]), float(i["wind_v"])
    return hypot(u, v), degrees(atan2(u, v))


def compatible(i, j, same_model):
    if path(i) != path(j) or (same_model and i["wind_source"] != j["wind_source"]):
        return False
    a, b = wind(i)
    c, d = wind(j)
    return min(a, c) > .5 and abs(a-c) <= 1 and abs((b-d+180) % 360-180) <= 45


def season(group, tile):
    window = [i for i in group if day(i)[5:] > "10-15" and day(i)[:4] >= "2021" and usable(i)]
    past = [i for i in window if day(i)[:4] < "2024"]
    after = [i for i in window if day(i)[:4] == "2024"]
    for year in range(2021, 2025):
        images = [i for i in window if day(i)[:4] == str(year)]
        messages("Oct 16–Dec 31", year, "clear, days, positives", *totals(images))
    messages("prior split", Counter(i["split_name"] for i in past))
    for same in (False, True):
        found = [i for i in after if any(compatible(i, j, same) and labelled(j) for j in past)]
        messages("wind+track matches, same model", same, totals(found))
    other = [(i, distance(i, j)) for i in after for j in tile[i["tile"]]
             if i["id_location"] != j["id_location"] and usable(j) and labelled(j)]
    unique = {i["tile"]: i for i, _ in other}
    messages("other positive on same product", totals(list(unique.values())), "range m",
             round(min(x for _, x in other)), round(max(x for _, x in other)))
    messages("post platform mix", Counter(i["satellite"] for i in after))


def algeria(folder, group, tile, source, plumes, optical):
    sample = [i for i in group if day(i)[:4] == "2024"]
    assert all(i["split_name"] == "test_2023" for i in sample)
    positive = {i["id_loc_image"]: i for i in sample if labelled(i)}
    with (folder/"validated_images_plumes.csv").open(newline="") as f:
        records = list(DictReader(f))
    messages("shared plume UUIDs", len({r["id_plume"] for r in records} & plumes.keys()))
    linked = [r for r in records if r["id_loc_image"] in positive]
    assert Counter(r["id_loc_image"] for r in linked) == Counter(positive.keys())
    assert len({r["id_source"] for r in linked}) == 1
    for r in linked:
        assert r["tile"] == positive[r["id_loc_image"]]["tile"]
        assert r["validated"] == "True" and distance(r, source) < 1
    ids = Counter(r["tile"] for r in plumes.values() if r["source_id"] == CASE and
                  r["plume_date_utc"][:4] == "2024" and r["satellite"].startswith(("Sentinel-2", "Landsat")))
    assert ids == Counter(i["tile"] for i in positive.values())
    for r in linked:
        assert abs(float(positive[r["id_loc_image"]]["ch4_fluxrate"])-float(r["ch4_fluxrate"])) < .01
    portal = [r for r in plumes.values() if r["source_id"] == CASE and r["tile"] in ids]
    by_tile = {r["tile"]: float(r["ch4_fluxrate"]) for r in portal}
    messages("changed beyond rounding", sum(
        abs(float(i["ch4_fluxrate"])-by_tile[i["tile"]]) > .5 for i in positive.values()))

    def annual(items):
        return mean(float(r["ch4_fluxrate"]) for r in items)*24*365/1000

    by_day = defaultdict(list)
    for i in positive.values():
        by_day[day(i)].append(i)
    messages("nominal t per year, S2L images, equal days, portal products",
             annual(positive.values()), mean(annual(v) for v in by_day.values()), annual(portal))
    messages("DZA 2024 linked positives", len(positive), "latest", max(map(day, positive.values())))
    for a, b in (("01-01", "10-12"), ("10-13", "10-15"), ("10-16", "12-31")):
        group = [i for i in sample if a <= day(i)[5:] <= b]
        clear = [i for i in group if usable(i)]
        messages(a, b, "all", len(group), "clear, days, positives", *totals(clear))
        if a == "10-13":
            messages("transition day(s)", *map(day, clear))
    if optical.exists():
        with optical.open(newline="") as f:
            ledger = {(r["platform"], r["datatake"], r["orbit"]): r for r in DictReader(f)
                      if r["case"] == CASE and r["pass_best"] == "1" and r["day"][:4] == "2024"}
        comparisons = Counter()
        for i in sample:
            if i["satellite"].startswith("S2"):
                a, _, t, _, orbit, grid, _ = i["tile"].split("_")
                if grid != "T31SGR":
                    messages("excluded tile", grid, day(i))
                    continue
                r = ledger[(a, t, orbit)]
                assert r["day"] == day(i) and int(r["listed"]) == int(labelled(i))
                comparisons[(i["observability"], labelled(i), int(r["primary"]))] += 1
        messages("optical vs S2L (observability, plume label, eligible)", comparisons)


def main(archive, folder, optical):
    check(archive, ZIP_SHA)
    with ZipFile(archive) as z:
        sources = {r["source_id"]: r for r in rows(z, "sources")}
        plumes = {r["id_plume"]: r for r in rows(z, "plumes")}
    with (HERE/"cases.csv").open(newline="") as f:
        cases = {r["source_id"]: r["case_month"] for r in DictReader(f) if r["case_month"] < "2024-12"}
    locations, tile = catalogue(folder)
    out = writer(sys.stdout, lineterminator="\n")
    out.writerow(["source_id", "case_month", "match", "distance_m"] +
                 [prefix+"_"+k for prefix in ("before", "after")
                  for k in ("clear_images", "clear_days", "positive_images")])
    for sid, month in sorted(cases.items()):
        source = sources[sid]
        close = [group for group in locations.values() if distance(source, group[0]) <= 500]
        if len(close) != 1:
            out.writerow([sid, month, "no location" if not close else "several locations"] + [""]*7)
            continue
        group, = close
        dist = round(distance(source, group[0]))
        if sum(distance(q, group[0]) <= 500 for q in sources.values()) != 1:
            out.writerow([sid, month, "several sources", dist] + [""]*6)
            continue
        sample = [i for i in group if usable(i) and day(i)[:4] == "2024"]
        before = [i for i in sample if day(i)[:7] < month]
        after = [i for i in sample if day(i)[:7] > month]
        out.writerow([sid, month, "unique", dist, *totals(before), *totals(after)])
        if sid == CASE:
            algeria(folder, group, tile, source, plumes, optical)
            season(group, tile)


if __name__ == "__main__":
    ledger = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE/"optical"/"scenes.csv"
    main(Path(sys.argv[1]), Path(sys.argv[2]), ledger)
