"""Fetch NYISO's 2025 day-ahead zonal LBMPs from its public monthly archives.

Each archive (mis.nyiso.com/public/csv/damlbmp/YYYYMM01damlbmp_zone_csv.zip)
holds one CSV per day, with hour-beginning time stamps in Eastern prevailing
time. Rows are kept in chronological order, which removes the daylight-saving
shifts: each zone must then have exactly 8,760 hours. The output uses the
layout of miso_prices.py (date, zone, HE1-HE24 in Eastern Standard Time), so
observed_dispatch.py can read it. It stays outside the repository; its SHA-256
is printed.

Usage: python3 nyiso_prices.py --out DIR/nyiso_zones_2025.csv
"""
import argparse
import csv
import hashlib
import io
import ssl
import urllib.request
import zipfile
from datetime import date, timedelta

import certifi

URL = "https://mis.nyiso.com/public/csv/damlbmp/{:%Y%m}01damlbmp_zone_csv.zip"
ZONES = ("CAPITL", "N.Y.C.", "WEST")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--year", type=int, default=2025)
    a = ap.parse_args()
    ctx = ssl.create_default_context(cafile=certifi.where())
    series = {z: [] for z in ZONES}
    for m in range(1, 13):
        with urllib.request.urlopen(URL.format(date(a.year, m, 1)), timeout=120,
                                    context=ctx) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
        for name in sorted(z.namelist()):
            text = z.read(name).decode("utf-8", "replace")
            for row in csv.DictReader(io.StringIO(text)):
                if row["Name"] in series:
                    series[row["Name"]].append(float(row["LBMP ($/MWHr)"]))
    for zone, v in series.items():
        assert len(v) == 8760, f"{zone}: {len(v)} hours"
    out = [["date", "hub"] + [f"HE{h}" for h in range(1, 25)]]
    for d in range(365):
        day = date(a.year, 1, 1) + timedelta(days=d)
        for zone, v in series.items():
            out.append([day.isoformat(), zone] + v[24 * d:24 * d + 24])
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(out)
    data = buf.getvalue().encode()
    with open(a.out, "wb") as f:
        f.write(data)
    print(f"{len(out) - 1} rows; sha256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
