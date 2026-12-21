#!/usr/bin/env python3
"""Match EPA hour-beginning records to EIA-923 net MWh at Jim Bridger in Wyoming."""

import argparse
from calendar import monthrange
from collections import defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from io import BytesIO
from math import fsum
from pathlib import Path
from zipfile import ZipFile
import csv
import gzip

from coal_history import HASHES, netrows, rows
from michigan_cems import HASHES as EXTENDED, write, METRIC

ROOT = Path(__file__).resolve().parent
UNITS = {f"BW7{u}": u for u in range(1, 5)}
CAP = {1: 531, 2: 539, 3: 523, 4: 526}


def verify(folder, name):
    path = folder / name
    if sha256(path.read_bytes()).hexdigest() != (HASHES | EXTENDED)[name]:
        raise ValueError(name)
    return path


def mapping(folder):
    with verify(folder, "cross.csv").open(encoding="utf-8-sig") as f:
        lookup = {
            r["CAMD_UNIT_ID"]: int(r["EIA_GENERATOR_ID"])
            for r in csv.DictReader(f)
            if r["CAMD_PLANT_ID"] == "8066"
        }
    assert lookup == UNITS
    with ZipFile(verify(folder, "eia8602025.zip")) as z:
        plants = [
            r
            for r in rows(BytesIO(z.read("3_1_Generator_Y2025.xlsx")), {"C", "G", "R", "S", "AH"})
            if r.get("C") == "8066"
        ]
        assert {int(r["G"]): int(r["R"]) for r in plants} == CAP
        for r in plants:
            assert r["R"] == r["S"] and r["AH"] == ("NG" if int(r["G"]) <= 2 else "SUB")


def gen(folder, y):
    result = {}
    for r in netrows(verify(folder, f"f923_{y}.zip")):
        if r.get("A") == "Plant Id":
            cols = [k for k, v in r.items() if v.startswith("Net Generation") and "Year" not in v]
            (ytd,) = [k for k, v in r.items() if v.startswith("Net Generation") and "Year" in v]
            assert len(cols) == 12 and r[cols[0]].endswith("January")
        if r.get("A") != "8066":
            continue
        u = int(r["L"])
        n = 9 if y == 2026 else 12
        assert sum(int(r[col]) for col in cols[:n]) == int(r[ytd])
        for m, c in enumerate(cols[:n], 1):
            assert (m, u) not in result
            result[m, u] = int(r[c])
    return result


def hours(folder, y):
    with ZipFile(verify(folder, f"epacems-{y}.zip")) as z:
        for name in sorted(z.namelist()):
            with z.open(name) as f:
                hdr = next(csv.reader([next(f).decode()]))
                i, j, k, l = [
                    hdr.index(x)
                    for x in (
                        "CO2 Mass (short tons)",
                        "Heat Input (mmBtu)",
                        "Primary Fuel Type",
                        "NOx Mass (lbs)",
                    )
                ]
                assert hdr[6:10] == ["Date", "Hour", "Operating Time", "Gross Load (MW)"]
                for r in csv.reader(
                    line.decode() for line in f if line.startswith(b'"WY","Jim Bridger",8066,')
                ):
                    u = UNITS[r[3]]
                    dt = datetime.fromisoformat(r[6]) + timedelta(hours=int(r[7]))
                    t = float(r[8])
                    assert not t or all(r[x] for x in (9, i, j))
                    yield (
                        dt,
                        u,
                        t,
                        t * float(r[9] or 0),
                        float(r[i] or 0),
                        float(r[j] or 0),
                        r[k],
                        float(r[l] or 0),
                        int(t > 0 and not r[l]),
                    )


def metrics(folder, y, cache=None):
    generation = gen(folder, y)
    grouped = defaultdict(list)
    for dt, u, *values in hours(folder, y):
        grouped[dt.month, u].append((dt, *values))
    assert set(grouped) == set(generation)
    if cache:
        with gzip.open(cache / f"bw{y}.csv.gz", "wt") as f:
            w = csv.writer(f)
            w.writerow("unit date op gross_mwh co2 heat fuel nox missing_nox".split())
            for (m, u), rs in sorted(grouped.items()):
                w.writerows((u, *r) for r in rs)
    for (m, u), rs in sorted(grouped.items()):
        n = monthrange(y, m)[1] * 24
        assert len(rs) == len({r[0] for r in rs}) == n
        run = [r for r in rs if r[1] > 0]
        h, g, c, q, no, miss = [round(fsum(r[j] for r in rs), 4) for j in (1, 2, 3, 4, 6, 7)]
        assert all(r[0].year == y for r in rs)
        yield dict(
            year=y,
            month=m,
            unit=u,
            primary_fuel="/".join(sorted({r[5] for r in rs})),
            eia_net_mwh=generation[m, u],
            epa_gross_mwh=g,
            co2_short_t=c,
            heat_mmbtu=q,
            nox_lb=no if not miss else "",
            nox_missing_hours=int(miss),
            operating_hours=h,
            online_bins=len(run),
            first_hour=run[0][0].isoformat(timespec="hours") if run else "",
            last_hour=run[-1][0].isoformat(timespec="hours") if run else "",
        )


def summary(rs, tag):
    def total(k):
        return fsum(float(r[k]) for r in rs)

    net = total("eia_net_mwh")
    gross = total("epa_gross_mwh")
    heat = total("heat_mmbtu")
    co2 = total("co2_short_t") * METRIC
    nox = total("nox_lb")
    hrs = sum(24 * monthrange(int(r["year"]), int(r["month"]))[1] for r in rs)
    print(
        tag,
        round(net),
        round(gross),
        round(co2),
        round(co2 / net, 5),
        round(heat / net, 4),
        round(nox / net, 5),
        round(heat),
        round(total("operating_hours") / hrs, 4),
    )
    return net, co2, heat, nox


def report(records):
    def get(pair, first, last):
        return [
            r
            for r in records
            if int(r["unit"]) in pair and first <= 100 * int(r["year"]) + int(r["month"]) <= last
        ]

    print(
        "Period units net_MWh gross_MWh metric_t t_per_MWh heat_rate NOx_lb_per_MWh MMBtu run_share"
    )
    for year in range(2022, 2027):
        for pair in [(1, 2), (3, 4)]:
            section = get(pair, year * 100 + 1, year * 100 + 12)
            assert len(section) == (18 if year == 2026 else 24)
            summary(section, (year, pair))
    print(
        "First converted operation",
        *[
            min(r["first_hour"] for r in get([u], 202401, 202412) if r["first_hour"])
            for u in (1, 2)
        ],
    )
    for a, b in [(202201, 202312), (202406, 202609), (202510, 202609)]:
        v, g, h, n = summary(get([1, 2], a, b), (a, b, "12"))
        q, c, r, x = summary(get([3, 4], a, b), (a, b, "34"))
        print(
            "Ratios, gas/pair vs 34, t/MWh, heat rate, NOx",
            g / v * q / c,
            h / v * q / r,
            n / v * q / x,
        )
    for y in (2024, 2025):
        z = get([1, 2], y * 100 + 6, y * 100 + 12)
        net, co2, heat, nox = summary(z, (y, "June-Dec"))
        proxy = net * 349 / (CAP[1] + CAP[2])
        print(
            "Net utilization at 2025 rating, rescaled MWh, metric t, conditional $/MWh",
            proxy / (349 * 5136),
            round(proxy),
            round(co2 * proxy / net),
            14.023e6 / proxy,
        )
    full = [r for r in records if int(r["unit"]) <= 2 and int(r["year"]) >= 2024]
    for i in range(12, len(full) // 2 + 1):
        group = full[2 * i - 24 : 2 * i]
        end = f"{group[-1]['year']}-{int(group[-1]['month']):02d}"
        print(
            "Trailing year", end, "pair MMBtu", round(fsum(float(r["heat_mmbtu"]) for r in group))
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources", type=Path)
    p.add_argument("--save", type=Path)
    args = p.parse_args()
    if args.sources:
        if not args.save:
            p.error("Specify --save with --sources")
        mapping(args.sources)
        data = [r for y in range(2022, 2027) for r in metrics(args.sources, y)]
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "bridger_units.csv", data)
    else:
        with (ROOT / "bridger_units.csv").open() as f:
            data = list(csv.DictReader(f))
    report(data)
