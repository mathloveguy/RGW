"""Check the 2024 MARS-S2L plume table against the December 2026 publication."""
from collections import Counter, defaultdict
from csv import DictReader
from pathlib import Path
import sys
from zipfile import ZipFile

from labels import check, day, distance, labelled, point, rows, totals, usable, TABLES, ZIP_SHA

OMAN = "OMN_S_002"
IMAGE = "a6de085b-4aae-4c74-9da3-39b90463ecb1"


def read(folder, kind):
    path = folder/f"validated_images_{kind}.csv"
    check(path, TABLES[kind])
    with path.open(newline="") as f:
        yield from DictReader(f)


def summarize_entry(at_location):
    for label, groups in (("all", list(at_location.values())),
                          ("any current notification flag", [v for v in at_location.values()
                                                            if any(flag for d, e, flag in v)])):
        print(label, "locations", len(groups))
        print("earliest observation has later stamp than a subsequent one",
              sum(min(v)[1] > min(e for d, e, f in v) for v in groups))
        for mode in ("first observed", "first entered"):
            def stamp(v):
                return min(v)[1] if mode == "first observed" else min(e for d, e, f in v)
            repeats = [v for v in groups if len({d for d, e, f in v}) > 1]
            print(mode, "beyond year", sum(stamp(v) > "2024-12-31" for v in groups),
                  "repeat locations", len(repeats), "entirely before stamp",
                  sum(max(d for d, e, f in v) < stamp(v) for v in repeats),
                  "same day", sum(max(d for d, e, f in v) == stamp(v) for v in repeats))


def main(archive, folder):
    check(archive, ZIP_SHA)
    with ZipFile(archive) as z:
        site, = [r for r in rows(z, "sources") if r["source_id"] == OMAN]
        portal = list(rows(z, "plumes"))
    tiles, days = defaultdict(list), defaultdict(list)
    for r in portal:
        tiles[r["tile"]].append(r)
        days[r["plume_date_utc"][:10]].append(r)
    plumes = list(read(folder, "plumes"))
    ids = {r["id_loc_image"] for r in plumes}
    images = {i["id_loc_image"]: i for i in read(folder, "all")
              if i["id_loc_image"] in ids or day(i)[:4] == "2024"}
    results = Counter()
    matched = set()
    at_location = defaultdict(list)
    unnotified_rt = []
    for r in plumes:
        if day(r)[:4] != "2024":
            continue
        item = images[r["id_loc_image"]]
        assert labelled(item) and usable(item) and r["validated"] == "True"
        assert day(item) == day(r) and item["tile"] == r["tile"]
        if item["split_name"] == "Not Used":
            assert item["sector"] == "Controlled Releases"
            continue
        assert item["split_name"] == "test_2023" and item["sector"] == "Oil and Gas"
        same = tiles.get(r["tile"], [])
        if r["satellite"] == "LC08" and r["tile"].endswith("_RT") and item["notified"] == "False":
            unnotified_rt.append(sum(distance(r, j) <= 10 and day(r) == j["plume_date_utc"][:10]
                                     for j in same))
        if not same:
            results["no product"] += 1
            prefix = "_".join(r["tile"].split("_")[:4]) if r["satellite"].startswith("LC") else ""
            if prefix:
                assert not any(key.startswith(prefix+"_") for key in tiles)
            adjacent = [j["satellite"] for j in days[day(r)] if distance(r, j) <= 500]
            print("absent", item["country"], day(r), r["satellite"],
                  "same-day within 500 m", adjacent)
            continue
        candidates = [j for j in same if day(r) == j["plume_date_utc"][:10] and distance(r, j) <= 10]
        if len(candidates) != 1:
            results["unresolved"] += 1
            print("check", item["country"], day(r), len(candidates),
                  "nearest m", round(min(distance(r, j) for j in same)))
            continue
        j, = candidates
        assert j["id_plume"] not in matched
        matched.add(j["id_plume"])
        at_location[item["id_location"]].append((day(r), j["insert_date"][:10], j["notified"] == "True"))
        results["unique"] += 1
    print("2024 plume rows", results)
    print("unnotified Landsat 8 RT matches", Counter(unnotified_rt))
    # Use only matched labels. An earlier trigger from another sensor can exist outside this subset.
    summarize_entry(at_location)
    event, = [r for r in plumes if r["id_loc_image"] == IMAGE]
    item = images[IMAGE]
    assert item["tile"].startswith("LC08_L1TP_159044_20240131_") and item["tile"] not in tiles
    assert item["notified"] == "False" and event["validated"] == "True"
    linked = [r for r in plumes if r["id_source"] == event["id_source"]]
    assert len({point(r) for r in linked}) == 1
    for r in sorted(linked, key=day):
        assert distance(site, r) < 1 and r["id_loc_image"] in images
        assert images[r["id_loc_image"]]["id_location"] == item["id_location"]
        print("Oman", day(r), "same product and date",
              [j["source_id"] for j in tiles.get(r["tile"], []) if j["plume_date_utc"][:10] == day(r)])
    here = [i for i in images.values() if i["id_location"] == item["id_location"]
            and day(i)[:4] == "2024" and usable(i)]
    print("Oman clear images, distinct dates, positive images")
    for boundary in ("2024-01-16", "2024-01-31"):
        print("strictly after", boundary, totals([i for i in here if day(i) > boundary]))
    print("Oman distance m to released image centre", round(distance(item, site)))
    print("Oman last portal date", max(r["plume_date_utc"][:10]
                                         for r in portal if r["source_id"] == OMAN))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
