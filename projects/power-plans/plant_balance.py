#!/usr/bin/env python3
"""Check Martin Lake and Woodsdale eGRID2023 denominators against annual records."""

import argparse
from csv import DictReader
from hashlib import sha256
from io import BytesIO
from math import fsum
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from tva_observed import rows

PINS = {
    2022: "2f030b7da3802b9310ecd93ef98014890d3519e6d1db55e5a49173121e5e82e4",
    2023: "f96326c003bcdc0534144718c96fa8c31f803190e92b936b97d210db27acc557",
    2024: "272055f2d748f6486fc3076abd5a40ec736dbff45458bdb4c895761278c50f2b",
}
ID = "6146"


def generator_rows(book):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with ZipFile(book) as z:
        strings = [
            "".join(t.itertext()).strip() for t in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        with z.open("xl/worksheets/sheet9.xml") as sheet:
            for _, row in ET.iterparse(sheet):
                if row.tag != ns + "row":
                    continue
                d = {}
                for cell in row:
                    v = cell.findtext(ns + "v")
                    if v is not None:
                        d[cell.get("r").rstrip("0123456789")] = (
                            strings[int(v)] if cell.get("t") == "s" else v
                        )
                if d.get("A") == ID:
                    yield d
                row.clear()


def annual(folder, year):
    path = folder / f"f923_{year}.zip"
    assert sha256(path.read_bytes()).hexdigest() == PINS[year]
    with ZipFile(path) as z:
        (name,) = [n for n in z.namelist() if "6_7_NU" in n]
        (s,) = [r for r in rows(BytesIO(z.read(name))) if r.get("E") == ID]
        if year == 2023:
            (name,) = [n for n in z.namelist() if "2_3_4_5" in n]
            units = list(generator_rows(BytesIO(z.read(name))))
            assert {r["L"] for r in units} == {"1", "2", "3"}
            assert all(
                r["O"] == "." and int(r["AA"]) == sum(int(r[k]) for k in "PQRSTUVWXYZ")
                for r in units
            )
            print("Page 4 Feb-Dec net MWh", sum(int(r["AA"]) for r in units))
    assert s["F"] == "N" and all(float(s[k]) == 0 for k in "JMOQR")
    net = int(s["I"]) - int(s["L"])
    assert net == int(s["P"])
    plant, increments, ct = [], [], []
    for r in rows(path, set("AGLNOR") | {"CB", "CF", "CR"}):
        if r.get("A") == "7158":
            ct.append(r)
        if r.get("A") == ID:
            plant.append(r)
        elif (
            r.get("A") == "99999"
            and (r.get("G"), r.get("L"), r.get("N")) == ("TX", "2", "ST")
            and r.get("O") in {"DFO", "SUB", "LIG"}
        ):
            increments.append(r)
    if year == 2023:
        assert all(r["CB"] == "." and r["R"] == "M" for r in plant)
        assert {r["O"] for r in plant} == {"DFO", "SUB", "LIG"}
        print(
            "January TX sector 2 ST increment for the same fuels, MWh",
            fsum(float(r["CB"]) for r in increments),
        )
    reported = fsum(float(r["CR"]) for r in plant)
    print(
        year,
        "gross, station use, net, Page 1, difference MWh",
        s["I"],
        s["L"],
        net,
        reported,
        round(net - reported, 3),
    )
    assert ct
    if year == 2023:
        assert len(ct) == 3 and all(r["CF"] == "." and r["G"] == "OH" for r in ct)
    return net, fsum(float(r["CR"]) for r in ct)


def woodsdale(folder):
    from dte_history import verify
    import pyarrow.parquet as pq

    table = pq.read_table(
        verify(
            folder / "steam_electric_generating_plant_statistics_large_plants_402_duration.parquet"
        ),
        filters=[("entity_id", "=", "C000291"), ("plant_name", "=", "Woodsdale CT")],
        columns=["end_date", "net_generation_excluding_plant_use"],
    )
    series = {}
    for year in PINS:
        vals = [
            r["net_generation_excluding_plant_use"] / 1000
            for r in table.to_pylist()
            if str(r["end_date"]) == f"{year}-12-31"
        ]
        assert vals and len(set(vals)) == 1
        series[year] = vals[0]
    return series


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path, help="Folder containing EIA-923 final ZIPs, 2022–2024")
    ap.add_argument("--gaps", type=Path, default=Path(__file__).with_name("plant_gaps.csv"))
    args = ap.parse_args()
    records = {y: annual(args.folder, y) for y in PINS}
    nets = {y: pair[0] for y, pair in records.items()}
    woods = woodsdale(args.folder)
    for y in PINS:
        print(
            "Woodsdale",
            y,
            "FERC, EIA, difference",
            woods[y],
            records[y][1],
            round(woods[y] - records[y][1], 3),
        )
    with Path(__file__).with_name("gap_egrid.csv").open() as f:
        (ct,) = [r for r in DictReader(f) if r["id"] == "7158"]
    print(
        "Woodsdale published and alternate",
        ct["published_lb_mwh"],
        round(2000 * float(ct["co2_short_t"]) / woods[2023], 3),
    )
    print("Rate premium in percent", round(100 * (woods[2023] / float(ct["net_mwh"]) - 1), 4))
    with args.gaps.open() as f:
        (jan,) = [r for r in DictReader(f) if r["year"] == "2023" and r["id"] == ID]
    assert jan["month"] == "1"
    # eGRID2023 rev2 PLNT23 ORISPL 6146, columns PLNGENAN, PLCO2AN, PLCO2RTA
    denominator = 11322156
    tons = float(jan["epa_ytd_short_t"])
    assert tons == 13996318.363 and round(tons * 2000 / denominator, 3) == 2472.377
    print("CAMD January gross MWh, CO2 short tons", jan["gross_mwh"], jan["co2_short_t"])
    print(
        "lb CO2/MWh, published and alternative denominator",
        round(tons * 2000 / denominator, 3),
        round(tons * 2000 / nets[2023], 3),
    )
    print(
        "Published rate above conditional rate, percent",
        round(100 * (nets[2023] / denominator - 1), 4),
    )
    with Path(__file__).with_name("gap_regions.csv").open() as f:
        for r in DictReader(f):
            if r["region"] in ("ERCT", "US"):
                override = float(r["net_mwh"]) + nets[2023] - denominator
                print(
                    r["region"],
                    r["published_lb_mwh"],
                    round(2000 * float(r["co2_short_t"]) / override, 3),
                )
