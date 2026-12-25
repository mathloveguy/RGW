"""List EMIT radiance scenes over four Chinese adipic acid sites from NASA's public index.

Run: python3 -I emit_scenes.py            (prints counts from the saved emit_scenes.csv)
     python3 -I emit_scenes.py --fetch    (queries the index again and rewrites the file)
The index needs no login. Cloud cover is for the whole scene, not the plant.
"""
import csv
import json
import sys
import urllib.request

SITES = {  # latitude, longitude, as in satellite_passes.csv
    "Chongqing": (29.601, 107.555),
    "Dezhou": (37.47, 116.227),
    "Taiyuan": (37.574, 112.284),
    "Pingdingshan north": (33.73, 113.382),
    "Pingdingshan south": (33.681, 113.425),
}
URL = ("https://cmr.earthdata.nasa.gov/search/granules.json?short_name=EMITL1BRAD&version=001"
       "&point={lon},{lat}&page_size=2000&sort_key=start_date")
FILE = "emit_scenes.csv"


def named_in_paper():
    """Dates of single EMIT scenes that the preprint names, by site."""
    named = {}
    with open("satellite_passes.csv", encoding="utf8") as f:
        for row in csv.DictReader(f):
            if row["instrument"] == "EMIT" and len(row["date"]) == 10:
                named.setdefault(row["site"], set()).add(row["date"])
    return named


def fetch():
    named = named_in_paper()
    rows = []
    for site, (lat, lon) in SITES.items():
        req = urllib.request.Request(URL.format(lat=lat, lon=lon), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            entries = json.load(r)["feed"]["entry"]
        for g in entries:
            start = g["time_start"][:16].replace("T", " ")
            used = "yes" if start[:10] in named.get(site.split()[0], set()) else "no"
            rows.append([site, start, g.get("cloud_cover", ""), g["title"], used])
    with open(FILE, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["site", "scene_start_utc", "scene_cloud_percent", "granule", "date_named_in_paper"])
        w.writerows(rows)


def summary():
    by_site = {}
    with open(FILE, encoding="utf8") as f:
        for row in csv.DictReader(f):
            by_site.setdefault(row["site"], []).append(row)
    for site, rows in by_site.items():
        cloud = {}
        for r in rows:
            d = r["scene_start_utc"][:10]
            cloud[d] = min(int(r["scene_cloud_percent"]), cloud.get(d, 999))
        named = {r["scene_start_utc"][:10] for r in rows if r["date_named_in_paper"] == "yes"}
        low = sorted(d for d, c in cloud.items() if c <= 50)
        missing = [f"{d} ({cloud[d]}%)" for d in low if d not in named]
        print(f"{site}: {len(rows)} scenes on {len(cloud)} dates; {len(low)} dates at most 50% cloud; "
              f"{len(named)} dates named in the paper; low-cloud dates not named: {', '.join(missing) or 'none'}")


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    summary()
