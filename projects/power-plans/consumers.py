#!/usr/bin/env python3
"""Consumers Energy U-22127. Sensitivities, not a reproduction of Aurora.

Read local CSV with no arguments. --pdf rebuilds A-16/23/31 and A-49 from
three public filings. A-26 is image-only: visually transcribed below.
"""

import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
YEARS = range(2031, 2051)
SEASONS = ["summer", "fall", "winter", "spring"]
# A-26 capacity position, summer/fall/winter/spring, PY 2031 onward.
# PDF 0010 pp. 62,91 and 0011 pp. 20,49. Last spring is PY 2049.
POSITION = [
    [
        1523,
        1228,
        1026,
        958,
        2100,
        2111,
        1648,
        1594,
        1519,
        1035,
        1448,
        1107,
        1028,
        1053,
        1085,
        929,
        1172,
        1367,
        1339,
        2197,
    ],
    [
        1522,
        1369,
        1232,
        1014,
        2146,
        1964,
        1652,
        1532,
        1478,
        1099,
        1004,
        948,
        960,
        956,
        1030,
        947,
        737,
        1201,
        1148,
        1940,
    ],
    [
        1677,
        1533,
        1232,
        903,
        1590,
        1330,
        1193,
        1455,
        1322,
        717,
        713,
        683,
        700,
        686,
        767,
        696,
        734,
        1389,
        994,
        1669,
    ],
    [
        873,
        622,
        400,
        400,
        1329,
        985,
        995,
        935,
        974,
        669,
        563,
        519,
        531,
        596,
        700,
        558,
        400,
        400,
        400,
    ],
]
# Auction clearing prices in $/MW-day. Feb fixed to 28 days as in A-16.
AUCTION = {2025: (666.50, 91.60, 33.20, 69.88), 2026: (424.30, 33.92, 35.97, 7.61)}
SEASON_MONTHS = [[6, 7, 8], [9, 10, 11], [12, 13, 14], [15, 16, 17]]
DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
TOTAL_CT, THETFORD = 1375, 919
PV_GAP = 115_051_000
RATE = 0.075


def digest(folder, n):
    f = folder / f"U-22127-{n:04}.pdf"
    hashes = dict(
        reversed(r.split()) for r in (ROOT / "consumers_sources.sha256").read_text().splitlines()
    )
    if hashlib.sha256(f.read_bytes()).hexdigest() != hashes[f.name]:
        raise ValueError(f"Source changed: {f.name}")
    return f


def readpages(path, start, end):
    return subprocess.check_output(
        ["pdftotext", "-layout", "-f", str(start), "-l", str(end), path, "-"], text=True
    ).split("\f")


def as_int(s):
    return 0 if s == "-" else int(s.replace(",", ""))


def extract(folder):
    part2, part3, suppl = (digest(folder, i) for i in [10, 11, 156])
    a23 = readpages(part2, 40, 40)[0]
    plans = {
        k: as_int(v) for k, v in re.findall(r"Support Plan (1[abc])\b.*?([\d,]{8,})\s*$", a23, re.M)
    }
    assert (plans["1b"] - plans["1c"]) * 1000 == PV_GAP
    print("A-23 2026 k$", plans)
    a16 = readpages(part2, 9, 9)[0]
    prices = {
        int(c[1]): list(map(as_int, c[4:]))
        for l in a16.splitlines()
        if len(c := l.split()) == 16 and c[0].isdigit() and c[1].isdigit()
    }
    assert set(prices) == set(range(2025, 2051))
    # Table A-31, column l for gas, p for storage, c for wind.
    ratios = {}
    for q in readpages(part3, 122, 125)[:4]:
        season = next(x for x in SEASONS if x in q.lower())
        for l in q.splitlines():
            c = l.split()
            if len(c) == 17 and c[0].isdigit():
                ratios[int(c[1]), season] = [int(c[j].rstrip("%")) for j in (12, 16, 3)]
    for i, s in enumerate(SEASONS):
        for y, v in zip(YEARS, POSITION[i]):
            # A-25/26 ratios match ending calendar years for winter and spring.
            ratio_year = min(y + (i >= 2), 2050)
            gas, storage, wind = ratios[ratio_year, s]
            assert abs(TOTAL_CT * gas / 100 - [1306, 1251, 1059, 1073][i]) <= 0.51
            months = []
            for m in SEASON_MONTHS[i]:
                cy = y + (m - 1) // 12
                if cy <= 2050:
                    months.append(prices[cy][(m - 1) % 12])
            assert len(months) == (1 if y == 2050 and s == "winter" else 3)
            yield dict(
                py=y,
                season=s,
                ratio_year=ratio_year,
                position=v,
                gas_pct=gas,
                storage_pct=storage,
                wind_pct=wind,
                usd_first=months[0],
                usd_second=months[1] if len(months) > 1 else 0,
                usd_third=months[2] if len(months) > 1 else 0,
            )


def emissions(folder):
    q = readpages(digest(folder, 156), 4, 4)[0]
    assert "MIRPP Scenario 1" in q
    rows = {}
    for line in q.splitlines():
        tag = re.match(r"\s*\((\d+)\.\)", line)
        if tag:
            rows[int(tag[1])] = list(map(as_int, line.split()[-24:]))
    cols = {
        15: "CT_line15",
        16: "CT_line16",
        24: "CCS_line24",
        26: "DEK",
        27: "THET",
        28: "new_resources",
        32: "Midland",
        34: "PPA",
        35: "owned",
        36: "owned_plus_PPA",
    }
    for j, y in enumerate(range(2027, 2051)):
        assert abs(rows[35][j] + rows[34][j] - rows[36][j]) <= 1
        assert abs(sum(rows[i][j] for i in range(15, 28)) - rows[28][j]) <= 5
        yield dict(year=y, **{v: rows[k][j] for k, v in cols.items()})


def seasonal_pv(row, vintage=None, rate=RATE):
    """2026 $ per seasonal MW. Repeat an auction shape with A-16 escalation."""
    idx = SEASONS.index(row["season"])
    py = row["py"]
    total = 0
    for m, k in zip(SEASON_MONTHS[idx], ("usd_first", "usd_second", "usd_third")):
        year = py + (m - 1) // 12
        if year > 2050:
            continue
        gross = (
            row[k]
            if vintage is None
            else AUCTION[vintage][idx] * 1.022 ** (py - vintage) * DAYS[(m - 1) % 12]
        )
        total += gross / (1 + rate) ** (year - 2026)
    return total


def gap(row, buffer=0):
    return THETFORD * row["gas_pct"] / 100 - row["position"] + buffer


def report(data, carbon):
    assert len(data) == 79
    print("Turbine accounting, minimum remaining ZRCs by season.")
    for s in SEASONS:
        rows = [r for r in data if r["season"] == s]
        print(
            s,
            "CT",
            THETFORD * rows[0]["gas_pct"] / 100,
            "first four years",
            [round(-gap(r), 2) for r in rows[:4]],
            "minimum",
            round(min(-gap(r) for r in rows), 2),
        )
    for margin in (0, 400):
        needed = [
            (max(0, gap(r, margin)) * 100 / r["storage_pct"], r["py"], r["season"]) for r in data
        ]
        print(
            "Additional battery MW to satisfy credit floor",
            margin,
            "peak",
            max(needed),
            "years 2031-35",
            [round(max(v for v, y, s in needed if y == yr), 2) for yr in range(2031, 2036)],
        )
    neg = [r for r in data if gap(r) > 0]
    print("Negative cells without Thetford", len(neg), sorted((r["py"], r["season"]) for r in neg))
    print("Revaluation in 2026 dollars. Seasonal PV differences per constant accredited MW")
    for vintage in [2025, 2026]:
        p = AUCTION[vintage]
        print(vintage, "annual benchmark", sum(a * b for a, b in zip(p, [92, 91, 90, 92])))
        for horizon in (2035, 2050):
            rows = [r for r in data if r["py"] < horizon or horizon == 2050]
            delta = [seasonal_pv(r) - seasonal_pv(r, vintage) for r in rows]
            unit = sum(delta)
            terms = [sum(d for r, d in zip(rows, delta) if r["season"] == s) for s in SEASONS]
            print(
                "through",
                "Dec 2050" if horizon == 2050 else "May 2035",
                "by season",
                [round(t, 2) for t in terms],
                "total",
                round(unit, 2),
                "threshold MW",
                round(PV_GAP / unit, 2),
            )
            if horizon == 2050:
                print(
                    "summer only, 300 MW price change to advantage $m",
                    round(-300 * terms[0] / 1e6, 3),
                )
                print("300 MW all seasons: remaining $m", round((PV_GAP - 300 * unit) / 1e6, 3))
                print("break-even with heterogeneous seasonal surplus:", end=" ")
                # Identical other resources and no negative capacity sales: one illustrative path.
                effect = sum(
                    min(r["position"], THETFORD * r["gas_pct"] / 100) * d
                    for r, d in zip(rows, delta)
                )
                print(
                    "static reduction $m",
                    round(effect / 1e6, 3),
                    "fraction of path",
                    round(PV_GAP / effect, 4),
                )
    print(
        "For a zero price alternative, break-even MW",
        round(PV_GAP / sum(map(seasonal_pv, data)), 2),
    )
    for k in ("DEK", "THET", "CT_line15", "CT_line16", "CCS_line24", "Midland", "owned_plus_PPA"):
        print(
            k,
            "through 2049, 2050, full total tons",
            sum(r[k] for r in carbon[:-1]),
            carbon[-1][k],
            sum(r[k] for r in carbon),
        )
    print(
        "Midland calendar 2030-40", sum(r["Midland"] for r in carbon if 2030 <= r["year"] <= 2040)
    )
    print("Last increase", carbon[-1]["owned_plus_PPA"] - carbon[-2]["owned_plus_PPA"])


def read(path):
    with path.open() as f:
        return [
            {k: v if k == "season" else int(v) for k, v in r.items()} for r in csv.DictReader(f)
        ]


def write(path, rows):
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", type=Path)
    ap.add_argument("--save", type=Path)
    opt = ap.parse_args()
    cap, co2 = "consumers_zrc.csv", "consumers_co2.csv"
    resource = list(extract(opt.pdf)) if opt.pdf else read(ROOT / cap)
    fleet = list(emissions(opt.pdf)) if opt.pdf else read(ROOT / co2)
    report(resource, fleet)
    if opt.save:
        write(opt.save / cap, resource)
        write(opt.save / co2, fleet)
