"""Observed prices and observed marginal CO2 in MISO and NYISO, 2025.

Plant E of cambium_test.py is dispatched on MISO's 2025 day-ahead ex-post LMP
at a trading hub (miso_prices.py), and the change from adding storage is
scored with the CEMS marginal factor of the same states' fossil units
(cems_mef.py). MISO reports in Eastern Standard Time and CEMS in local
standard time, so Louisiana and Arkansas prices move one hour back to Central
Standard Time (--shift -1) and Indiana's stay (--shift 0). Each run also
repeats with the clock one hour either side. NYISO zonal prices from
nyiso_prices.py use the same layout in EST and pair with New York's units at
--shift 0. --mber adds a Climate TRACE build margin (mbers.py), moved to
the same local clock. Nothing here is Cambium output.

Run from the repository root:
    python3 projects/industrial-heat/marginal/observed_dispatch.py \
        --prices DIR/miso_hubs_2025.csv \
        --campd DIR/emissions-hourly-2025-la.csv DIR/emissions-hourly-2025-ar.csv
    python3 projects/industrial-heat/marginal/observed_dispatch.py \
        --prices DIR/miso_hubs_2025.csv --campd DIR/emissions-hourly-2025-in.csv \
        --hubs INDIANA.HUB --shift 0
"""
import argparse
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage import dispatch, replace  # noqa: E402
from cambium_test import plants  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from cems_mef import level_table, read_campd  # noqa: E402
from sensitivity import breakeven  # noqa: E402


def prices(path, hub, year, shift):
    """8,760 hourly LMPs on the local standard clock (EST + shift hours).

    The EST year is rolled cyclically, matching the cyclic storage model, so
    the hour moved past either end of the year wraps to the other end.
    """
    start = datetime(year, 1, 1)
    est = np.full(8760, np.nan)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["hub"] != hub:
                continue
            d = datetime.fromisoformat(r["date"])
            for he in range(1, 25):
                k = int((d + timedelta(hours=he - 1) - start)
                        .total_seconds() // 3600)
                if 0 <= k < 8760:
                    est[k] = float(r[f"HE{he}"])
    assert not np.isnan(est).any(), "missing hours"
    return np.roll(est, shift)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prices", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--hubs", nargs="*", default=["LOUISIANA.HUB",
                                                  "ARKANSAS.HUB"])
    ap.add_argument("--year", type=int, default=2025)
    ap.add_argument("--shift", type=int, default=-1, help="EST to local")
    ap.add_argument("--mber", help="Climate TRACE hourly MBER file (mbers.py)")
    a = ap.parse_args()
    tot, n_units, _ = read_campd(a.campd, {})
    series = {t + timedelta(hours=1): (v[0], None, v[1])
              for t, v in tot.items()}
    rates = {"changes": hourly(marginal_table(series, 0, 0)),
             "levels": hourly(level_table(tot))}
    if a.mber:
        from mbers import mber
        rates["build margin"] = np.roll(mber(a.mber), a.shift)  # EST to local
    rate = rates["changes"]
    base = plants(a.year, 5.0)["E"]
    for hub in a.hubs:
        for shift in sorted({a.shift, a.shift - 1, a.shift + 1}):
            price = prices(a.prices, hub, a.year, shift)
            off = dispatch(replace(base, store=0.0), price, rates)
            on = dispatch(base, price, rates)
            e = off["model"].blocks["e"]
            extra = (on["x"][e].sum() / off["x"][e].sum() - 1) * 100
            change = {}
            for k in rates:
                ref = sum(off["ranges"][k]) / 2
                lo, hi = on["ranges"][k]
                change[k] = f"{(lo - ref) / ref * 100:+.2f}% to {(hi - ref) / ref * 100:+.2f}%"
            days = price.reshape(-1, 24)
            mef = rate.reshape(-1, 24)
            order = np.argsort(days, axis=1, kind="stable")
            cheap = np.take_along_axis(mef, order[:, :8], 1).mean()
            dear = np.take_along_axis(mef, order[:, -8:], 1).mean()
            tag = "" if shift == a.shift else "  (clock check)"
            if shift == a.shift:  # lowest carbon price that removes the rise
                for k, r in rates.items():
                    if k == "build margin":
                        continue
                    be = breakeven(base, price, r, sum(off["ranges"][k]) / 2)
                    if be is None:
                        print(f"{hub} {k}: break-even above $2000/t")
                        continue
                    m = dispatch(base, price + be / 1000 * r)
                    paid = float(price @ m["x"][m["model"].blocks["e"]])
                    kept = (off["cost"] - paid) / (off["cost"] - on["cost"])
                    print(f"{hub} {k}: break-even ${be:.0f}/t keeps "
                          f"{kept * 100:.1f}% of the saving")
            print(f"{hub} shift {shift:+d}: mean ${price.mean():.2f}/MWh, "
                  f"{(price <= 0).sum()} hours <= $0; storage saves "
                  f"{(1 - on['cost'] / off['cost']) * 100:.1f}%, uses "
                  f"{extra:+.2f}% electricity and changes CO2 by "
                  f"{change['changes']} (changes), {change['levels']} "
                  f"(levels)"
                  + (f", {change['build margin']} (build margin)" if a.mber else "")
                  + f"; cheap-8 minus dear-8 factor "
                  f"{cheap - dear:+.0f} kg/MWh{tag}", flush=True)


if __name__ == "__main__":
    main()
