#!/usr/bin/env python3
"""FERC seller-side CAPACITY charges for two Michigan utilities. See MICHIGAN_SALES.md."""

import argparse
from calendar import monthrange
from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path

from consumers import AUCTION, ROOT, write

IDS = {"C000191": "CE", "C000415": "DTE"}
SALES = "michigan_sales.csv"
QUARTERS = [f"{yy}q{q}.csv" for yy in (2025, 2026) for q in range(1, 5 if yy == 2025 else 4)]
DIGESTS = "michigan_market.sha256"


def source(folder, name):
    f = folder / name
    hashes = dict(reversed(l.split()) for l in (ROOT / DIGESTS).read_text().splitlines())
    if sha256(f.read_bytes()).hexdigest() != hashes[name]:
        raise ValueError(f"Review changed public extract {name}")
    return f


def form1(folder):
    import pyarrow.parquet as pq

    for path, name, measure in [
        (
            "sales_for_resale_account_447_310_duration",
            "name_of_company_or_public_authority_receiving_electricity_purchased_for_resale",
            "demand_charges_revenue_sales_for_resale",
        ),
        (
            "purchased_power_326_duration",
            "name_of_company_or_public_authority_providing_purchased_power",
            "demand_charges_of_purchased_power",
        ),
    ]:
        table = pq.read_table(
            source(folder, path + ".parquet"),
            columns=["entity_id", "start_date", "end_date", name, measure],
        )
        (row,) = [
            r
            for r in table.to_pylist()
            if r["entity_id"] == "C000191"
            and str(r["start_date"])[:10] == "2025-01-01"
            and str(r["end_date"])[:10] == "2025-12-31"
            and r[name] == "MISO"
        ]
        print(path, measure, row[measure])


def parse(folder):
    groups = defaultdict(list)
    for q in QUARTERS:
        with source(folder, q).open() as f:
            for r in csv.DictReader(f):
                seller = IDS[r["seller_company_id_ferc"]]
                assert r["product_name"] == "CAPACITY" and r["year_quarter"] == q[:-4]
                assert (
                    r["customer_company_name"].upper().rstrip(".")
                    == "MIDCONTINENT INDEPENDENT SYSTEM OPERATOR, INC"
                )
                a, b = (
                    datetime.fromisoformat(r[k])
                    for k in ["transaction_begin_date", "transaction_end_date"]
                )
                month = a.strftime("%Y-%m")
                days = monthrange(a.year, a.month)[1]
                assert a.day == 1 and b.day == days and b.strftime("%Y-%m") == month
                assert r["rate_units"] == ("$/MW-DAY" if seller == "CE" else "$/MW-MO")
                qty = D(r["transaction_quantity"])
                groups[month, seller].append(
                    (
                        r["point_of_delivery_specific_location"],
                        qty / days if seller == "CE" else qty,
                        D(r["price"]),
                        D(r["total_transaction_charge"]),
                    )
                )
    assert len(groups) == 42
    for (month, seller), sales in sorted(groups.items()):
        days = monthrange(*map(int, month.split("-")))[1]
        if seller == "CE":
            assert sorted(k for k, *_ in sales) == ["MECS", "WEC"]
        (price,) = {p for k, mw, p, v in sales}
        billing = sum(v for k, mw, p, v in sales)
        mw = sum(mw for k, mw, p, v in sales)
        daily = (billing / (days * mw)).quantize(D(".01"))
        assert all(abs(v - daily * days * m) <= D(".011") for k, m, p, v in sales)
        monroe = {k: m for k, m, p, v in sales if k.startswith("DECO.MONROE")}
        if seller == "DTE":
            assert set(monroe) <= {f"DECO.MONROE{j}" for j in range(1, 5)}
        yield dict(
            month=month,
            seller=seller,
            rows=len(sales),
            mw=mw,
            monroe_units=" ".join(sorted(k[-1] for k in monroe)),
            monroe12_reported_mw=sum(monroe.get(f"DECO.MONROE{j}", 0) for j in [1, 2])
            if monroe
            else "",
            monroe34_reported_mw=sum(monroe.get(f"DECO.MONROE{j}", 0) for j in [3, 4])
            if monroe
            else "",
            eqr_rate=price,
            usd=billing,
            usd_per_mw_day=daily,
        )


def report(rows):
    for seller in IDS.values():
        records = [r for r in rows if r["seller"] == seller]
        print(
            seller,
            "rows",
            sum(int(r["rows"]) for r in records),
            "gross 2025 $",
            sum(D(r["usd"]) for r in records if r["month"][:4] == "2025"),
        )
        assert len(records) == 21
        for r in records:
            year, m = map(int, r["month"].split("-"))
            days = monthrange(year, m)[1]
            vintage = year - (m < 6)
            if vintage >= 2025:
                assert AUCTION[vintage][((m - 6) % 12) // 3] == float(r["usd_per_mw_day"])
            assert abs(D(r["usd"]) - D(r["mw"]) * D(r["usd_per_mw_day"]) * days) < D("1.1")
            if m in [7, 9]:
                print(
                    r["month"],
                    r["mw"],
                    r["usd_per_mw_day"],
                    r["usd"],
                    r["monroe12_reported_mw"],
                    r["monroe34_reported_mw"],
                )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sales", type=Path)
    ap.add_argument("--form1", type=Path)
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    if args.form1:
        form1(args.form1)
    if args.sales:
        rows = list(parse(args.sales))
    else:
        with (ROOT / SALES).open() as f:
            rows = list(csv.DictReader(f))
    report(rows)
    if args.save:
        write(args.save / SALES, rows)
