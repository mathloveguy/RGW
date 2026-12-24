"""Recompute the Duke Energy Florida residual in delivery.csv.

python3 delivery.py                 check the derived rows (standard library)
python delivery.py --eia DIR        also re-read the EIA-861 rows from
                                    f8612015.zip ... f8612025.zip in DIR
                                    (needs openpyxl)
"""
import csv, io, sys, zipfile
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).with_name("delivery.csv"))))
duke = {}
for r in rows:
    if r["measure"].startswith("def_"):
        duke.setdefault(r["season_or_date"], {})[r["measure"][4:]] = float(r["mw"])

print("season          residual MW")
for season, v in duke.items():
    residual = (v["total_col2"] - v["recorded_net_peak"] - v["res_conservation"]
                - v["ci_conservation"] - v["cogeneration"])
    assert residual == v["derived_load_control"], season
    print(f"{season:15} {residual:6.0f}")

if sys.argv[1:2] == ["--eia"]:
    import openpyxl

    ids = {"FPL": 6452, "DEF": 6455, "TEC": 18454}
    headers = {"eia_potential_peak": "Potential Peak", "eia_actual_peak": "Actual Peak",
               "eia_customers_enrolled": "Customers Enrolled"}
    checked = 0
    for year in range(2015, 2026):
        archive = zipfile.ZipFile(Path(sys.argv[2]) / f"f861{year}.zip")
        name = next(n for n in archive.namelist() if n.startswith("Demand_Response"))
        book = openpyxl.load_workbook(io.BytesIO(archive.read(name)), read_only=True,
                                      data_only=True)
        sheet = list(book.worksheets[0].iter_rows(values_only=True))
        for r in rows:
            if r["measure"] not in headers or int(r["year"]) != year:
                continue
            number = int(r["page_or_sheet"].rsplit("row ", 1)[1])
            line = sheet[number - 1]
            assert line[1] == ids[r["utility"]], (year, r["utility"], line[1])
            start = next(j for j, c in enumerate(sheet[1])
                         if c and headers[r["measure"]] in str(c))
            value = line[start + 4]  # Total is the fifth column of the block
            if value in (None, "", " ", "."):
                assert r["mw"] == ".", (year, r["utility"], r["measure"])
            else:
                assert abs(float(value) - float(r["mw"])) < 0.001, (year, r["utility"])
            checked += 1
        book.close()
    print(f"{checked} EIA cells match")
