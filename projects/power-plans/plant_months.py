"""Plant-month checks for PLANT_ANNUAL.md. Use the shipped extract or rebuild from public archives."""

import argparse
import re
from collections import defaultdict
from csv import DictReader, DictWriter, reader
from decimal import Decimal as D
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from plant_annual import MONTH1, MONTH4, eia_records, xlsx_sheet_rows

ROOT = Path(__file__).resolve().parent
IDS = ("3", "612", "645", "1396")

# FPSC docket 20230001-EI, Tampa Electric Schedule A4, column C (MWh).
# Manual transcription of station totals, with ST1 and GT6 as cross-checks.
# Take the revised April through June schedules filed in August 2023.
# month: (document, PDF page, thermal station, ST1, GT6)
A4 = {
    1: ("04317-2023", 21, 713326, 203445, 197307),
    2: ("04317-2023", 23, 653917, 167012, 159989),
    3: ("04317-2023", 25, 359521, 55520, 125722),
    4: ("04962-2023", 30, 94976, 0, -3530),
    5: ("04962-2023", 48, 202204, 0, 102397),
    6: ("04962-2023", 66, 558529, 173704, 192597),
    7: ("04962-2023", 12, 761481, 207892, 216519),
    11: ("06736-2023", 12, 643130, 163778, 183240),
}

# Actual performance data filed at the Florida PSC. Units are net MWh.
# 00261-2024, p. 5 row 17 (Fort Myers 2), 01171-2024 p. 40 row 14 (Big Bend 4).
FPL_CC = (
    714336,
    531742,
    961459,
    819651,
    893151,
    906366,
    953992,
    1028845,
    855520,
    873578,
    854448,
    917055,
)
TECO_ST4 = tuple(
    map(
        D,
        [
            "23309",
            "66583",
            "178048",
            "42597",
            "0",
            "0",
            "116615",
            "121341",
            "116303",
            "85008",
            "135768.4",
            "147393.8",
        ],
    )
)
# FPL Schedule A4, column 4, PDF page 11. Sum gas and light oil for each peaker.
# month: (document, 3A, 3B, 3C, 3D, separate black-start GT)
FPL_A4 = {
    9: ("05746-2023", 7925, 7842, 10926, 13067, 58),
    11: ("06696-2023", 4222, 3965, 2738, 8550, 32),
    12: ("00388-2024", 3902, 1401, 917, 8601, 0),
}


def camd(archive):
    """Sum reported mass, time-weighted gross output and operating-time blanks."""
    from michigan_cems import HASHES

    h = sha256()
    with archive.open("rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            h.update(chunk)
    if h.hexdigest() != HASHES[archive.name]:
        raise ValueError("EPA archive changed")
    data = defaultdict(lambda: defaultdict(lambda: [0, D(0), D(0), 0]))
    dates = set()
    select = re.compile(rb'^"(AL|FL|LA)","(?:[^"]|"")*",(3|612|645|1396),')
    with ZipFile(archive) as src:
        for fn in sorted(src.namelist()):
            with src.open(fn) as f:
                header = next(reader([next(f).decode()]))
                assert header[2:4] == ["Facility ID", "Unit ID"] and header[6:10] == [
                    "Date",
                    "Hour",
                    "Operating Time",
                    "Gross Load (MW)",
                ]
                assert header[15] == "CO2 Mass (short tons)"
                for r in reader(
                    raw.decode()
                    for raw in f
                    if raw[:5] in (b'"AL",', b'"FL",', b'"LA",') and select.match(raw)
                ):
                    i, unit, day, hour = r[2], r[3], r[6], int(r[7])
                    assert day.startswith("2023-") and 0 <= hour < 24
                    key = (i, unit, day, hour)
                    assert key not in dates
                    dates.add(key)
                    t = D(r[8] or "0")
                    assert 0 <= t <= 1 and (t == 0 or r[9] and r[15])
                    row = data[i, int(day[5:7])][unit]
                    row[0] += not r[8]
                    row[1] += t * D(r[9] or "0")
                    row[2] += D(r[15] or "0")
                    row[3] += 1
    return data


def detail(folder, output):
    from calendar import monthrange

    from dte_history import verify
    from tva_observed import rows

    p1, p4, _ = eia_records(verify(folder / "f923_2023.zip"), IDS, rows)
    hours = camd(folder / "epacems-2023.zip")
    out = []
    for i in IDS:
        for m, (field, column) in enumerate(zip(MONTH1, MONTH4), 1):
            by_unit = hours[i, m]
            assert by_unit and all(r[3] == 24 * monthrange(2023, m)[1] for r in by_unit.values())
            miss, gross, mass, _ = map(sum, zip(*by_unit.values()))
            if miss:
                assert i == "3" and m >= 10 and by_unit["8"][0] == miss

            def net(exclude=(), field=field, i=i):
                values = [D(r[field]) for r in p1[i] if r["N"] not in exclude and r[field] != "."]
                return round(sum(values), 3) if values else None

            gen = {r["L"]: D(r[column]) for r in p4[i] if r[column] != "."}
            doc, page, station, st1, gt6 = A4.get(m, (None,) * 5) if i == "645" else (None,) * 5
            fpl = FPL_A4.get(m) if i == "612" else None
            if i == "612":
                assert {r["N"] for r in p1[i]} == {"CA", "CT", "GT"}
            if i == "3" and m == 11:
                assert gen["A3C1"] == gen["A3ST"] == 0
            if i == "3" and m == 12:
                assert gen["A3C1"] + gen["A3ST"] == 423630
            out.append(
                {
                    "id": i,
                    "month": m,
                    "eia_net": net(),
                    "eia_thermal": net(("PV", "BA")),
                    "page4_count": len(gen),
                    "page4_net": sum(gen.values()) if gen else None,
                    "epa_units": len(by_unit),
                    "epa_missing_op": miss,
                    "epa_gross_reported": gross,
                    "epa_tons": mass,
                    "barry8_gross_reported": by_unit["8"][1]
                    if i == "3" and m >= 10 and by_unit["8"][0] < by_unit["8"][3]
                    else None,
                    "eia_st1": gen.get("ST1") if i == "645" else None,
                    "eia_gt6": gen.get("GT6") if i == "645" else None,
                    "epa_bb06_gross": by_unit["BB06"][1] if i == "645" else None,
                    "docket_document": doc,
                    "pdf_page": page,
                    "a4_thermal": station,
                    "a4_st1": st1,
                    "a4_gt6": gt6,
                    "eia_cc": net(("GT",)) if i == "612" else None,
                    "eia_gt": net(("CA", "CT")) if i == "612" else None,
                    "fpl_cc": FPL_CC[m - 1] if i == "612" else None,
                    "fpl_doc": fpl[0] if fpl else None,
                    "fpl_peakers": sum(fpl[1:5]) if fpl else None,
                    "fpl_blackstart": fpl[5] if fpl else None,
                    "eia_st4": gen.get("ST4") if i == "645" else None,
                    "teco_st4": TECO_ST4[m - 1] if i == "645" else None,
                }
            )
    with output.open("w", newline="") as f:
        w = DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)


def generator_screen(folder, gaps):
    """Check whether any generator rows fill the 140 original flagged months."""
    from calendar import month_name
    from collections import Counter

    from dte_history import verify

    coverage = Counter()
    hits = []
    for year in range(2021, 2027):
        selected = {i for y, i in gaps if y == year}
        p4 = defaultdict(list)
        with ZipFile(verify(folder / f"f923_{year}.zip")) as z:
            (book,) = [fn for fn in z.namelist() if "Schedules_2_3_4_5" in fn]
            header = False
            for r in xlsx_sheet_rows(BytesIO(z.read(book)), "Page 4 Generator Data"):
                if r.get("A") == "Plant Id":
                    columns = {
                        j: next(c for c, v in r.items() if v == "Net Generation\n" + month_name[j])
                        for j in range(1, 13)
                    }
                    yr = next(c for c, v in r.items() if v == "YEAR")
                    header = True
                if r.get("A") in selected:
                    assert header and r[yr] == str(year), (r, year)
                    p4[r["A"]].append(r)
        for i in sorted(selected):
            gen = p4[i]
            for row in gaps[year, i]:
                col = columns[int(row["month"])]
                assert all(r["F"] == row["state"] for r in gen)
                values = [float(r[col]) for r in gen if r[col] not in (".", "")]
                if values:
                    hits.append((year, i, int(row["month"]), len(gen), len(values), sum(values)))
                    coverage["numeric"] += 1
                elif gen:
                    coverage["no_value"] += 1
                else:
                    coverage["no_generators"] += 1
    print("Flagged months on EIA Page 4", dict(coverage))
    print("Numeric cases", hits)
    assert coverage == {"no_value": 126, "no_generators": 13, "numeric": 1}
    return hits


def compare(path):
    def dataset(name):
        with (ROOT / name).open() as f:
            return list(DictReader(f))

    grid = {r["id"]: r for r in dataset("gap_egrid.csv")}
    annual = {r["id"]: r for r in dataset("plant_annual.csv") if r["year"] == "2023"}
    with path.open() as f:
        records = list(DictReader(f))
    assert len(records) == 48
    for i in IDS:
        rows = {int(r["month"]): r for r in records if r["id"] == i}
        assert sorted(rows) == list(range(1, 13))
        y = annual[i]

        def total(field, rows=rows):
            return sum(D(r[field]) for r in rows.values() if r[field])

        assert abs(total("eia_net") - D(y["eia_mwh"])) <= D(".01")
        assert total("epa_tons") == D(grid[i]["co2_short_t"])
        missing = [m for m, r in rows.items() if not r["eia_net"]]
        assert "/".join(map(str, missing)) == y["months"]
        assert all(not int(rows[m]["epa_missing_op"]) for m in missing)
        gross = sum(D(rows[m]["epa_gross_reported"]) for m in missing)
        assert gross == D(y["gap_gross_mwh"])
        if i == "3":
            assert total("page4_net") == 9709919 and D(rows[1]["page4_net"]) == 1034123
            assert all(
                abs(D(r["eia_net"]) - D(r["page4_net"])) < D(".01")
                for m, r in rows.items()
                if m != 1
            )
            assert [int(r["epa_missing_op"]) for r in rows.values()] == [0] * 9 + [744, 720, 278]
            assert D(rows[12]["barry8_gross_reported"]) == 283475
            print(
                "Barry annual net, Page 4",
                total("page4_net"),
                "unit 8 missing operating time",
                total("epa_missing_op"),
            )
        if i in ("612", "1396"):
            ratios = [
                D(r["eia_net"]) / D(r["epa_gross_reported"]) for r in rows.values() if r["eia_net"]
            ]
            gap = (D(y["alternate_mwh"]) - D(y["eia_mwh"])) / gross
            print(
                y["name"],
                "annual residual / flagged gross",
                round(gap, 5),
                "reported months net / gross",
                round(min(ratios), 5),
                round(max(ratios), 5),
            )
        if i == "612":
            assert missing == [10] and not rows[10]["eia_cc"] and not rows[10]["eia_gt"]
            for m, r in rows.items():
                assert int(r["fpl_cc"]) == FPL_CC[m - 1]
                if m != 10:
                    assert abs(D(r["eia_cc"]) - FPL_CC[m - 1]) <= 1
                    assert D(r["eia_cc"]) + D(r["eia_gt"]) == D(r["eia_net"])
                if m in FPL_A4:
                    doc, *values = FPL_A4[m]
                    assert r["fpl_doc"] == doc
                    assert int(r["fpl_peakers"]) == sum(values[:4])
                    assert int(r["fpl_blackstart"]) == values[4]
                    assert D(r["fpl_peakers"]) - D(r["eia_gt"]) == (1 if m == 12 else 0)
                else:
                    assert not any(r[k] for k in ("fpl_doc", "fpl_peakers", "fpl_blackstart"))
            assert total("eia_cc") == 9436566 and total("fpl_cc") == 10310143
            assert round(total("eia_gt")) == 373457
            assert total("fpl_cc") + 387076 + D("469.8") == D(y["alternate_mwh"])
            october = FPL_CC[9]
            residual = D(y["alternate_mwh"]) - D(grid[i]["net_mwh"])
            fraction = 100 * october / residual
            rate = 2000 * D(grid[i]["co2_short_t"]) / (D(grid[i]["net_mwh"]) + october)
            assert round(fraction, 2) == D("98.41") and round(rate, 3) == D("850.664")
            print(
                "Fort Myers CC",
                october,
                "share of residual (%)",
                round(fraction, 2),
                "CC-only addition lb/MWh",
                round(rate, 3),
            )
        if i == "645":
            for m, r in rows.items():
                assert D(r["teco_st4"]) == TECO_ST4[m - 1]
                if m not in missing:
                    assert abs(D(r["eia_st4"]) - TECO_ST4[m - 1]) < D("0.5")
                else:
                    assert not r["eia_st4"]
            assert round(total("teco_st4")) == 1032966
            print(
                "Big Bend ST4",
                total("teco_st4"),
                "incl four unverified station months",
                sum(TECO_ST4[m - 1] for m in rows if m not in A4),
            )
            for m, r in rows.items():
                if m in A4:
                    assert [
                        r[k]
                        for k in ("docket_document", "pdf_page", "a4_thermal", "a4_st1", "a4_gt6")
                    ] == list(map(str, A4[m]))
                else:
                    assert not r["a4_thermal"]
            year = D(y["alternate_mwh"]) - 23360
            base = total("eia_thermal")
            added = sum(int(rows[m]["a4_thermal"]) for m in missing)
            adjustment = sum(
                D(rows[m]["a4_thermal"]) - D(rows[m]["eia_thermal"]) for m in A4 if m not in missing
            )
            assert round(base) == 4806129 and added == 1973927 and round(adjustment) == -133424
            assert round(base + adjustment + added) == year + 1
            assert rows[5]["eia_gt6"] == rows[6]["a4_gt6"] == "192597"
            assert D(rows[5]["epa_bb06_gross"]) == D("105865.53")
            assert int(rows[11]["eia_st1"]) - int(rows[11]["a4_st1"]) == 39237
            print(
                "Big Bend thermal",
                base,
                "+",
                added,
                "+",
                adjustment,
                "=",
                base + added + adjustment,
                "vs Form 1",
                year,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("--output", type=Path, default=ROOT / "plant_months.csv")
    args = parser.parse_args()
    if args.folder:
        gaps = defaultdict(list)
        with (ROOT / "plant_gaps.csv").open() as f:
            for r in DictReader(f):
                gaps[int(r["year"]), r["id"]].append(r)
        hits = generator_screen(args.folder, gaps)
        assert hits == [(2023, "3", 1, 12, 10, 1034123.0)]
        detail(args.folder, args.output)
    compare(args.output)


if __name__ == "__main__":
    main()
