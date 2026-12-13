"""Read UNEP IMEO's MARS CSV archive locally. Report only YEM_S_004."""

import csv
import hashlib
import sys
from datetime import date, datetime
from io import TextIOWrapper
from zipfile import ZipFile

SOURCE = "YEM_S_004"


def select(archive, name):
    with archive.open(f"unep_methanedata_detected_{name}.csv") as stream:
        rows = csv.DictReader(TextIOWrapper(stream, encoding="utf-8-sig", newline=""))
        return [r for r in rows if r["source_id"] == SOURCE]


def main(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
    print("Archive SHA-256", digest.hexdigest())
    with ZipFile(path) as archive:
        source, = select(archive, "sources")
        plumes = select(archive, "plumes")
    if len(plumes) != int(source["n_plumes_detected"]) or not plumes:
        raise ValueError("Source count and plume rows disagree or no observations")
    if len({r["id_plume"] for r in plumes}) != len(plumes):
        raise ValueError("Repeated plume ID")
    plumes.sort(key=lambda r: datetime.fromisoformat(r["plume_date_utc"]))
    last = plumes[-1]
    if (last["id_plume"] != source["id_last_plume"]
            or last["plume_date_utc"] != source["last_plume_date"]):
        raise ValueError("Latest detection disagrees with source summary")
    print(SOURCE, len(plumes), "plumes, latest UTC", last["plume_date_utc"])
    print("Observation UTC     Tile prefix   Days since halt   Inserted    Updated")
    halt = date(2025, 3, 9)
    for row in plumes:
        stamp = row["plume_date_utc"]
        day = datetime.fromisoformat(stamp).date()
        if day >= halt:
            print(stamp, f'{row["tile"].split("_")[0]:>10}', f"{(day-halt).days:>17}",
                  " ", row["insert_date"][:10], row["last_update"][:10])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 check_case.py PATH_TO_MARS_CSV_ZIP")
    main(sys.argv[1])
