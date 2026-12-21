#!/usr/bin/env python3
"""Extract the two TVA EIA-930 peak seasons for complete fiscal years 2019-26."""
import argparse
import csv
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

URL = "https://www.eia.gov/electricity/gridmonitor/knownissues/xls/TVA.xlsx"
SNAPSHOT = "6fb8cf5c7f05e0159a8b01e5e0ae510bd8b78f75d1ae4c543a51374ab8064563"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = datetime(1899, 12, 30)


def rows(book):
    """Stream the published sheet only, including its headers."""
    with ZipFile(book) as archive:
        strings = ["".join(node.itertext()) for node in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
        with archive.open("xl/worksheets/sheet1.xml") as f:
            for _, r in ET.iterparse(f):
                if r.tag != NS+"row":
                    continue
                cells = {}
                for c in r:
                    col = c.get("r", "").rstrip("0123456789")
                    if col in ("A","B","C","D","F","H","I","O"):
                        v = c.findtext(NS+"v")
                        if v:
                            cells[col] = strings[int(v)] if c.get("t") == "s" else v
                yield cells
                r.clear()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("book", type=Path, help=URL)
    parser.add_argument("output", type=Path)
    parser.add_argument("--allow-update", action="store_true", help="Allow a new EIA vintage")
    args = parser.parse_args()
    digest = sha256(args.book.read_bytes()).hexdigest()
    print("TVA.xlsx SHA-256", digest)
    if digest != SNAPSHOT and not args.allow_update:
        raise SystemExit("Changed EIA vintage. Review before using --allow-update.")
    it = rows(args.book)
    wanted = dict(A="BA", B="UTC time", C="Local date", D="Hour", F="Time zone",
                  H="Demand forecast", I="Demand", O="Adjusted demand")
    if next(it) != wanted:
        raise ValueError("Unexpected EIA columns")
    panel = []
    for r in it:
        if not r:
            continue
        day = EPOCH.date()+timedelta(days=int(float(r["C"])))
        fy = day.year + (day.month >= 10)
        if not (2019 <= fy <= 2026 and day.month in (12,1,2,6,7,8)):
            continue
        he = int(r["D"])
        utc = EPOCH+timedelta(hours=round(float(r["B"])*24))
        offset = 5 if 6 <= day.month <= 8 else 6
        if (r["A"],r["F"]) != ("TVA","Central") or utc != datetime.combine(day,datetime.min.time())+timedelta(hours=he+offset):
            raise ValueError(f"Unexpected hour at {utc}")
        panel.append((day, he, int(r["H"]), r.get("I",""), int(r["O"])))
    start = date(2018,12,1)
    expected = [(d,h) for i in range((date(2026,9,1)-start).days)
                if (d:=start+timedelta(days=i)).month in (12,1,2,6,7,8)
                for h in range(1,25)]
    if [r[:2] for r in panel] != expected:
        raise ValueError("Incomplete or duplicated hours")
    with args.output.open("x", newline="", encoding="ascii") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["day_ct","he_ct","forecast_mw","reported_mw","adjusted_mw"])
        w.writerows(panel)
    print("Hours", len(panel), "Adjusted differs from raw", sum(str(r[4]) != r[3] for r in panel))


if __name__ == "__main__":
    main()
