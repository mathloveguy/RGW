#!/usr/bin/env python3
"""Reconcile the co-owner's annual Bridger portfolios, 2026-45, with Appendix C."""

import argparse
import csv
import re
from hashlib import sha256
from pathlib import Path
from subprocess import check_output

from michigan_cems import write

ROOT = Path(__file__).resolve().parent
PLANS = "with_ng with_exit with_ccs with_ng300 with_ng500 without_ng without_prb without_exit without_ccs without_ng300 without_prb300 without_ng500 without_prb500".split()
FILES = {
    "IPC25.pdf": "2486e89ab5a34a8215615a805062e8dfb52c33135d5c463b02d5310e53c27331",
    "IPC25AppC.pdf": "76d21981558c034a04c67764de153e3e6181ecb179079c428a360db264943897",
}
YEARS = range(2026, 2046)
BUILD = "coal_exit conversion new_gas h2 wind solar four_hr eight_hr pumped hundred_hr geothermal nuclear dr forecast_ee bundled_ee".split()


EXTRA = "shift no_2029 no_2029_30 simple_2030 no_new_gas more_ee more_dr smr pumped".split()
PLANS += EXTRA


def extract(folder):
    for file, digest in FILES.items():
        if sha256((folder / file).read_bytes()).hexdigest() != digest:
            raise ValueError("Check updated " + file)

    def pages(file, first, last):
        return (
            check_output(
                ["pdftotext", "-layout", "-f", str(first), "-l", str(last), folder / file, "-"]
            )
            .decode()
            .split("\f")
        )

    cost = pages("IPC25.pdf", 126, 126)[0]
    npv = [
        int(x.replace(",", ""))
        for x in re.findall(r"^\s*With(?:out)? 111\(d\).*?\$([0-9,]+)", cost, re.M)
    ]
    assert len(npv) == 13 and "6.62%" in cost
    app = pages("IPC25AppC.pdf", 51, 111)
    costs = " ".join(pages("IPC25.pdf", 127, 128))
    for name in [
        "Load Shift",
        "No Gas 2029",
        "No Gas 2029/2030",
        "Forced SCCT 2030",
        "No New Gas",
        "More EE",
        "More DR",
        "SMR",
        "Pumped Hydro",
    ]:
        m = re.search(r"^\s*" + re.escape(name) + r"\s+\$([0-9,]+)", costs, re.M)
        assert m, name
        npv.append(int(m[1].replace(",", "")))
    tables = {}
    for k, pollutant in enumerate(("co2", "so2", "nox")):
        series = {}
        for pg, idx in (
            (93, [0, 1, 2, 5, 7, 6, 8]),
            (94, [0, 3, 4, 5, 6, 9, 10, 11, 12]),
            (95, [0] + list(range(14, 22))),
            (96, [0] + [None] * 7 + [13, None]),
        ):
            page = app[pg + 4 * k - 51]
            assert pollutant in page.lower()
            rows = [
                s.replace(",", "").split()
                for s in page.splitlines()
                if re.match(r"^\s*(202[6-9]|20[34]\d|Total)\s", s)
            ]
            assert [r[0] for r in rows] == [str(y) for y in YEARS] + ["Total"]
            assert all(len(r) == len(idx) + 1 for r in rows)
            for j, c in enumerate(idx, 1):
                if c is None:
                    continue
                x = [int(r[j]) for r in rows]
                assert abs(sum(x[:-1]) - x[-1]) <= 10 and series.setdefault(c, x) == x
        tables[pollutant] = series
    series = tables["co2"]

    def builds(idx):
        page = app[idx]
        out = {
            int(s.split()[0]): s.replace(",", "").split()[1:]
            for s in page.splitlines()
            if re.match(r"^\s*20(2[6-9]|[34]\d)\s", s)
        }
        assert list(out) == list(YEARS)
        return out

    ref = builds(0)
    shift = builds(20)
    for y in YEARS:
        other = ref[y].copy()
        if y in (2029, 2033):
            other[5] = str(int(other[5]) + 50)
            other[6] = str(int(other[6]) - 50)
        assert other == shift[y], (y, ref[y], shift[y])
    for rank, name, counts in [
        (1, "PRB", [36, 22, 2, 0]),
        (2, "NG", [24, 36, 0, 0]),
        (3, "Exit", [0, 2, 49, 9]),
        (4, "CCS", [0, 0, 9, 51]),
    ]:
        line = " ".join([str(rank), "Bridger 3&4", name] + list(map(str, counts)))
        assert line in " ".join(app[60].split())
    for i, plan in enumerate(PLANS):
        index = i if i < 13 else 20 if i == 13 else 22 + i - 14
        annual = builds(index)
        page = app[index].replace(",", "")
        assert f"Portfolio Cost: ${npv[i]} M" in " ".join(page.split())
        (sub,) = [s.split()[1:] for s in page.splitlines() if s.strip().startswith("Subtotal")]
        assert len(sub) == len(BUILD)
        new = next(s for s in page.splitlines() if s.strip().startswith("2030 ")).split()
        assert new[1:3] == (
            ["-350", "350"]
            if "_ng" in plan or plan in EXTRA
            else ["0", "0"]
            if "_prb" in plan
            else ["-350", "0"]
            if "_exit" in plan
            else ["-78", "0"]
        )
        yield dict(
            plan=plan,
            npv_musd=npv[i],
            co2_metric_t=series[i][-1],
            so2_metric_t=tables["so2"][i][-1],
            nox_metric_t=tables["nox"][i][-1],
            **{f"new_gas_{y}": int(annual[y][2]) for y in range(2026, 2031)},
            **dict(zip(BUILD, map(int, sub))),
            **{f"co2_{y}": v for y, v in zip(YEARS, series[i][:-1])},
        )


def report(data):
    assert [r["plan"] for r in data] == PLANS
    for i, j in [(k, 0) for k in range(13, 22)] + [
        (1, 0),
        (7, 5),
        (5, 6),
        (9, 10),
        (11, 12),
        (2, 0),
        (8, 5),
    ]:
        a, b = data[i], data[j]
        x = [int(b[f"co2_{y}"]) - int(a[f"co2_{y}"]) for y in YEARS]
        delta = int(a["npv_musd"]) - int(b["npv_musd"])
        raw = int(b["co2_metric_t"]) - int(a["co2_metric_t"])
        pv = sum(t / 1.0662**n for n, t in enumerate(x, 1))
        assert abs(sum(x) - raw) <= 20
        print(
            a["plan"],
            "vs",
            b["plan"],
            "added NPV $M",
            delta,
            "lower t",
            raw,
            "raw and discounted $/t",
            round(delta * 1e6 / raw, 3),
            round(delta * 1e6 / pv, 3),
            "lower t 2026-29,2030-35,2036-45",
            sum(x[:4]),
            sum(x[4:10]),
            sum(x[10:]),
            "annual wins after 2029",
            sum(t > 0 for t in x[4:]),
            "lower SO2 and NOx metric t",
            *[int(b[z + "_metric_t"]) - int(a[z + "_metric_t"]) for z in ["so2", "nox"]],
            "delta new gas MW",
            int(a["new_gas"]) - int(b["new_gas"]),
        )
        if "_prb" in b["plan"]:
            print(
                "PV rounding interval",
                (delta - 1) * 1e6 / pv,
                (delta + 1) * 1e6 / pv,
                "PV delta as percent",
                100 * delta / int(b["npv_musd"]),
            )

    shift_cost = 1e6 * (int(data[0]["npv_musd"]) - int(data[13]["npv_musd"]))
    for start in [2034, 2033]:
        volume = {y: 50 if y < start else 100 for y in range(2029, 2046)}
        hrs = 4 * 92
        pv_mw = sum(m / 1.0662 ** (year - 2025) for year, m in volume.items())
        print(
            "100 MW starting",
            start,
            "MWh, discounted MW-years, $/kW-year, $/shifted MWh",
            hrs * sum(volume.values()),
            round(pv_mw, 3),
            round(shift_cost / pv_mw / 1000, 2),
            round(shift_cost / pv_mw / hrs, 2),
        )
    for k in (0, 13, 14, 15, 17):
        print(
            data[k]["plan"],
            "New gas MW to 2030",
            sum(int(data[k][f"new_gas_{y}"]) for y in range(2026, 2031)),
        )
    print(
        "Preferred less shift before 2029 (t)",
        sum(int(data[0][f"co2_{y}"]) - int(data[13][f"co2_{y}"]) for y in (2026, 2027, 2028)),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path)
    ap.add_argument("--save", type=Path)
    a = ap.parse_args()
    if a.source:
        if not a.save:
            ap.error("Supply --save alongside --source")
        data = list(extract(a.source))
        a.save.mkdir(exist_ok=True, parents=True)
        write(a.save / "idaho_bridger.csv", data)
    else:
        with (ROOT / "idaho_bridger.csv").open() as f:
            data = list(csv.DictReader(f))
    report(data)
