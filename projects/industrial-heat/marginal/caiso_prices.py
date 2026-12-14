"""Fetch CAISO's day-ahead LMPs (2025 unless --year) at the NP15 and SP15 trading hubs from OASIS.

OASIS (oasis.caiso.com/oasisapi, query PRC_LMP, market DAM) is public and
needs no account. Each request covers half a month, since OASIS refuses
spans over 31 days as it counts them; it returns every price component per
hour with GMT interval starts, and only LMP rows are kept.
Hours are moved to Pacific Standard Time (GMT - 8), so each hub must have
exactly 8,760 hours (8,784 in a leap year). The output uses the layout of miso_prices.py (date, hub,
HE1-HE24), here on the PST clock, so it pairs with California's CEMS data at
--shift 0. It stays outside the repository; its SHA-256 is printed. Requests
are spaced six seconds apart, as OASIS limits request rates.

Usage: python3 caiso_prices.py --out DIR/caiso_hubs_2025.csv [--year 2023]
"""
import argparse
import csv
import hashlib
import io
import ssl
import time
import urllib.request
import zipfile
from datetime import datetime, timedelta

import certifi

URL = ("https://oasis.caiso.com/oasisapi/SingleZip?queryname=PRC_LMP&market_run_id=DAM"
       "&node={nodes}&startdatetime={start:%Y%m%dT%H:%M}-0000&enddatetime={end:%Y%m%dT%H:%M}-0000"
       "&version=12&resultformat=6")
HUBS = ("TH_NP15_GEN-APND", "TH_SP15_GEN-APND")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--year", type=int, default=2025)
    a = ap.parse_args()
    ctx = ssl.create_default_context(cafile=certifi.where())
    start = datetime(a.year, 1, 1)                        # PST
    days = (datetime(a.year + 1, 1, 1) - start).days      # 366 in leap years
    series = {h: [None] * (24 * days) for h in HUBS}
    bounds = [datetime(a.year, m, d) for m in range(1, 13) for d in (1, 16)] + [datetime(a.year + 1, 1, 1)]
    for m, (lo, hi) in enumerate(zip(bounds, bounds[1:])):
        lo, hi = lo + timedelta(hours=8), hi + timedelta(hours=8)   # PST midnight in GMT
        url = URL.format(nodes=",".join(HUBS), start=lo, end=hi)
        for attempt in range(4):              # OASIS answers a busy request with an XML error file
            with urllib.request.urlopen(url, timeout=300, context=ctx) as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
            if all(n.endswith(".csv") for n in z.namelist()):
                break
            print(f"request {m}: {z.namelist()}; retrying", flush=True)
            time.sleep(30)
        else:
            raise RuntimeError(f"request {m}: no CSV")
        for name in z.namelist():
            for row in csv.DictReader(io.StringIO(z.read(name).decode("utf-8", "replace"))):
                if row["LMP_TYPE"] != "LMP" or row["NODE"] not in series:
                    continue
                gmt = datetime.fromisoformat(row["INTERVALSTARTTIME_GMT"][:19])
                k = int((gmt - timedelta(hours=8) - start).total_seconds() // 3600)
                assert series[row["NODE"]][k] is None, "repeated hour"
                series[row["NODE"]][k] = float(row["MW"])
        time.sleep(6)
    for hub, v in series.items():
        missing = sum(x is None for x in v)
        assert missing == 0, f"{hub}: {missing} hours missing"
    out = [["date", "hub"] + [f"HE{h}" for h in range(1, 25)]]
    for d in range(days):
        day = (start + timedelta(days=d)).date()
        for hub, v in series.items():
            out.append([day.isoformat(), hub] + v[24 * d:24 * d + 24])
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(out)
    data = buf.getvalue().encode()
    with open(a.out, "wb") as f:
        f.write(data)
    print(f"{len(out) - 1} rows; sha256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
