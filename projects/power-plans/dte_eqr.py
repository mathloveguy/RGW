#!/usr/bin/env python3
"""Aggregate Blue Water signed 2024 Q1 transactions. See DTE_BLUE_WATER.md."""

import argparse
from collections import defaultdict
from math import fsum
from pathlib import Path

from michigan_eqr import Remote, FIELDS, pc, pq
from michigan_cems import write


def public():
    src = Remote("2024q1")
    if (src.etag, src.size) != ('"36d2aa4ba909854407b158ca09789614-6"', 3072417222):
        raise ValueError("Changed EQR object. Check the new snapshot.")
    key = "seller_company_id_ferc"
    for i in range(src.meta.num_row_groups):
        if not src.possible(i, key, ["C000415"]) or not src.possible(i, "product_name", ["ENERGY"]):
            continue
        sel = pc.equal(src.columns(i, [key])[key], "C000415")
        if pc.any(sel).as_py():
            t = src.columns(i, FIELDS)
            yield t.filter(pc.and_(sel, pc.equal(t["product_name"], "ENERGY")))


def aggregate(tables):
    data = defaultdict(list)
    ids = set()
    for t in tables:
        for r in t.filter(
            pc.equal(t["point_of_delivery_specific_location"], "DECO.CC.BWEC")
        ).to_pylist():
            assert r["seller_company_id_ferc"] == "C000415" and r["product_name"] == "ENERGY"
            assert r["customer_company_name"] == "MIDCONTINENT INDEPENDENT SYSTEM OPERATOR, INC"
            assert r["transaction_unique_id"] not in ids
            ids.add(r["transaction_unique_id"])
            assert r["timezone"] == "ES" and r["rate_units"] == "$/MWH"
            when = r["transaction_begin_date"]
            inc = r["increment_name"]
            assert inc in ("H", "5") and when.year == 2024 and 1 <= when.month <= 3
            assert r["transaction_quantity"] == r["standardized_quantity"]
            data[when.month, inc].append(r["transaction_quantity"])
    for m in (1, 2, 3):
        h = data[m, "H"]
        f = data[m, "5"]
        assert h and f
        yield dict(
            year=2024,
            month=m,
            h_count=len(h),
            h_mwh=round(fsum(h), 4),
            five_min_count=len(f),
            five_min_mwh=round(fsum(f), 4),
            combined_mwh=round(fsum(h + f), 4),
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--local",
        type=Path,
        help="DTE ENERGY records from the same quarter. Otherwise use public byte ranges.",
    )
    ap.add_argument("--save", type=Path, required=True)
    args = ap.parse_args()
    args.save.mkdir(exist_ok=True, parents=True)
    batches = pq.ParquetFile(args.local).iter_batches() if args.local else public()
    write(args.save / "dte_eqr.csv", aggregate(batches))
