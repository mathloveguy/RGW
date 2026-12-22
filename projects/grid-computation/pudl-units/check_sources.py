"""Compare the units in the original RUS and EIA files with the ones PUDL assumes.

    python3 check_sources.py [cache_dir]     (needs openpyxl; downloads about 27 MB)

The archives are the copies PUDL itself reads. The two RUS forms are saved as PDFs:
page 3, part G shows the outage unit.
"""
import csv, io, pathlib, statistics, sys, urllib.request, zipfile
import openpyxl

URL = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/zenodo/"
cache = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "pudl_cache")
cache.mkdir(exist_ok=True)


def archive(path):
    f = cache / path.split("/")[-1]
    if not f.exists():
        urllib.request.urlretrieve(URL + path, f)
    return zipfile.ZipFile(f)


def show(label, values):
    print(f"{label}: n={len(values)}  median {statistics.median(values):g}  max {max(values):g}")


for year, form in ((2007, "Form 7 2006 - 2007.pdf"), (2008, "Form 7 2008 - Current.pdf")):
    z = archive(f"rus7/10.5281-zenodo.18793102/rus7-{year}.zip")
    (cache / f"rus_form7_{year}.pdf").write_bytes(z.read(form))
    text = z.read(f"Form7_{year}__US_g_Form7ServiceInterruptions.csv").decode("latin1")
    values = [r["FiveYearAverageTotal"] for r in csv.DictReader(io.StringIO(text))]
    show(f"RUS Form 7 {year}, five-year average, total", [float(v) for v in values if v and float(v) > 0])

for year, member, column in ((2011, "EnviroEquip.xlsx", "PCT_DRY_COOLING"),
                             (2012, "EnviroEquipY2012.xlsx", "Percent Dry Cooling"),
                             (2011, "MultifuelY2011.xlsx", "MAX_OIL_HEAT"),
                             (2012, "MultifuelY2012.xlsx", "Max Oil Heat Input")):
    z = archive(f"eia860/10.5281-zenodo.22710654/eia860-{year}.zip")
    book, values = openpyxl.load_workbook(io.BytesIO(z.read(member)), read_only=True), []
    for sheet in book.worksheets:
        index = None
        for row in sheet.iter_rows(values_only=True):
            if index is None:
                index = row.index(column) if column in row else None
            elif isinstance(row[index], (int, float)) and row[index] > 0:
                values.append(row[index])
    show(f"EIA-860 {year}, {column}", values)
