#!/usr/bin/env python3
"""Signed energy records in four MISO accounts. Read the small summary by default."""

from collections import defaultdict
from datetime import datetime
from decimal import Decimal as D
import argparse
import csv
from pathlib import Path

from michigan_cems import ROOT, write
from miso_orders import read

POINTS = {
    "CONS.CAMPBELL1": ("C000191", "campbell1"),
    "CONS.CAMPBELL3": ("C000191", "campbell3"),
    "NIPS.SCHAHP17": ("C000542", "schahfer17"),
    "SIGE.10CULGN2": ("C001009", "culley2"),
}
NAME = "miso_energy.csv"


def source():
    from michigan_eqr import FIELDS, Remote, pa, pc

    ids = sorted({k for k, _ in POINTS.values()})
    key = "seller_company_id_ferc"
    file = Remote("2026q1")
    if file.etag != '"f3777015c5d0daa860af592a3de6baa9-7"':
        raise ValueError("Review new EQR vintage")
    for i in range(file.meta.num_row_groups):
        if not file.possible(i, key, ids):
            continue
        eligible = pc.is_in(file.columns(i, [key])[key], value_set=pa.array(ids))
        if pc.any(eligible).as_py():
            yield file.columns(i, FIELDS).filter(eligible)


def aggregate(tables):
    import pyarrow as pa
    import pyarrow.compute as pc

    rows = defaultdict(lambda: [0, D(0), D(0)])
    seen = set()
    for table in tables:
        mask = pc.and_(
            pc.equal(table["product_name"], "ENERGY"),
            pc.is_in(
                table["point_of_delivery_specific_location"], value_set=pa.array(list(POINTS))
            ),
        )
        for r in table.filter(mask).to_pylist():
            when = datetime.fromisoformat(str(r["transaction_begin_date"]))
            if when.month > 2:
                continue
            seller, unit = POINTS[r["point_of_delivery_specific_location"]]
            assert (r["seller_company_id_ferc"], r["rate_units"], r["timezone"]) == (
                seller,
                "$/MWH",
                "ES",
            )
            assert (
                r["customer_company_name"].upper().rstrip(".")
                == "MIDCONTINENT INDEPENDENT SYSTEM OPERATOR, INC"
            )
            key = seller, r["transaction_unique_id"]
            assert key not in seen
            seen.add(key)
            inc = r["increment_name"]
            prior = (when.date() - datetime.fromisoformat(str(r["trade_date"])).date()).days
            assert (inc, prior) in (("5", 0), ("H", 1))
            bins = [when.strftime("%Y-%m")]
            if when.month == 1 and when.day == 24:
                bins.append(when.isoformat(timespec="hours"))
            for period in bins:
                group = rows[period, unit, inc]
                group[0] += 1
                group[1] += D(str(r["transaction_quantity"]))
                group[2] += D(str(r["total_transaction_charge"]))
    for (period, unit, inc), (n, mwh, charge) in sorted(rows.items()):
        yield dict(period_EST=period, unit=unit, increment=inc, records=n, mwh=mwh, usd=charge)


def report(data):
    months = read(ROOT / "miso_order_months.csv")
    assert len(data) == 2 * 4 * (2 + 24)
    for period in ("2026-01", "2026-02"):
        for seller, unit in POINTS.values():
            (net,) = [
                m["net_MWh"] for m in months if m["unit"] == unit and m["month"] == int(period[-2:])
            ]
            sums = sum(D(q["mwh"]) for q in data if q["period_EST"] == period and q["unit"] == unit)
            print(
                period,
                unit,
                "EIA net MWh",
                net,
                "signed EQR MWh",
                sums,
                "difference",
                sums - D(net),
            )
    for start, stop in [(6, 12), (17, 21), (0, 24)]:
        for scope in ["campbell3", "campbell", ""]:
            sub = [
                q
                for q in data
                if len(q["period_EST"]) > 7
                and q["unit"].startswith(scope)
                and start <= int(q["period_EST"][-2:]) < stop
            ]
            print(
                start,
                stop,
                scope or "all",
                "MWh and signed $ (H then 5 then combined)",
                *[
                    (
                        sum(D(q["mwh"]) for q in sub if q["increment"] in inc),
                        sum(D(q["usd"]) for q in sub if q["increment"] in inc),
                    )
                    for inc in ("H", "5", "H5")
                ],
            )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    if args.download:
        records = list(aggregate(source()))
    else:
        with (ROOT / NAME).open() as f:
            records = list(csv.DictReader(f))
    report(records)
    if args.save:
        write(args.save / NAME, records)
