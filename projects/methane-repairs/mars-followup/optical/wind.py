"""Wind matching sensitivity for optical coverage. Fetch coarse weather cells only."""
import argparse
import csv
from datetime import datetime, timedelta
import json
import math
from pathlib import Path
from time import sleep

from cases import CASES, load_archive, product_key, dates

API = "https://archive-api.open-meteo.com/v1/archive"


def fetch(root, sid, source):
    import requests
    dest = root/(sid+"_era5.json")
    if not dest.exists():
        lo, hi = dates(sid)
        # Public source point rounded to the nearest quarter-degree spatial grid.
        params = dict(latitude=round(4*float(source["lat"]))/4,
                      longitude=round(4*float(source["lon"]))/4,
                      start_date=str(lo), end_date=str(hi), models="era5",
                      elevation="nan", cell_selection="nearest",
                      hourly="wind_speed_10m,wind_direction_10m", wind_speed_unit="ms",
                      timezone="GMT")
        with requests.Session() as session:
            session.trust_env = False
            response = session.get(API, params=params, allow_redirects=False, timeout=55)
            if response.status_code != 200:
                raise RuntimeError(f"{sid} weather service HTTP {response.status_code}")
            data = response.json()
            assert abs(float(data["latitude"])-params["latitude"]) < 0.01
            assert abs(float(data["longitude"])-params["longitude"]) < 0.01
            with dest.open("x") as handle:
                json.dump(data, handle)
        sleep(2)
    data = json.loads(dest.read_text())
    assert data["utc_offset_seconds"] == 0
    assert data["hourly_units"]["wind_speed_10m"] in ("m/s", "ms")
    hourly = data["hourly"]
    return dict(zip(hourly["time"],
                    zip(hourly["wind_speed_10m"], hourly["wind_direction_10m"], strict=True),
                    strict=True))


def angular(a, b):
    return abs((a-b+180) % 360-180)


def extract(root, sources, labels):
    from collect import choose
    for sid in CASES:
        wind = fetch(root, sid, sources[sid])
        for f in sorted(choose(root, sid), key=lambda f: f["id"]):
            p = f["properties"]
            when = datetime.fromisoformat(p["datetime"].replace("Z", "+00:00"))
            h = (when+timedelta(minutes=30)).strftime("%Y-%m-%dT%H:00")
            speed, bearing = wind[h]
            label = labels[sid].get(product_key(p["s2:product_uri"]))
            diff = deviation = None
            if label and label["wind_u"] and label["wind_v"] and speed is not None:
                u, v = float(label["wind_u"]), float(label["wind_v"])
                diff = round(speed-math.hypot(u, v), 3)
                if min(speed, math.hypot(u, v)) > .5 and bearing is not None:
                    deviation = round(angular(bearing+180, math.degrees(math.atan2(u, v))), 2)
            yield dict(case=sid, scene=f["id"], nearest_utc=h, wind_ms=speed, wind_from=bearing,
                       era_minus_listed_ms=diff, angle_difference=deviation)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sources, labels = load_archive(args.archive)
    rows = list(extract(args.cache, sources, labels))
    with args.output.open("x", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
