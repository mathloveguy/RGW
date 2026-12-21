#!/usr/bin/env python3
"""Infer a common change in DTE's CO2 factor from rounded pollutant tables."""

import argparse
import csv
from hashlib import sha256
from pathlib import Path
from subprocess import check_output

from dte_filed import HASHES
from michigan_cems import write, METRIC

ROOT = Path(__file__).resolve().parent
# Hypotheses inferred from portfolio 2. Test the other portfolios unchanged.
FACTORS = {"nox": 15600, "so2": 146250, "pm": 32500, "co": 26000, "voc": 58500}


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def extract(pdf):
    if sha256(pdf.read_bytes()).hexdigest() != HASHES[96]:
        raise ValueError("Changed A-15")
    pages = (
        check_output(["pdftotext", "-layout", "-f", "80", "-l", "108", pdf, "-"])
        .decode()
        .split("\f")
    )

    def series(page):
        return [
            [int(x.replace(",", "")) for x in line.split("1x1")[-1].split()]
            for line in pages[page - 80].splitlines()
            if "Combined Cycle" in line
        ]

    for plan, p in enumerate([80, 87, 94, 101], 1):
        carbon = series(p)
        other = [series(p + 1)[:2], series(p + 1)[2:]] + [series(p + n) for n in [2, 3, 4]]
        assert len(carbon) == 2 and all(len(rows) == 2 for rows in other)
        for i, row in enumerate(carbon):
            for pos in range(-len(row), 0):
                yield dict(
                    plan=plan,
                    train_count=i + 1,
                    year=2047 + pos,
                    co2=row[pos],
                    **{k: source[i][pos] for k, source in zip(FACTORS, other)},
                )
    voc = pages[25].split("Volatile Organic Carbon")[1].split("Mercury")[0]
    totals = [
        line.split()[-3:]
        for line in voc.splitlines()
        if line.lstrip().startswith(("Combined Cycle", "Total"))
    ]
    assert totals[-1] == totals[-2] == ["269", "257", "329"]


def mass(tons, conversion, label):
    print(
        label,
        round(tons * conversion / 1e6, 5),
        "Mt",
        round(tons * conversion / 12e6, 5),
        "Mt/yr over 12 years",
    )


def ratios(records):
    def band(ys, key):
        pairs = [(a["co2"], a[key]) for a in ys]
        lo = max((x - 0.5) / (y + 0.5) for x, y in pairs)
        hi = min((x + 0.5) / (y - 0.5) for x, y in pairs if y > 0)
        assert lo <= hi
        return lo, hi

    before = [a for a in records if a["year"] < 2035]
    after = [a for a in records if a["year"] >= 2035]
    assert len(before) == 5 and len(after) == 24
    bounds = []
    for key in FACTORS:
        low, high = band(before, key)
        lo2, hi2 = band(after, key)
        a, b = 1 - hi2 / low, 1 - lo2 / high
        assert a <= 0.95 <= b
        bounds.append((a, b))
        print(
            key,
            "pre and post totals",
            [
                (sum(r["co2"] for r in group), sum(r[key] for r in group))
                for group in (before, after)
            ],
            f"{a:.6%} to {b:.6%}",
        )
    print(
        "Shared interval necessary",
        f"{max(a for a, b in bounds):.6%} to {min(b for a, b in bounds):.6%}",
    )


def report(raw):
    data = [{k: int(v) for k, v in r.items()} for r in raw]
    filed = {int(r["year"]): r for r in read("dte_filed.csv")}
    assert len({(r["plan"], r["train_count"], r["year"]) for r in data}) == len(data)
    errs = []
    rem = {}
    for p in range(1, 5):
        subset = [r for r in data if r["plan"] == p]
        hits = 0
        for r in subset:
            y, i = r["year"], r["train_count"]
            if p <= 2:
                assert int(filed[y][f"p{p}_cc{i}"]) == r["co2"]
            for k, f in FACTORS.items():
                fit = r["co2"] * (20 if y >= 2035 else 1) / f
                if abs(fit - r[k]) < 0.5:
                    hits += 1
                else:
                    errs.append((p, i, y, k, r[k], round(fit, 3)))
        rem[p] = sum(r["co2"] for r in subset if r["year"] >= 2035)
        print(
            "Portfolio",
            p,
            hits,
            "of",
            len(subset) * 5,
            "residual",
            rem[p],
            "conditional captured",
            rem[p] * 19,
        )
    assert [e[:4] for e in errs] == [(4, 2, y, "voc") for y in (2044, 2045, 2046)]
    print("Exceptions", errs)
    ratios([r for r in data if r["plan"] == 2])
    diff = sum(int(r["p2"]) - int(r["p1"]) for r in filed.values())
    print("Fleet gap", diff, "after zero proposed CC stack CO2 from 2035", diff - rem[2])
    print("Change per point lower removal, proposed and both", rem[2] / 5, (rem[2] - rem[1]) / 5)
    for scale, label in [(METRIC, "if short tons"), (1, "if metric")]:
        mass(19 * rem[2], scale, label)
        annual = [
            (int(r["p2_cc1"]) + int(r["p2_cc2"])) * 19 * scale / 1e6
            for y, r in filed.items()
            if y >= 2035
        ]
        print("annual range, Mt", min(annual), max(annual))
    for end in (2036, 2039, 2046):
        residual = sum(r["co2"] for r in data if r["plan"] == 2 and 2035 <= r["year"] <= end)
        print(
            "Through",
            end,
            "residual",
            residual,
            "additional at equal fuel",
            19 * residual,
            "at equal MWh, proxies",
            round(residual * (20 * 6.5 / 8.42 - 1)),
        )
    r = filed[2045]
    c = int(r["p2_cc1"]) + int(r["p2_cc2"])
    print(
        "2045 lower bound",
        int(r["other"]) - 138 * 8760,
        "proxy TWh",
        *(round(c / (8.42 * rate * 0.05) / 1e6, 5) for rate in (116.65 / 2000, 52.91 / 1000)),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", type=Path)
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    if args.pdf:
        if not args.save:
            ap.error("Use --save with --pdf")
        rows = list(extract(args.pdf))
        report(rows)
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "dte_pollutants.csv", rows)
    else:
        report(read("dte_pollutants.csv"))
