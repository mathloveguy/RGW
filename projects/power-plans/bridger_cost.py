#!/usr/bin/env python3
"""Check conversion timing, cost aggregation and the Bridger retirement sensitivity."""
from datetime import date
from io import BytesIO
from math import isclose
from sys import argv
from zipfile import ZipFile

from pacificorp_audit import DISCOUNT_RATE, ST_PATTERNS, parse_xlsb


def read(z, design, market="MN"):
    pat = ST_PATTERNS[design].format(S=market)
    name, = [n for n in z.namelist() if "/ST/" in n and pat in n and n.endswith(".xlsb")]
    w = parse_xlsb(BytesIO(z.read(name)))
    b, c = w["Build Costs"], w["Cost Summary"]
    assert [b[3][i] for i in range(4, 24)] == list(range(2026, 2046))
    assert [c[4][i] for i in range(3, 23)] == list(range(2027, 2047))
    for i, j in [(5, 47), (9, 48), (11, 27)]:
        for k in range(20):
            assert abs(c[j][k+3] - b[i][k+4]/1000) < 1e-7
        assert abs(c[j][2] - b[i][2]/1000) < 1e-7
    for k in range(19):
        assert abs(c[66][k+3] - b[7][k+5]/1000) < 1e-7
    assert c[25][1].strip() == "Retirement Costs" and c[69][1].strip() == "Total System Cost"
    assert c[19][1].strip() == "Gas Conversions - FOM"
    return w


def fleet(w, year):
    row, = [r for i, r in w["Generator_by_Category"].items()
            if i and r[1] == "Coal-Conversions" and r[29] == year]
    assert isclose(w["Cost Summary"][19][year-2024], row[11]/1000)
    return row[28], row[11]/1000


def main(path):
    with ZipFile(path) as z:
        sc, hh, alt, ref = (read(z, d, f) for d, f in [
            ("Base SC", "MN"), ("Base HH", "MN"), ("Base HH", "SC"), ("BDG Retire", "MN")])
        hours = 24 * (date(2032, 1, 1) - date(2031, 6, 1)).days
        print("Post-outage hours, max generation MWh, $/MWh per $1M", hours, 349*hours,
              1e6/(349*hours))
        for year in (2031, 2032, 2033):
            (a, x), (b, y), (c, v), (d, u) = (fleet(w, year) for w in (sc, hh, alt, ref))
            rate = (v-y)/(c-b)
            residual = x-u-268*rate
            print(year, "SC, HH, HH/SC, retire (MW, fixed $M)", (a,x), (b,y), (c,v), (d,u))
            print("Inferred $/MW, fixed residual $M, $/MWh at full output",
                  1e6*rate, residual, 1e6*residual/(349*hours))
            if year > 2031:
                assert abs(residual) < 1e-6 and isclose(a-d, 268)
        print("Base SC retirement ($M) by Cost Summary year",
              [(j+2024, sc["Cost Summary"][25][j]) for j in (8, 9)])
        print("Retire minus convert, $M: dispatch, 2034 nominal retirement gap, PV gap,"
              " ST total gap, rest, PV reduction for tie, share of gap")
        for f in ("LN", "MN", "MM", "HH", "SC"):
            r, g = (read(z, d, f)["Cost Summary"] for d in ("BDG Retire", "BDG GCV"))
            delta = r[25][10] - g[25][10]
            retirement = r[25][2] - g[25][2]
            assert isclose(delta/(1+DISCOUNT_RATE)**8, retirement, abs_tol=1e-6)
            assert max(abs(r[25][j]-g[25][j]) for j in range(3,23) if j != 10) < 1e-6
            diff = r[69][2] - g[69][2]
            print(f, delta, retirement, diff, diff-retirement, max(0,diff), max(0,diff)/retirement)
            if f == "MN":
                print("2034 charge levels, $M", r[25][10], g[25][10])
                print("Retirement NPV delta if charged a year earlier, $M", retirement * DISCOUNT_RATE)


if __name__ == "__main__":
    main(argv[1])
