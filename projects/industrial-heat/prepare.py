"""Aggregate NESO national carbon intensity to fixed UTC shifts for dispatch.py."""

import argparse
import json
from datetime import datetime, timedelta
from fractions import Fraction
from urllib.parse import urlencode
from urllib.request import urlopen

QUERY = """SELECT "DATETIME", "CARBON_INTENSITY" FROM "f93d1835-75bc-43e5-84ad-12472b180a98" WHERE "DATETIME" >= '2024-12-31T18:00:00' AND "DATETIME" < '2025-12-31T18:00:00' ORDER BY "DATETIME" LIMIT 18000"""
URL = "https://api.neso.energy/api/3/action/datastore_search_sql?" + urlencode({"sql": QUERY})
START = datetime(2024, 12, 31, 18)


def aggregate(data):
    rows = data["result"]["records"]
    if len(rows) != 365 * 48:
        raise ValueError("Expected 365 complete 24-hour cycles")
    values = []
    for i, row in enumerate(rows):
        when = START + timedelta(minutes=30*i)
        if datetime.fromisoformat(row["DATETIME"]) != when:
            raise ValueError(f"Missing, duplicated or out of order at {when}")
        value = Fraction(str(row["CARBON_INTENSITY"]))
        if value < 0 or value.denominator != 1:
            raise ValueError(f"Expected nonnegative whole g CO2/kWh at {when}")
        values.append(int(value))
    print("day_utc,night_sum_24,day_sum_24")
    for i in range(0, len(values), 48):
        day = START + timedelta(minutes=30*i, hours=12)
        print(day.date(), sum(values[i:i+24]), sum(values[i+24:i+48]), sep=",")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="local NESO query JSON path or 'fetch' for the public API")
    args = parser.parse_args()
    with urlopen(URL, timeout=60) if args.input == "fetch" else open(args.input, "rb") as f:
        aggregate(json.load(f))
