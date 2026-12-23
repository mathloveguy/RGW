#!/usr/bin/env python3
"""Compare alternate annual generation records for flagged plant-months."""

import argparse
from collections import defaultdict
from csv import DictReader, DictWriter
from hashlib import sha256
from io import BytesIO
from math import fsum
from pathlib import Path
from sys import path as module_path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

PINS = {
    "f923_2022.zip": "2f030b7da3802b9310ecd93ef98014890d3519e6d1db55e5a49173121e5e82e4",
    "f923_2023.zip": "f96326c003bcdc0534144718c96fa8c31f803190e92b936b97d210db27acc557",
    "f923_2024.zip": "272055f2d748f6486fc3076abd5a40ec736dbff45458bdb4c895761278c50f2b",
    "f923_2025.zip": "1bff7092a86f6678c069c986829da5a23104048fc1aafb65b0776e3c904284de",
    "eia8602023.zip": "1447e23e608bea1523961542a90eb93ea86715067a37f211282541461049b46f",
    "steam_electric_generating_plant_statistics_large_plants_402_duration.parquet": "41bad9c87324897458766d26f90cc626b4a3e3548c258b8734fa70569636c951",
    "generating_plant_statistics_small_plants_410_duration.parquet": "7c38ee1febebf4f728c7b2b151d33e9cf200d9df2671eeedbf65690ec8f2cb59",
    "ferc1-xbrl-2023.zip": "353094b7d6383eba6254274f548227bdd48a61740c8f50ac08da5bc1edf6cafd",
}
YEARS = (2022, 2023, 2024, 2025)
MONTH1 = tuple("C" + c for c in "BCDEFGHIJKLM")
MONTH4 = tuple("OPQRSTUVWXYZ")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
XBRL = "{http://www.xbrl.org/2003/instance}"
XLINK = "{http://www.w3.org/1999/xlink}"


def verified(source):
    assert sha256(source.read_bytes()).hexdigest() == PINS[source.name], source.name
    return source


def num(x):
    return float(x) if x != "." else 0.0


def normalize(name):
    return " ".join(name.split())


def xlsx_sheet_rows(book, name):
    with ZipFile(book) as z:
        strings = [
            "".join(t.itertext()).strip() for t in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        sheets = ET.fromstring(z.read("xl/workbook.xml")).findall(".//" + NS + "sheet")
        (sheet,) = [s for s in sheets if s.get("name") == name]
        rid = sheet.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        (target,) = [
            r.get("Target")
            for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
            if r.get("Id") == rid
        ]
        with z.open("xl/" + target) as data:
            for _, row in ET.iterparse(data):
                if row.tag != NS + "row":
                    continue
                values = {}
                for cell in row:
                    v = cell.findtext(NS + "v")
                    if v is not None:
                        col = cell.get("r").rstrip("0123456789")
                        values[col] = strings[int(v)] if cell.get("t") == "s" else v
                yield values
                row.clear()


def eia_records(source, ids, rows):
    """Read named Page 1, generator Page 4 and annual nonutility Schedule 6."""
    p1, p4, annual = defaultdict(list), defaultdict(list), {}
    with ZipFile(source) as z:
        (book,) = [n for n in z.namelist() if "Schedules_2_3_4_5" in n]
        (balance,) = [n for n in z.namelist() if "6_7_NU" in n]
        for r in rows(BytesIO(z.read(book)), set(["A", "D", "G", "N", "O", "CR"] + list(MONTH1))):
            if r.get("A") == "Plant Id":
                assert r["CB"].endswith("January") and r["CM"].endswith("December")
            if r.get("A") in ids:
                p1[r["A"]].append(r)
        for r in xlsx_sheet_rows(BytesIO(z.read(book)), "Page 4 Generator Data"):
            if r.get("A") == "Plant Id":
                assert r["O"].endswith("January") and r["Z"].endswith("December")
            if r.get("A") in ids:
                p4[r["A"]].append(r)
        for r in rows(BytesIO(z.read(balance))):
            i = r.get("E")
            if i in ids:
                assert i not in annual, (source.name, i, r, annual.get(i))
                if any(r.get(k) in (None, ".", "") for k in "IJKLMNOPQRS"):
                    print("Incomplete Schedule 6 balance", source.name, i)
                    continue
                assert int(r["I"]) + int(r["J"]) == int(r["K"]) == int(r["S"])
                assert int(r["L"]) + int(r["M"]) == int(r["N"])
                assert int(r["N"]) + sum(int(r[k]) for k in "OPQR") == int(r["S"])
                annual[i] = r
    return p1, p4, annual


def ferc_original(source):
    """Read exact annual generation, name and footnotes from selected original filings."""
    prefixes = (
        "ALABAMA_POWER",
        "Florida_Power_&_Light",
        "Tampa_Electric",
        "Cleco_Power",
        "Deseret_Generation",
        "PacifiCorp",
        "Louisville_Gas_and_Electric",
        "Kentucky_Utilities",
        "Public_Service_Company_of_Oklahoma",
        "Duke_Energy_Kentucky",
    )
    facts, notes = defaultdict(set), defaultdict(set)
    with ZipFile(source) as z:
        for filename in z.namelist():
            if not filename.startswith(prefixes) or not filename.endswith(".xbrl"):
                continue
            root = ET.fromstring(z.read(filename))
            contexts = {r.get("id"): r for r in root if r.tag == XBRL + "context"}
            units = {
                r.get("id"): r.findtext(XBRL + "measure") for r in root if r.tag == XBRL + "unit"
            }
            names = {
                r.get("contextRef"): r.text for r in root if r.tag.endswith("}PlantName") and r.text
            }
            identifiers = {}
            for r in root:
                if not r.tag.endswith("}NetGenerationExcludingPlantUse") or not r.text:
                    continue
                c = contexts[r.get("contextRef")]
                if (
                    c.findtext(".//" + XBRL + "startDate") != "2023-01-01"
                    or c.findtext(".//" + XBRL + "endDate") != "2023-12-31"
                ):
                    continue
                name = names.get(r.get("contextRef"))
                if name is None:
                    continue
                entity = c.findtext(".//" + XBRL + "identifier")
                assert units[r.get("unitRef")].split(":")[-1] == "kWh"
                key = entity, normalize(name)
                facts[key].add(float(r.text))
                identifiers[r.get("contextRef")] = key
            fact_keys = {
                r.get("id"): identifiers[r.get("contextRef")]
                for r in root
                if r.get("contextRef") in identifiers
            }
            for link in root:
                if not link.tag.endswith("}footnoteLink"):
                    continue
                locs = {
                    el.get(XLINK + "label"): el.get(XLINK + "href")[1:]
                    for el in link
                    if el.tag.endswith("}loc")
                }
                text = {
                    el.get(XLINK + "label"): " ".join("".join(el.itertext()).split())
                    for el in link
                    if el.tag.endswith("}footnote")
                }
                for el in link:
                    if el.tag.endswith("}footnoteArc"):
                        key = fact_keys.get(locs.get(el.get(XLINK + "from")))
                        if key:
                            notes[key].add(text[el.get(XLINK + "to")])
    return facts, notes


def ferc_data(folder):
    import pyarrow.parquet as pq

    data = defaultdict(set)
    for name in PINS:
        if not name.endswith(".parquet"):
            continue
        for r in pq.read_table(
            folder / name,
            columns=[
                "entity_id",
                "plant_name",
                "start_date",
                "end_date",
                "net_generation_excluding_plant_use",
            ],
        ).to_pylist():
            year = int(r["end_date"][:4])
            if (
                year in YEARS
                and r["plant_name"]
                and r["start_date"] == f"{year}-01-01"
                and r["end_date"] == f"{year}-12-31"
            ):
                data[(year, r["entity_id"], normalize(r["plant_name"]))].add(
                    r["net_generation_excluding_plant_use"]
                )
    return data


def regressions(folder, eia, gaps, egrid, output):
    ferc = ferc_data(folder)
    original, footnotes = ferc_original(folder / "ferc1-xbrl-2023.zip")

    def net(year, entity, name):
        (value,) = ferc[(year, entity, name)]
        assert value is not None
        if year == 2023:
            assert original[(entity, name)] == {value}, (entity, name)
        return value / 1000

    def p1(year, id, movers=None):
        rs = eia[year][0].get(id, [])
        return (
            fsum(float(r["CR"]) for r in rs if movers is None or r["N"] in movers) if rs else None
        )

    # Explicit mapping avoids summing owner subtotals or similarly named sites.
    def sum_names(year, ent, names):
        return fsum(net(year, ent, n) for n in names)

    def big_bend(year):
        return sum_names(
            year,
            "C000116",
            [
                "Big Bend 1 CC",
                "Big Bend CT 4",
                "Big Bend 3&4" if year <= 2023 else "Big Bend 4",
                "Big Bend Solar & Storage" if year <= 2023 else "Big Bend Solar",
            ],
        )

    def fort_myers(year):
        return sum_names(year, "C001030", ["Ft Myers", "Ft Myers - Gas", "Ft Myers - Simple Cycle"])

    def barry(year):
        return sum_names(year, "C001552", ["Barry", "Barry CC"])

    def woodsdale(year):
        return net(year, "C000291", "Woodsdale CT")

    def coughlin(year):
        return net(year, "C000447", "Coughlin")

    def northeastern(year):
        return sum_names(year, "C000536", ["NORTHEASTERN 1&2", "NORTHEASTERN 3"])

    def bonanza(year):
        # An ownership-proportional thermal calculation only.
        return net(year, "C001245", "Bonanza (DGT Share)") / 0.9625

    def hunter(year):
        # Conditional ownership scaling, independent unit 2 reports disagree.
        return (
            net(year, "C001646", "Hunter Unit No. 1") / 0.9375
            + net(year, "C001646", "Hunter Unit No. 2") / 0.6031
            + net(year, "C001646", "Hunter Unit No. 3")
        )

    def trimble(year):
        # Steam owners cumulatively 75%, combustion turbine owners collectively 100%.
        steam = net(year, "C000553", "Trimble County") + net(year, "C000555", "Trimble County")
        ct = net(year, "C000553", "Trimble County CT") + net(year, "C000555", "Trimble County CT")
        return steam / 0.75 + ct

    def schedule6(year, id):
        record = eia[year][2].get(id)
        return int(record["I"]) - int(record["L"]) if record else None

    ferc_hunter2 = net(2023, "C001646", "Hunter Unit No. 2") / 0.6031
    dgt_hunter2 = net(2023, "C001245", "Hunter II (DGT Share)") / 0.25108
    assert abs(ferc_hunter2 - dgt_hunter2) > 700_000
    for key, phrase in [
        (("C001646", "Hunter Unit No. 2"), "60.31%"),
        (("C001245", "Hunter II (DGT Share)"), "25.108%"),
        (("C001245", "Bonanza (DGT Share)"), "96.25%"),
        (("C000553", "Trimble County"), "75%"),
        (("C000555", "Trimble County"), "60.75%"),
    ]:
        assert any(phrase in note for note in footnotes[key]), key
    print("Hunter unit 2 implied full MWh, PacifiCorp vs Deseret", ferc_hunter2, dgt_hunter2)

    # Page 4 is incomplete as a general plant total. Barry is an exceptional
    # match of every available-month aggregate, including negative unit values.
    bp1, bp4 = eia[2023][0]["3"], eia[2023][1]["3"]
    assert len(bp4) == 12 and {r["L"] for r in bp4 if r["O"] == "."} == {"A3C1", "A3ST"}
    assert all(r["CB"] == "." for r in bp1)
    for a, b in zip(MONTH1[1:], MONTH4[1:]):
        assert abs(fsum(num(r[a]) for r in bp1) - fsum(num(r[b]) for r in bp4)) < 0.01, (a, b)
    for r in bp4:
        assert fsum(num(r[k]) for k in MONTH4) == float(r["AA"])
    january = fsum(num(r["O"]) for r in bp4)
    page4_ytd = fsum(float(r["AA"]) for r in bp4)
    assert january == 1_034_123 and page4_ytd == 9_709_919
    assert abs(p1(2023, "3") + january - page4_ytd) < 0.01
    steam = fsum(float(r["AA"]) for r in bp4 if r["M"] == "ST")
    assert steam == net(2023, "C001552", "Barry") == 2_392_275
    assert barry(2023) - page4_ytd == 539_017
    assert net(2023, "C000116", "Big Bend Solar & Storage") == 23_360
    assert abs(p1(2023, "645", {"CT", "GT", "ST", "CA"}) - 4_806_129) < 0.001
    print(
        "Barry January Page 4 net, Page 4 annual, Form 1 steam, Form 1 CC, annual residual beyond Page 4",
        january,
        page4_ytd,
        steam,
        net(2023, "C001552", "Barry CC"),
        barry(2023) - page4_ytd,
    )

    # Confirm the new generator status and distinct Big Bend solar assets.
    from tva_observed import rows

    with ZipFile(folder / "eia8602023.zip") as z:
        gen = list(rows(BytesIO(z.read("3_1_Generator_Y2023.xlsx")), set("CDGIKZ") | {"AA", "P"}))
        own = list(rows(BytesIO(z.read("4___Owner_Y2023.xlsx")), set("CFHMN")))
    assert {
        (r["G"], r["AA"], r["Z"]) for r in gen if r.get("C") == "3" and r["G"] in {"A3C1", "A3ST"}
    } == {("A3C1", "2023", "11"), ("A3ST", "2023", "11")}
    assert {
        (r["I"], float(r["P"])) for r in gen if r.get("C") == "645" and r["I"] in {"PV", "BA"}
    } == {("PV", 19.8), ("BA", 12.6)}
    for id, name in [
        ("64641", "Big Bend II Solar"),
        ("65771", "Big Bend Agrivoltaics"),
        ("65772", "Big Bend Floating Solar I"),
    ]:
        assert any(r.get("C") == id and r["D"] == name for r in gen)
    assert any(
        r.get("C") == "7790" and r["F"] == "1" and r["M"] == "40230" and float(r["N"]) == 0.9625
        for r in own
    )

    cases = {
        "3": (barry, "FERC 402 annual, EIA Page 4 for sensitivity", page4_ytd),
        "612": (fort_myers, "FERC 402, three site groups", fort_myers(2023)),
        "645": (big_bend, "FERC 402 and 410, four site groups", big_bend(2023)),
        "1396": (coughlin, "FERC 402, previous-year discrepancy", None),
        "2963": (northeastern, "FERC 402, residual above gap gross", None),
        "6071": (trimble, "FERC 402 scaled shares, adjacent-year deviations", None),
        "6165": (hunter, "FERC 402 scaled shares, inconsistent owner totals", None),
        "7158": (woodsdale, "FERC 402, prior cross-check", woodsdale(2023)),
        "7790": (bonanza, "FERC 402 scaled thermal-only share, solar excluded", None),
        "6146": (
            lambda y: schedule6(y, "6146"),
            "EIA Schedule 6, prior cross-check",
            schedule6(2023, "6146"),
        ),
        "62949": (
            lambda y: schedule6(y, "62949"),
            "EIA Schedule 6, annual balance below Page 1",
            None,
        ),
    }
    records = []
    for id, r in sorted(egrid.items(), key=lambda pair: int(pair[0])):
        selected = gaps[2023, id]
        gross = (
            fsum(float(s["gross_mwh"]) for s in selected)
            if all(s["gross_mwh"] for s in selected)
            else None
        )
        assert abs(float(r["net_mwh"]) - p1(2023, id)) <= 0.27
        months_from4 = []
        unit_rows = eia[2023][1].get(id, [])
        for row in selected:
            column = MONTH4[int(row["month"]) - 1]
            v = [s[column] for s in unit_rows if s[column] != "."]
            if v:
                months_from4.append((row["month"], len(v), fsum(float(x) for x in v)))
        assert bool(months_from4) == (id == "3"), (id, months_from4)
        finder, label, conditional = cases.get(
            id,
            (
                lambda y: None,
                "No matched alternate annual record found in the selected FERC or EIA nonutility tables",
                None,
            ),
        )
        eia_mwh = [p1(y, id, {"ST"} if id == "7790" else None) for y in YEARS[:3]]
        alternate = [finder(y) for y in YEARS[:3]]
        numerator = float(r["co2_short_t"])
        records.append(
            dict(
                year=2023,
                id=id,
                name=r["name"],
                months=r["months"],
                source=label,
                gap_gross_mwh=gross,
                eia_prev_mwh=eia_mwh[0],
                alternate_prev_mwh=alternate[0],
                eia_mwh=eia_mwh[1],
                alternate_mwh=alternate[1],
                eia_next_mwh=eia_mwh[2],
                alternate_next_mwh=alternate[2],
                conditional_mwh=conditional,
                published_lb_mwh=r["published_lb_mwh"],
                conditional_lb_mwh=2000 * numerator / conditional if conditional else None,
            )
        )

    # Later annual figures use the EPA plus EIA naive calculation, not eGRID.
    later = [
        (2025, "3", barry, "FERC 402, gap gross plausibility"),
        (2025, "7158", woodsdale, "FERC 402, repeated gap"),
    ]
    for (year, id), gap in sorted(gaps.items()):
        if year in (2024, 2025) and id in eia[year][2]:
            later.append(
                (
                    year,
                    id,
                    lambda y, i=id: schedule6(y, i),
                    "EIA Schedule 6, gross less station use",
                )
            )
    for year, id, finder, label in sorted(later):
        selected = gaps[year, id]
        gross = (
            fsum(float(r["gross_mwh"]) for r in selected)
            if all(r["gross_mwh"] for r in selected)
            else None
        )
        eia_mwh, alternate = p1(year, id), finder(year)
        conditional = (
            alternate
            if (year, id) in {(2025, "3"), (2025, "7158"), (2025, "7826"), (2025, "879")}
            else None
        )
        numerator = float(selected[0]["epa_ytd_short_t"])
        assert all(float(r["epa_ytd_short_t"]) == numerator for r in selected)
        records.append(
            dict(
                year=year,
                id=id,
                name=selected[0]["name"],
                months="/".join(r["month"] for r in selected),
                source=label,
                gap_gross_mwh=gross,
                eia_prev_mwh=p1(year - 1, id),
                alternate_prev_mwh=finder(year - 1),
                eia_mwh=eia_mwh,
                alternate_mwh=alternate,
                eia_next_mwh=p1(year + 1, id) if year + 1 in eia else None,
                alternate_next_mwh=finder(year + 1) if year + 1 in eia else None,
                conditional_mwh=conditional,
                published_lb_mwh=None,
                conditional_lb_mwh=2000 * numerator / conditional if conditional else None,
            )
        )
        if (year, id) == (2025, "7826"):
            for y in (2022, 2023, 2024):
                assert abs(p1(y, id) - schedule6(y, id)) < 0.1
            fields = eia[year][2][id]
            assert fields["P"] == "4493050" and fields["Q"] == "213002"
            assert int(fields["P"]) + int(fields["Q"]) == alternate

    with output.open("w", newline="") as f:
        w = DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        for r in records:
            for k, v in r.items():
                if isinstance(v, float):
                    r[k] = round(v, 3)
            w.writerow(r)


def summary(project, path):
    """Recompute the annual rates from the compact extracts."""
    with (project / "gap_egrid.csv").open() as f:
        rates = {r["id"]: r for r in DictReader(f)}
    with (project / "gap_regions.csv").open() as f:
        regions = {r["region"]: r for r in DictReader(f)}
    with (project / "plant_gaps.csv").open() as f:
        later = {(r["year"], r["id"]): r for r in DictReader(f)}
    with path.open() as f:
        data = list(DictReader(f))
    assert {r["id"] for r in data if r["year"] == "2023"} == rates.keys()
    additions = defaultdict(float)
    cases = set()
    for r in data:
        if not r["conditional_mwh"]:
            continue
        i, year = r["id"], r["year"]
        alt = float(r["conditional_mwh"])
        if year == "2023":
            e = rates[i]
            old = float(e["net_mwh"])
            mass_lb = float(e["co2_short_t"]) * 2000
            if i in {"3", "612", "645"}:
                additions[e["region"]] += alt - old
                additions["US"] += alt - old
                cases.add(i)
        else:
            old = float(r["eia_mwh"])
            mass_lb = float(later[year, i]["epa_ytd_short_t"]) * 2000
        if year == "2023":
            assert abs(mass_lb / old - float(r["published_lb_mwh"])) < 0.00051
        assert abs(mass_lb / alt - float(r["conditional_lb_mwh"])) < 0.00051
        print(
            year,
            r["name"],
            f"{mass_lb / old:.3f} -> {mass_lb / alt:.3f} lb/MWh, {(alt / old - 1) * 100:.2f}% above alternative",
        )
    assert cases == {"3", "612", "645"}
    for region, extra in sorted(additions.items()):
        r = regions[region]
        total = float(r["net_mwh"])
        lb = float(r["co2_short_t"]) * 2000
        print(
            region, f"+{extra / 1e6:.6f} TWh, {lb / total:.3f} -> {lb / (total + extra):.3f} lb/MWh"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folder", nargs="?", type=Path, help="Public source files with their original names"
    )
    parser.add_argument(
        "--project",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Project directory with tva_observed.py and the gap CSVs",
    )
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("plant_annual.csv"))
    args = parser.parse_args()
    folder = args.folder
    if folder is None:
        summary(args.project, args.output)
        raise SystemExit
    for name in PINS:
        verified(folder / name)
    module_path.insert(0, str(args.project))
    from tva_observed import rows

    with (args.project / "gap_egrid.csv").open() as f:
        egrid = {r["id"]: r for r in DictReader(f)}
    gaps = defaultdict(list)
    with (args.project / "plant_gaps.csv").open() as f:
        for r in DictReader(f):
            y = int(r["year"])
            if y in (2023, 2024, 2025):
                gaps[y, r["id"]].append(r)
    ids = set(egrid) | {i for _, i in gaps}
    eia = {y: eia_records(folder / f"f923_{y}.zip", ids, rows) for y in YEARS}
    regressions(folder, eia, gaps, egrid, args.output)
    summary(args.project, args.output)
