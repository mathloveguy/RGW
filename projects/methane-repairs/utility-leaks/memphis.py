"""Check Memphis service-equipment repairs using the same PHMSA archive as match.py."""

import argparse
import csv
import sys
from io import TextIOWrapper
from zipfile import ZipFile

from match import read, require, verify_archive


def series(path):
    verify_archive(path)
    prior = {int(r["year"]): r for r in read("leaks.csv")
             if r["operator_id_phmsa"] == "12342" and r["state"] == "TN"}
    with ZipFile(path) as source:
        for year in range(2018, 2026):
            with source.open(f"GD AR {year}.csv") as raw:
                r, = (row for row in csv.DictReader(TextIOWrapper(raw, encoding="cp1252", newline=""))
                      if row["STOP"] == "TN" and row["OPERATOR_ID"] == "12342")
            for prefix, column in (("TOTAL_LEAKS_", "repaired"), ("TOTAL_HAZLEAKS_", "hazardous_repaired")):
                counts = [int(v) for k, v in r.items() if k.startswith(prefix)]
                require(len(counts) == 16 and sum(counts) == int(prior[year][column]), (year, column))
            service = int(r["TOTAL_LEAKS_EQ_SRVS"])
            hazard = int(r["TOTAL_HAZLEAKS_EQ_SRVS"])
            require(service + int(r["TOTAL_LEAKS_EQ_MAINS"]) ==
                    int(prior[year]["equipment_leaks_repaired"]), year)
            require(0 <= hazard <= service, year)
            yield (year, r["REPORT_NUMBER"], r["NUM_SRVS_PART_B3_TOTAL"], r["NUM_SRVS_BY_DCD_TOTAL"],
                   service, hazard, r["TOTAL_LEAKS_EX_SRVS"], int(prior[year]["hazardous_repaired"]) - hazard)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["year", "report_id", "services_b3", "services_by_decade", "equipment_services",
                     "hazardous_equipment_services", "excavation_services", "hazardous_all_remaining"])
    writer.writerows(series(parser.parse_args().archive))
