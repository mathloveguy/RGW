"""Are CAISO's curtailed intervals priced as oversupply in real time? 2025.

caiso_curtail.py counts extra load as zero-emission in each 5-minute interval
with system-wide curtailment. This checks that assumption against CAISO's
15-minute market LMPs (OASIS PRC_RTPD_LMP, public, no account) at the NP15 and
SP15 trading hubs. Curtailment times are Pacific prevailing, hour ending, and
are matched to the 15-minute interval that contains them in UTC. Each
15-minute interval is classed by its three 5-minute curtailment records: all
three with system curtailment, some, only local curtailment, or none. Prices
are fetched in half-month requests six seconds apart and cached as CSV.

Run from the repository root:
    python3 projects/industrial-heat/marginal/caiso_rtpd.py --cache DIR/caiso_rtpd_2025.csv \
        --curtail DIR/production-and-curtailments-data-june-december-2025.xlsx
"""
import argparse
import csv
import hashlib
import io
import os
import ssl
import sys
import time
import urllib.request
import zipfile
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import certifi
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caiso_curtail import curtailment  # noqa: E402

URL = ("https://oasis.caiso.com/oasisapi/SingleZip?queryname=PRC_RTPD_LMP&market_run_id=RTPD"
       "&node={nodes}&startdatetime={start:%Y%m%dT%H:%M}-0000&enddatetime={end:%Y%m%dT%H:%M}-0000"
       "&version=1&resultformat=6")
HUBS = ("TH_NP15_GEN-APND", "TH_SP15_GEN-APND")
PT = ZoneInfo("America/Los_Angeles")


def fetch(path):
    """15-minute LMPs keyed by (hub, UTC interval start); fetched once, then read from path."""
    if not os.path.exists(path):
        ctx = ssl.create_default_context(cafile=certifi.where())
        bounds = [datetime(2025, m, d) for m in range(1, 13) for d in (1, 16)] + [datetime(2026, 1, 1)]
        out = [["hub", "utc_start", "lmp"]]
        for lo, hi in zip(bounds, bounds[1:]):
            url = URL.format(nodes=",".join(HUBS), start=lo + timedelta(hours=8),
                             end=hi + timedelta(hours=8))
            for _ in range(4):
                with urllib.request.urlopen(url, timeout=300, context=ctx) as r:
                    z = zipfile.ZipFile(io.BytesIO(r.read()))
                if all(n.endswith(".csv") for n in z.namelist()):
                    break
                time.sleep(30)
            else:
                raise RuntimeError(f"{lo:%Y-%m-%d}: no CSV")
            for name in z.namelist():
                for row in csv.DictReader(io.StringIO(z.read(name).decode("utf-8", "replace"))):
                    if row["LMP_TYPE"] == "LMP" and row["NODE"] in HUBS:
                        out.append([row["NODE"], row["INTERVALSTARTTIME_GMT"][:19], row["PRC"]])
            time.sleep(6)
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows(out)
        data = buf.getvalue().encode()
        with open(path, "wb") as f:
            f.write(data)
        print(f"{len(out) - 1} prices fetched; sha256 {hashlib.sha256(data).hexdigest()}")
    prices = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            prices[(r["hub"], datetime.fromisoformat(r["utc_start"]))] = float(r["lmp"])
    return prices


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True, help="CSV of 15-minute prices, written if absent")
    ap.add_argument("--curtail", required=True)
    a = ap.parse_args()
    prices = fetch(a.cache)
    sys5, any5 = defaultdict(int), defaultdict(int)
    for d, he, k, wind, solar, reason in curtailment(a.curtail):
        if wind + solar <= 0:
            continue
        local = datetime(d.year, d.month, d.day) + timedelta(hours=he - 1, minutes=5 * (k - 1))
        t = local.replace(tzinfo=PT).astimezone(timezone.utc).replace(tzinfo=None)
        slot = t - timedelta(minutes=t.minute % 15)
        any5[slot] += 1
        if reason == "System":
            sys5[slot] += 1
    for hub in HUBS:
        keys = [t for h, t in prices if h == hub]
        classes = {"system in all three 5-minute intervals": [], "system in one or two": [],
                   "local only": [], "no curtailment": []}
        for t in keys:
            p = prices[(hub, t)]
            if sys5[t] >= 3:
                classes["system in all three 5-minute intervals"].append(p)
            elif sys5[t] > 0:
                classes["system in one or two"].append(p)
            elif any5[t] > 0:
                classes["local only"].append(p)
            else:
                classes["no curtailment"].append(p)
        print(f"{hub}: {len(keys)} 15-minute prices")
        for label, x in classes.items():
            x = np.array(x)
            print(f"  {label}: {len(x)} intervals, median ${np.median(x):.2f}, at or below $0 "
                  f"{np.mean(x <= 0) * 100:.0f}%, at or below $10 {np.mean(x <= 10) * 100:.0f}%, "
                  f"75th percentile ${np.percentile(x, 75):.2f}")
        w = np.array([min(sys5[t], 3) / 3 for t in keys])
        p = np.array([prices[(hub, t)] for t in keys])
        print(f"  system-curtailment weight in intervals at or below $0: "
              f"{w[p <= 0].sum() / w.sum() * 100:.0f}% of {w.sum() / 4:.0f} hour-equivalents")


if __name__ == "__main__":
    main()
