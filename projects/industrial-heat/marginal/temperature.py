"""Hourly 2012 air temperature and an air-source heat pump COP per region.

Cambium 2023 uses 2012 weather, so the same year is taken from the Open-Meteo
ERA5 archive (free for non-commercial use) at the coordinates in
fetch_cambium.REGIONS. The Cambium API series start on 1 January 2012 and
their solar dip centres near hour 11 in every region checked, so they are read
as local standard time; temperatures are shifted from UTC by the city's
standard offset. 2012 has 8,784 hours: 31 December is dropped. A region that
spans two time zones may be misaligned by an hour.

COP = 0.5 x Carnot between a 95 C condensing sink and air minus 5 K. This is a
synthetic air-source performance curve for a 90 C supply, not a product map.

    python3 projects/industrial-heat/marginal/temperature.py --cache DIR
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_cambium import REGIONS, context  # noqa: E402

URL = "https://archive-api.open-meteo.com/v1/archive"
UTC_OFFSET = {  # standard time of each representative city
    "CAISO": -8, "Northern Grid West": -8, "Northern Grid South": -7,
    "Northern Grid East": -7, "West Connect North": -7,
    "West Connect South": -7, "ERCOT": -6, "MISO North": -6,
    "MISO South": -6, "SPP North": -6, "SPP South": -6, "PJM West": -6,
    "MISO Central": -5, "FRCC": -5, "ISONE": -5, "NYISO": -5,
    "PJM East": -5, "SERTP": -5,
}


def path(cache, region):
    return Path(cache) / f"temp2012_{region.replace(' ', '_')}.json"


def fetch(cache, region):
    lat, lon = REGIONS[region]
    q = dict(latitude=lat, longitude=lon, start_date="2011-12-31",
             end_date="2013-01-01", hourly="temperature_2m", timezone="GMT")
    with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(q),
                                timeout=120, context=context()) as r:
        h = json.load(r)["hourly"]
    path(cache, region).write_text(json.dumps(
        {"time": h["time"], "t": h["temperature_2m"]}))


def local_2012(cache, region):
    """8,760 hourly temperatures (C), 1 Jan to 30 Dec 2012, local standard."""
    d = json.loads(path(cache, region).read_text())
    start = d["time"].index("2012-01-01T00:00") - UTC_OFFSET[region]
    t = np.array(d["t"][start:start + 8760], float)
    if len(t) != 8760 or np.isnan(t).any():
        raise ValueError(f"incomplete temperatures for {region}")
    return t


def cop(temp_c, sink_c=95.0, approach=5.0, fraction=0.5):
    sink = sink_c + 273.15
    source = temp_c - approach + 273.15
    return fraction * sink / (sink - source)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    a = ap.parse_args()
    Path(a.cache).mkdir(parents=True, exist_ok=True)
    for region in REGIONS:
        if not path(a.cache, region).exists():
            fetch(a.cache, region)
        c = cop(local_2012(a.cache, region))
        print(f"{region}: COP {c.min():.2f}-{c.max():.2f}, median {np.median(c):.2f}")


if __name__ == "__main__":
    main()
