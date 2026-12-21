#!/usr/bin/env python3
"""NIPSCO planning tradeoffs and observed production by coal unit. See NIPSCO.md."""

from collections import defaultdict
from calendar import monthrange
import argparse
import csv
from hashlib import sha256
from io import BytesIO
from math import fsum
from pathlib import Path
from zipfile import ZipFile
from michigan_cems import HASHES, ROOT, METRIC, write

TARGETS = {
    ("6085", "17"): "Schahfer17",
    ("6085", "18"): "Schahfer18",
    ("997", "12"): "MichiganCity12",
}
ACTUAL = "nipsco_coal.csv"
RATINGS = "miso_ratings.csv"
# Seasonal capacity under the Future 2 system mix for 2030. A proxy for 2029 only.
COAL = 0.771
BATTERY = 0.831
GAP = 730
TOLL = 15


def ratings(folder):
    from tva_observed import rows
    from miso_orders import CODES

    path = folder / "eia8602025.zip"
    assert (
        sha256(path.read_bytes()).hexdigest()
        == "2b27929d26cc1da9ad6a530da1cac6718cd8496098ee560c4d47cfffd96d08ba"
    )
    with ZipFile(path) as z:
        for row in rows(BytesIO(z.read("3_1_Generator_Y2025.xlsx")), set("CDFGNOPRS")):
            key = (row.get("C"), row.get("G"))
            if key in CODES or key in TARGETS:
                yield dict(
                    plant_id=key[0],
                    plant=row["D"],
                    county=row["F"],
                    unit=key[1],
                    node=row.get("N", ""),
                    eqr=row.get("O", ""),
                    nameplate_mw=row["P"],
                    summer_mw=row["R"],
                    winter_mw=row["S"],
                )


def observed(folder):
    from coal_history import HASHES as HIST, netrows

    for year in range(2022, 2027):

        def checked(name):
            f = folder / name
            assert sha256(f.read_bytes()).hexdigest() == (HIST | HASHES)[name]
            return f

        months = range(1, 10 if year == 2026 else 13)
        net = {}
        for r in netrows(checked(f"f923_{year}.zip")):
            if r.get("A") == "Plant Id":
                cols = [
                    k for k, x in r.items() if x.startswith("Net Generation") and "Year" not in x
                ]
                assert len(cols) == 12 and r[cols[0]].endswith("January")
            unit = TARGETS.get((r.get("A"), r.get("L")))
            if not unit:
                continue
            for m in months:
                assert (unit, m) not in net
                net[unit, m] = float(r[cols[m - 1]])
        hours = defaultdict(list)
        with ZipFile(checked(f"epacems-{year}.zip")) as z:
            for part in sorted(z.namelist()):
                with z.open(part) as f:
                    hdr = next(csv.reader([next(f).decode()]))
                    di, hi, ti, gi, ci = [
                        hdr.index(k)
                        for k in [
                            "Date",
                            "Hour",
                            "Operating Time",
                            "Gross Load (MW)",
                            "CO2 Mass (short tons)",
                        ]
                    ]
                    for r in csv.reader(s.decode() for s in f if s.startswith(b'"IN",')):
                        u = TARGETS.get((r[2], r[3]))
                        if not u:
                            continue
                        t = float(r[ti])
                        assert 0 <= t <= 1 and (not t or r[gi] and r[ci])
                        m = int(r[di][5:7])
                        hours[u, m].append(
                            (r[di], int(r[hi]), t * float(r[gi] or 0), float(r[ci] or 0))
                        )
        for m in months:
            for unit in TARGETS.values():
                data = hours[unit, m]
                assert (
                    len({(d, h) for d, h, g, c in data}) == len(data) == 24 * monthrange(year, m)[1]
                )
                yield dict(
                    year=year,
                    month=m,
                    unit=unit,
                    net_mwh=net[unit, m],
                    gross_mwh=round(fsum(g for d, h, g, c in data), 5),
                    co2_short_t=round(fsum(c for d, h, g, c in data), 5),
                    positive_hours=sum(g > 0 for d, h, g, c in data),
                )


def history(data):
    for year in range(2022, 2027):
        for plant in ("Schahfer", "MichiganCity"):
            rows = [r for r in data if int(r["year"]) == year and r["unit"].startswith(plant)]
            n = fsum(float(r["net_mwh"]) for r in rows)
            g = fsum(float(r["gross_mwh"]) for r in rows)
            c = fsum(float(r["co2_short_t"]) for r in rows) * METRIC
            print(
                year,
                plant,
                "net/gross MWh, tCO2, t/net MWh",
                round(n),
                round(g),
                round(c),
                round(c / n, 3),
            )
    print(
        "2026Q2 Schahfer net MWh",
        sum(
            float(r["net_mwh"])
            for r in data
            if int(r["year"]) == 2026
            and 4 <= int(r["month"]) <= 6
            and r["unit"].startswith("Schahfer")
        ),
    )


def compare(data):
    sch = sum(float(r["summer_mw"]) for r in data if str(r["plant_id"]) == "6085")
    mc = sum(float(r["summer_mw"]) for r in data if str(r["plant_id"]) == "997")
    assert (sch, mc) == (722, 455)
    print("MW credits and residual signed gap, positive = need, negative = surplus")
    for a in (0, mc):
        for b in (0, sch / 2, sch):
            residual = GAP - COAL * (a + b)
            print(
                "Michigan City",
                a,
                "Schahfer",
                b,
                "credit",
                round(GAP - residual, 3),
                "gap",
                round(residual, 3),
            )
        useful = min(sch * COAL, GAP - a * COAL)
        match = useful / BATTERY
        annual = match * TOLL * 12 / 1000
        print(
            "Schahfer credited toward gap",
            round(useful, 3),
            "equivalent battery MW",
            round(match, 3),
            "toll $m/year",
            round(annual, 3),
            "years per capital step",
            *[round(v / annual, 3) for v in (39, 498)],
        )
    for ratio in (0.95, BATTERY, 0.6, 0.428):
        need = GAP / ratio
        print(
            "battery fraction",
            ratio,
            "900 MW residual",
            round(GAP - 900 * ratio, 3),
            "MW needed",
            round(need, 2),
            "annual $m",
            round(need * TOLL * 12 / 1000, 2),
        )
    print("900 MW threshold", GAP / 900)
    print("2030 winter/summer ratings of 900 MW battery", 0.717 * 900, BATTERY * 900)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sources", type=Path)
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    if args.sources:
        result = list(ratings(args.sources)), list(observed(args.sources))
    else:
        result = []
        for name in [RATINGS, ACTUAL]:
            with (ROOT / name).open() as f:
                result.append(list(csv.DictReader(f)))
    compare(result[0])
    history(result[1])
    if args.save:
        for name, items in zip([RATINGS, ACTUAL], result):
            write(args.save / name, items)
