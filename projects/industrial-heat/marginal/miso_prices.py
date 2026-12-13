"""Fetch MISO's 2025 day-ahead ex-post hub LMPs from its public market reports.

Each daily report (docs.misoenergy.org/marketreports/YYYYMMDD_da_expost_lmp.csv)
lists hourly LMPs in Eastern Standard Time, hour ending 1-24. Only the LMP
rows of the trading hubs are kept. The output stays outside the repository;
its SHA-256 is printed so a rebuild can be compared.

Usage: python3 miso_prices.py --out DIR/miso_hubs_2025.csv
"""
import argparse
import csv
import hashlib
import io
import ssl
import time
import urllib.request
from datetime import date, timedelta

import certifi

URL = "https://docs.misoenergy.org/marketreports/{:%Y%m%d}_da_expost_lmp.csv"
HUBS = ("ARKANSAS.HUB", "ILLINOIS.HUB", "INDIANA.HUB", "LOUISIANA.HUB",
        "MICHIGAN.HUB", "MINN.HUB", "TEXAS.HUB")


def day(d, ctx):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(URL.format(d), timeout=60,
                                        context=ctx) as r:
                text = r.read().decode("utf-8", "replace")
            break
        except OSError:
            time.sleep(10 * (attempt + 1))
    else:
        raise RuntimeError(f"failed {d}")
    rows = []
    for r in csv.reader(io.StringIO(text)):
        if len(r) >= 27 and r[0] in HUBS and r[1] == "Hub" and r[2] == "LMP":
            rows.append([d.isoformat(), r[0]] + r[3:27])
    if len(rows) != len(HUBS):
        raise RuntimeError(f"{d}: found {len(rows)} hub rows")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--year", type=int, default=2025)
    ap.add_argument("--delay", type=float, default=0.2)
    a = ap.parse_args()
    ctx = ssl.create_default_context(cafile=certifi.where())
    d, end = date(a.year, 1, 1), date(a.year + 1, 1, 1)
    out = [["date", "hub"] + [f"HE{h}" for h in range(1, 25)]]
    while d <= end:  # 1 Jan of the next year supplies the last EST hour
        out += day(d, ctx)
        d += timedelta(days=1)
        time.sleep(a.delay)
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(out)
    data = buf.getvalue().encode()
    with open(a.out, "wb") as f:
        f.write(data)
    print(f"{len(out) - 1} rows; sha256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
