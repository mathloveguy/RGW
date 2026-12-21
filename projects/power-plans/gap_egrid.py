#!/usr/bin/env python3
"""Compare flagged 2023 plant IDs to the eGRID 2023 revision 2 plant table."""

from csv import DictReader
from hashlib import sha256
from pathlib import Path
import argparse
from collections import defaultdict
from math import fsum
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from michigan_cems import write


def table(path, sheet):
    assert (
        sha256(path.read_bytes()).hexdigest()
        == "895cd81dd8662406189ad8adf5a2578dcb362cdb5cff7cca81b10ee6bd2447c6"
    )
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    fields, header = {
        4: (
            "C D E N V AF AK AO AU BC CA CM",
            "PSTATABB PNAME ORISPL SUBRGN CAPDFLAG CHPFLAG PLHTIAN PLNGENAN PLCO2AN PLCO2RTA UNCO2 UNCO2SRC",
        ),
        7: ("B I O W", "SUBRGN SRNGENAN SRCO2AN SRCO2RTA"),
        9: ("A G M U", "YEAR USNGENAN USCO2AN USCO2RTA"),
    }[sheet]
    fields = fields.split()
    with ZipFile(path) as z:
        strings = [
            "".join(t.itertext()).strip() for t in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        with z.open(f"xl/worksheets/sheet{sheet}.xml") as sheet:
            for _, row in ET.iterparse(sheet):
                if row.tag != ns + "row":
                    continue
                d = {}
                for c in row:
                    k = c.get("r").rstrip("0123456789")
                    if k not in fields:
                        continue
                    v = c.findtext(ns + "v")
                    if v is not None:
                        d[k] = strings[int(v)] if c.get("t") == "s" else v
                if row.get("r") == "2":
                    names = [d[k] for k in fields]
                    assert names == header.split()
                elif int(row.get("r")) > 2 and d.get(fields[1]):
                    yield dict(zip(names, (d.get(k, "") for k in fields)))
                row.clear()


def extract(path, gaps):
    from calendar import monthrange

    screen = defaultdict(list)
    for r in gaps:
        if r["year"] == "2023":
            screen[r["id"]].append(r)
    plants = list(table(path, 4))
    assert not any(r["ORISPL"] == "99999" for r in plants)
    output = []
    for p in plants:
        key = p["ORISPL"]
        if key not in screen:
            continue
        rows = screen.pop(key)
        r = rows[0]
        assert p["PSTATABB"] == r["state"]
        net = float(p["PLNGENAN"])
        co2 = float(p["PLCO2AN"])
        rate = float(p["PLCO2RTA"])
        net_diff = net - float(r["eia_ytd_mwh"])
        co2_diff = co2 - float(r["epa_ytd_short_t"])
        assert abs(net_diff) < 0.5 and abs(co2_diff) < 0.01
        assert p["UNCO2SRC"] == "EPA/CAPD" and abs(2000 * co2 / net - rate) < 0.001
        selected = (
            int(r["blank_months"]) == 1
            and int(r["hours"]) == monthrange(2023, int(r["month"]))[1] * 24
            and not any(
                int(r[k]) for k in ("no_op_value", "missing_co2_in_operation", "op_no_gross")
            )
        )
        mass = fsum(float(b["co2_short_t"]) for b in rows)
        output.append(
            dict(
                id=key,
                name=p["PNAME"],
                state=p["PSTATABB"],
                region=p["SUBRGN"],
                months="/".join(b["month"] for b in rows),
                single_all_hours=int(selected),
                net_mwh=round(net, 3),
                co2_short_t=round(co2, 3),
                net_vs_eia_mwh=round(net_diff, 3),
                co2_vs_epa_short_t=round(co2_diff, 3),
                published_lb_mwh=round(rate, 3),
                gap_short_t=round(mass, 3),
                omit_gap_lb_mwh=round((co2 - mass) * 2000 / net, 3),
            )
        )
    print("Unmatched positive CO2 screen", list(screen))
    assert list(screen) == ["55098"]
    areas = []
    for p in list(table(path, 7)) + list(table(path, 9)):
        code = p.get("SUBRGN", "US")
        pre = "US" if code == "US" else "SR"
        net = float(p[pre + "NGENAN"])
        co2 = float(p[pre + "CO2AN"])
        rate = float(p[pre + "CO2RTA"])
        sites = [r for r in plants if code == "US" or code == r["SUBRGN"]]
        net_diff = net - fsum(float(r["PLNGENAN"] or 0) for r in sites)
        mass_diff = co2 - fsum(float(r["PLCO2AN"] or 0) for r in sites)
        if abs(net_diff) > 0.01 or abs(mass_diff) > 0.01 or abs(2000 * co2 / net - rate) > 0.001:
            raise ValueError((code, net_diff, mass_diff, 2000 * co2 / net - rate))
        subset = [
            r for r in output if r["single_all_hours"] and (code == "US" or code == r["region"])
        ]
        if not subset:
            continue
        mass = fsum(r["gap_short_t"] for r in subset)
        areas.append(
            dict(
                region=code,
                plants=len(sites),
                net_mwh=round(net, 3),
                co2_short_t=round(co2, 3),
                net_vs_sum_mwh=round(net_diff, 3),
                co2_vs_sum_short_t=round(mass_diff, 3),
                published_lb_mwh=round(rate, 3),
                screened=len(subset),
                gap_short_t=round(mass, 3),
                omit_gap_lb_mwh=round((co2 - mass) * 2000 / net, 3),
            )
        )
    return output, areas


def report(plants, areas):
    selected = [r for r in plants if int(r["single_all_hours"])]
    print(
        len(plants), "matches,", len(selected), "with one gap and positive operation in each hour"
    )
    for r in selected:
        print(r["name"], r["region"], r["published_lb_mwh"], r["omit_gap_lb_mwh"])
    for r in areas:
        print(r["region"], r["screened"], r["published_lb_mwh"], r["omit_gap_lb_mwh"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book", type=Path)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    if args.book:
        if not args.save:
            parser.error("Use --save with --book")
        with (here / "plant_gaps.csv").open() as f:
            result = extract(args.book, DictReader(f))
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "gap_egrid.csv", result[0])
        write(args.save / "gap_regions.csv", result[1])
        report(*result)
    else:
        with (here / "gap_egrid.csv").open() as f, (here / "gap_regions.csv").open() as g:
            report(list(DictReader(f)), list(DictReader(g)))
