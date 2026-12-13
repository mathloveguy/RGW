"""Score plant E's storage schedules with Climate TRACE hourly build margins.

Climate TRACE publishes hourly Marginal Build Emissions Rates (MBERs) by
balancing authority, free and without license restrictions
(s3://mbers-open-data/hourly_mbers/, UTC hour-beginning, kg CO2/MWh). A build
margin is a long-run rate, so it challenges Cambium's LRMER column, not SRMER.
Each Cambium region is paired with one balancing authority. The UTC series
is moved cyclically to the clock the CEMS runs use for that region: Central
Standard Time (UTC - 6) for MISO South and ERCOT, Pacific Standard Time
(UTC - 8) for CAISO and Eastern Standard Time (UTC - 5) elsewhere, so the last hours of the year take the first UTC hours. Each run
is repeated with the clock an hour either side, because build margins change
steeply at sunrise and sunset. Plant E is dispatched on Cambium's 2025 prices,
as in cambium_test.py.

Run from the repository root:
    python3 projects/industrial-heat/marginal/mbers.py --cache DIR/cambium --mbers DIR
Add --only ERCOT to score one region.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage import dispatch, replace  # noqa: E402
from cambium_test import plants  # noqa: E402
from fetch_cambium import load  # noqa: E402

PAIRS = [("SERTP", "SOCO", 5), ("MISO South", "MISO", 6), ("MISO Central", "MISO", 5),
         ("PJM East", "PJM", 5), ("PJM West", "PJM", 5), ("NYISO", "NYISO", 5),
         ("ISONE", "ISONE", 5), ("FRCC", "FPL", 5), ("ERCOT", "ERCOT", 6),
         ("CAISO", "CAISO", 8)]


def mber(path, year=2025, offset=5):
    """8,760 hourly MBERs at UTC - offset hours; 29 February is dropped."""
    utc = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            t = r["timestamp_beginning_of_hour_utc"]
            if t.startswith(str(year)) and t[5:10] != "02-29":
                utc.append(float(r["mber_kg_per_mwh"]))
    assert len(utc) == 8760, f"{path}: {len(utc)} hours"
    return np.roll(np.array(utc), -offset)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--mbers", required=True, help="directory of USA_*.csv")
    ap.add_argument("--mber-year", type=int, default=2025)
    ap.add_argument("--only", nargs="*", help="Cambium regions to score")
    a = ap.parse_args()
    base = plants(2025, 5.0)["E"]
    for region, ba, offset in PAIRS:
        if a.only and region not in a.only:
            continue
        rate = mber(Path(a.mbers) / f"USA_{ba}.csv", a.mber_year, offset)
        price = np.asarray(load(a.cache, region, 2025, "energy_cost_enduse"), float)
        rates = {"mber": rate,
                 "mber clock -1h": np.roll(rate, 1), "mber clock +1h": np.roll(rate, -1)}
        for k in ("lrmer_co2e", "srmer_co2e"):
            rates[k] = np.asarray(load(a.cache, region, 2025, k), float)
        off = dispatch(replace(base, store=0.0), price, rates)
        on = dispatch(base, price, rates)
        e = off["model"].blocks["e"]
        extra = (on["x"][e].sum() / off["x"][e].sum() - 1) * 100
        parts = []
        for k in rates:
            ref = sum(off["ranges"][k]) / 2
            lo, hi = on["ranges"][k]
            parts.append(f"{k} {(lo - ref) / ref * 100:+.2f}..{(hi - ref) / ref * 100:+.2f}%")
        day = rate.reshape(-1, 24).mean(0)
        print(f"{region} ({ba}): MBER mean {rate.mean():.0f} kg/MWh, hours 0-5 "
              f"{day[:6].mean():.0f}, 10-14 {day[10:15].mean():.0f}, 16-21 "
              f"{day[16:22].mean():.0f}; extra {extra:+.2f}%; " + "; ".join(parts),
              flush=True)


if __name__ == "__main__":
    main()
