#!/usr/bin/env python3
"""Extract EIA net generation for Fermi 2 and operational data for Blue Water."""

import argparse
from calendar import monthrange
from collections import defaultdict
import csv
from hashlib import sha256
from io import BytesIO
from math import fsum
from pathlib import Path
from zipfile import ZipFile

from tva_observed import rows
from michigan_cems import HASHES, write

ROOT = Path(__file__).resolve().parent
GEN = ["C" + l for l in "BCDEFGHIJKLM"]
FUEL = ["B" + l for l in "PQRSTUVWXYZ"] + ["CA"]


def verify(path):
    sums = dict(reversed(l.split()) for l in (ROOT / "dte_sources.sha256").read_text().splitlines())
    if sha256(path.read_bytes()).hexdigest() != (HASHES | sums)[path.name]:
        raise ValueError(f"Review changed archive {path.name}")
    return path


def sites(folder):
    with ZipFile(verify(folder / "eia8602025.zip")) as z:
        f = BytesIO(z.read("3_1_Generator_Y2025.xlsx"))
        for r in rows(f, set("CDGPHRS")):
            if (r.get("C") == "1729" and r["G"] == "2") or r.get("C") == "62192":
                print("2025 EIA-860", *(r[k] for k in "CDGHPRS"), flush=True)


def inputs(folder):
    for y in range(2014, 2027):
        yield (
            y,
            rows(
                verify(folder / f"f923_{y}.zip"),
                set(["A", "C", "D", "N", "O", "CQ", "CR", "CS"] + FUEL + GEN),
            ),
        )


def eia(inputs):
    for y, series in inputs:
        n = 9 if y == 2026 else 12
        units = []
        for r in series:
            if r.get("A") == "Plant Id":
                assert r["CB"].endswith("January") and r["CM"].endswith("December")
            if r.get("A") != "62192" and not (r.get("A") == "1729" and r["O"] == "NUC"):
                continue
            if y < 2023 and r["A"] == "62192":
                continue
            assert int(r["CS"]) == y

            def field(k):
                if r[k] == ".":
                    assert y == 2024 and r["A"] == "62192" and k in ("BP", "CB")
                    return None
                return float(r[k])

            gen = [field(k) for k in GEN[:n]]
            assert abs(fsum(x for x in gen if x is not None) - float(r["CR"])) <= 6
            if r["A"] == "1729":
                assert r["C"] == "2" and r["N"] == "ST"
                units.append(("Fermi", gen, [0] * n))
            else:
                assert r["O"] == "NG" and r["N"] in ["CT", "CA"]
                fuel = [field(k) for k in FUEL[:n]]
                assert abs(fsum(x for x in fuel if x is not None) - float(r["CQ"])) <= 6
                units.append((r["N"], gen, fuel))
        print("EIA", y, [k for k, g, f in units], flush=True)
        assert [u for u, g, f in units].count("Fermi") == 1
        if y >= 2023:
            assert sorted(k for k, g, f in units) == ["CA", "CT", "Fermi"]
        for i in range(n):
            (nuclear,) = [g[i] for k, g, f in units if k == "Fermi"]
            if y == 2024 and i == 0:
                assert all(g[i] is None and f[i] is None for k, g, f in units if k != "Fermi")
                bw = heat = ""
            else:
                bw = sum(g[i] for k, g, f in units if k != "Fermi")
                heat = sum(f[i] for k, g, f in units if k != "Fermi")
            yield dict(
                year=y,
                month=i + 1,
                fermi_mwh=nuclear,
                blue_net_mwh=bw if y >= 2023 else "",
                blue_eia_mmbtu=heat if y >= 2023 else "",
            )


def epa(folder, y):
    data = defaultdict(list)
    with ZipFile(verify(folder / f"epacems-{y}.zip")) as z:
        for part in sorted(z.namelist()):
            with z.open(part) as f:
                header = next(csv.reader([next(f).decode()]))
                i = header.index("CO2 Mass (short tons)")
                j = header.index("Heat Input (mmBtu)")
                assert [header[k] for k in [2, 3, 6, 7, 8]] == [
                    "Facility ID",
                    "Unit ID",
                    "Date",
                    "Hour",
                    "Operating Time",
                ]
                for r in csv.reader(l.decode() for l in f if l.startswith(b'"MI",')):
                    if r[2] != "62192":
                        continue
                    assert float(r[8]) == 0 or r[i] and r[j]
                    data[int(r[6][5:7])].append(
                        (r[3], r[6], r[7], float(r[i] or 0), float(r[j] or 0))
                    )
    print("CEMS", y, sorted({a[0] for v in data.values() for a in v}), flush=True)
    for m, records in data.items():
        assert len(set(a[:3] for a in records)) == len(records)
        assert {x[0] for x in records} == {"11", "12"}
        assert len(records) == monthrange(y, m)[1] * 48
        yield (y, m), (round(fsum(a[3] for a in records), 6), round(fsum(a[4] for a in records), 6))


def extract(folder):
    sites(folder)
    return join(
        list(eia(inputs(folder))), dict(pair for y in range(2023, 2027) for pair in epa(folder, y))
    )


def join(result, observations):
    for r in result:
        key = r["year"], r["month"]
        r["blue_co2_short_t"], r["blue_epa_mmbtu"] = (
            observations[key] if r["year"] >= 2023 else ("", "")
        )
    return result


def form1(folder):
    import pyarrow.parquet as pq

    tab = pq.read_table(
        verify(
            folder / "steam_electric_generating_plant_statistics_large_plants_402_duration.parquet"
        ),
        columns=[
            "plant_name",
            "net_generation_excluding_plant_use",
            "start_date",
            "end_date",
            "filing_name",
        ],
        filters=[
            ("entity_id", "=", "C000415"),
            ("plant_name", "in", ["Fermi 2", "Blue Water Energy Center"]),
        ],
    )
    result = {}
    for r in tab.to_pylist():
        y = int(str(r["end_date"])[:4])
        assert str(r["start_date"]) == f"{y}-01-01" and str(r["end_date"]) == f"{y}-12-31"
        k = "fermi_mwh" if r["plant_name"] == "Fermi 2" else "blue_net_mwh"
        p = result.setdefault(
            y, dict(year=y, filing=r["filing_name"], fermi_mwh="", blue_net_mwh="")
        )
        assert p["filing"] == r["filing_name"] and p[k] == ""
        p[k] = r["net_generation_excluding_plant_use"] / 1000
    assert sorted(result) == list(range(2021, 2026))
    return [result[y] for y in sorted(result)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--save", type=Path, required=True)
    args = ap.parse_args()
    args.save.mkdir(exist_ok=True, parents=True)
    write(args.save / "dte_form1.csv", form1(args.folder))
    write(args.save / "dte_history.csv", extract(args.folder))
