"""Extract the Oct–Nov 2026 IESO reports. See README.md for the input files."""

import argparse
import csv
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

START = date(2026, 10, 1)
DAYS = [(START + timedelta(days=k)).isoformat() for k in range(61)]
KEYS = [(day, hour) for day in DAYS for hour in range(1, 25)]
FUELS = {"BIOFUEL", "GAS", "HYDRO", "NUCLEAR", "OTHER", "SOLAR", "WIND"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def cents(x):
    scaled = Decimal(x) * 100
    require(scaled == int(scaled), "sub-cent or missing rate")
    return int(scaled)


def select_csv(path):
    out = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.reader(source):
            if row and row[0] in DAYS:
                k = (row[0], int(row[1]))
                require(k not in out and len(row) == 4, f"duplicate or malformed {path.name} {k}")
                out[k] = row[2:]
    require(list(out) == KEYS, f"incomplete or unordered {path.name}")
    return out


def day_ahead(root):
    out = {}
    for day in DAYS:
        fn = f"PUB_DAHourlyOntarioZonalPrice_{day.replace('-', '')}.xml"
        tree = ET.parse(root / fn)
        created = tree.findtext("{*}DocHeader/{*}CreatedAt")
        time = datetime.fromisoformat(created)
        require(time.date() + timedelta(days=1) == date.fromisoformat(day) and time.hour < 16, fn)
        require(tree.findtext("{*}DocBody/{*}DeliveryDate") == day, fn)
        require(tree.findtext("{*}DocHeader/{*}DocRevision") == "1", fn)
        for p in tree.findall("{*}DocBody/{*}HourlyPriceComponents"):
            k = day, int(p.findtext("{*}PricingHour"))
            require(k not in out and p.findtext("{*}Flag") == "DSO-RD", fn)
            out[k] = created, cents(p.findtext("{*}ZonalPrice"))
    require(list(out) == KEYS, "day-ahead hour coverage")
    return out


def generation(root):
    tree = ET.parse(root / "PUB_GenOutputbyFuelHourly_2026.xml")
    out = {}
    for d in tree.findall("{*}DocBody/{*}DailyData"):
        day = d.findtext("{*}Day")
        if day not in DAYS:
            continue
        for h in d.findall("{*}HourlyData"):
            k = day, int(h.findtext("{*}Hour"))
            fuels = {}
            flags = {}
            for node in h.findall("{*}FuelTotal"):
                fuel = node.findtext("{*}Fuel")
                require(fuel not in fuels and fuel in FUELS, f"duplicate or invalid fuel {k}")
                fuels[fuel] = int(node.findtext("{*}EnergyValue/{*}Output"))
                flags[fuel] = int(node.findtext("{*}EnergyValue/{*}OutputQuality"))
            require(k not in out and set(fuels) == FUELS, f"generation {k}")
            out[k] = (fuels, flags)
    require(list(out) == KEYS, "generation hour coverage")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path)
    root = parser.parse_args().reports
    load = select_csv(root / "PUB_Demand_2026.csv")
    lfda = select_csv(root / "PUB_HourlyLFDALTD_2026.csv")
    prices = day_ahead(root)
    gen = generation(root)
    print("# Copyright © 2004-2026 Independent Electricity System Operator, all rights reserved.")
    print(
        "# This information is subject to the Terms of Use set out in the IESO’s website (www.ieso.ca)"
    )
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "date",
            "he",
            "created",
            "da_cents",
            "lfda_cents",
            "status",
            "gas_mwh",
            "total_mwh",
            "net_mw",
            "gas_quality",
            "flagged_fuels",
        ]
    )
    for k in KEYS:
        created, da = prices[k]
        status, rate = lfda[k]
        fuel, flags = gen[k]
        net = int(load[k][1]) - fuel["WIND"] - fuel["SOLAR"] - fuel["NUCLEAR"]
        w.writerow(
            (
                *k,
                created,
                da,
                cents(rate),
                status,
                fuel["GAS"],
                sum(fuel.values()),
                net,
                flags["GAS"],
                sum(q < 0 for q in flags.values()),
            )
        )


if __name__ == "__main__":
    main()
